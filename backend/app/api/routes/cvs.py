import re
import uuid
import zipfile
from io import BytesIO
from pathlib import Path, PurePosixPath

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.models.cv_document import CVDocument
from app.models.user import User
from app.schemas.cv import CVDocumentDetail, CVDocumentSummary
from app.services.cv_analysis import analyse_cv, extract_cv_text

router = APIRouter(prefix="/api/v1/cvs", tags=["CV Management"])

ALLOWED_EXTENSIONS = {".pdf": "pdf", ".docx": "docx"}


def validate_file_content(file_data: bytes, file_type: str) -> None:
    if file_type == "pdf":
        if not file_data.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="The uploaded file is not a valid PDF.",
            )
        return

    if file_type == "docx":
        try:
            with zipfile.ZipFile(BytesIO(file_data)) as archive:
                if (
                    archive.testzip() is not None
                    or "word/document.xml" not in archive.namelist()
                ):
                    raise ValueError("Invalid DOCX structure.")
        except (zipfile.BadZipFile, OSError, ValueError):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="The uploaded file is not a valid DOCX document.",
            ) from None
        return

    raise HTTPException(
        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        detail="Only PDF and DOCX files are supported.",
    )


def clean_original_filename(filename: str | None) -> str:
    supplied_name = (filename or "").replace("\\", "/")
    name = PurePosixPath(supplied_name).name
    name = re.sub(r"[\x00-\x1f\x7f]", "", name).strip()

    if not name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="A valid filename is required.",
        )

    return name[:255]


@router.post(
    "",
    response_model=CVDocumentDetail,
    status_code=status.HTTP_201_CREATED,
)
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    original_filename = clean_original_filename(file.filename)
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only PDF and DOCX files are supported.",
        )

    file_type = ALLOWED_EXTENSIONS[extension]
    max_size = settings.max_cv_upload_size

    try:
        file_data = await file.read(max_size + 1)
    finally:
        await file.close()

    if not file_data:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="The uploaded file is empty.",
        )

    if len(file_data) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="CV files must not exceed 5 MB.",
        )

    validate_file_content(file_data, file_type)

    storage_directory = Path(settings.cv_storage_path)
    storage_directory.mkdir(parents=True, exist_ok=True)

    document_id = uuid.uuid4()
    stored_filename = f"{document_id}.{file_type}"
    stored_path = storage_directory / stored_filename

    try:
        stored_path.write_bytes(file_data)

        try:
            extracted_text = extract_cv_text(stored_path, file_type)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=(
                    "The CV could not be read. Please upload an unprotected, "
                    "text-based PDF or a valid DOCX document."
                ),
            ) from exc

        analysis = analyse_cv(extracted_text)

        cv_document = CVDocument(
            id=document_id,
            user_id=current_user.id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_type=file_type,
            file_size=len(file_data),
            extracted_text=extracted_text,
            analysis=analysis,
        )

        db.add(cv_document)
        db.commit()
        db.refresh(cv_document)

        return cv_document

    except Exception:
        db.rollback()
        stored_path.unlink(missing_ok=True)
        raise


@router.get(
    "",
    response_model=list[CVDocumentSummary],
)
def list_my_cvs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(CVDocument)
        .where(CVDocument.user_id == current_user.id)
        .order_by(CVDocument.created_at.desc())
    )

    return list(db.scalars(statement).all())


@router.get(
    "/{cv_id}",
    response_model=CVDocumentDetail,
)
def get_my_cv(
    cv_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = select(CVDocument).where(
        CVDocument.id == cv_id,
        CVDocument.user_id == current_user.id,
    )

    cv_document = db.scalar(statement)

    if cv_document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found.",
        )

    return cv_document
