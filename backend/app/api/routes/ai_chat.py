from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.api.routes.ai import remove_cv_contact_details
from app.models.ai_coach import AICoachConversation, AICoachMessage
from app.models.cv_document import CVDocument
from app.models.user import User
from app.schemas.ai_chat import ChatConversationCreate, ChatMessageCreate
from app.services.ai_prompts import build_ai_chat_system_prompt
from app.services.ollama_client import OllamaClient, OllamaError

router = APIRouter(prefix="/api/v1/ai/chat", tags=["AI Career Coach Chat"])


def is_simple_acknowledgement(message: str) -> bool:
    """Identify short acknowledgements that do not need an AI response."""
    import re

    normalised = re.sub(r"[^a-z\s]", "", message.lower()).strip()
    return normalised in {
        "ok",
        "okay",
        "thanks",
        "thank you",
        "thanks a lot",
        "got it",
        "understood",
        "i understand",
        "alright",
        "all right",
        "cool",
        "great",
    }


def acknowledgement_reply(message: str) -> str:
    normalised = message.lower().strip().rstrip("!. ")
    if normalised in {"thanks", "thank you", "thanks a lot"}:
        return "You're welcome. I'm here if you'd like to explore anything else."
    return "Understood. What would you like to explore next?"


def conversation_payload(conversation, include_messages=False):
    result = {
        "id": str(conversation.id),
        "cv_id": str(conversation.cv_id),
        "title": conversation.title,
        "model": conversation.model_name,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at,
    }
    if include_messages:
        result["messages"] = [
            {
                "id": str(message.id),
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
            }
            for message in conversation.messages
        ]
    return result


def get_owned_conversation(db, conversation_id, user_id):
    conversation = (
        db.query(AICoachConversation)
        .filter(
            AICoachConversation.id == conversation_id,
            AICoachConversation.user_id == user_id,
        )
        .first()
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return conversation


@router.post("/conversations", status_code=status.HTTP_201_CREATED)
def create_conversation(
    data: ChatConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        cv_id = UUID(data.cv_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid CV identifier.") from exc

    cv = (
        db.query(CVDocument)
        .filter(
            CVDocument.id == cv_id,
            CVDocument.user_id == current_user.id,
        )
        .first()
    )
    if cv is None:
        raise HTTPException(status_code=404, detail="CV not found.")

    client = OllamaClient()
    title = (data.title or f"Career chat: {cv.original_filename}")[:160]
    conversation = AICoachConversation(
        user_id=current_user.id,
        cv_id=cv.id,
        title=title,
        model_name=client.model,
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation_payload(conversation)


@router.get("/conversations")
def list_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversations = (
        db.query(AICoachConversation)
        .filter(AICoachConversation.user_id == current_user.id)
        .order_by(AICoachConversation.updated_at.desc())
        .limit(50)
        .all()
    )
    return [conversation_payload(item) for item in conversations]


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation = get_owned_conversation(db, conversation_id, current_user.id)
    return conversation_payload(conversation, include_messages=True)


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: UUID,
    data: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation = get_owned_conversation(db, conversation_id, current_user.id)

    cv = (
        db.query(CVDocument)
        .filter(
            CVDocument.id == conversation.cv_id,
            CVDocument.user_id == current_user.id,
        )
        .first()
    )
    if cv is None:
        raise HTTPException(status_code=404, detail="CV not found.")

    safe_cv_text = remove_cv_contact_details(cv.extracted_text or "")[:12000]
    if not safe_cv_text.strip():
        raise HTTPException(
            status_code=422,
            detail=(
                "This CV has no readable text. "
                "Upload a text-based PDF or Word document."
            ),
        )

    previous_messages = (
        db.query(AICoachMessage)
        .filter(AICoachMessage.conversation_id == conversation.id)
        .order_by(AICoachMessage.created_at.desc())
        .limit(12)
        .all()
    )
    previous_messages.reverse()

    system_prompt = build_ai_chat_system_prompt(safe_cv_text)

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(
        {"role": item.role, "content": item.content}
        for item in previous_messages
        if item.role in {"user", "assistant"}
    )
    messages.append({"role": "user", "content": data.content.strip()})

    client = OllamaClient()
    if is_simple_acknowledgement(data.content):
        answer = acknowledgement_reply(data.content)
        model_name = client.model
    else:
        try:
            result = await client.chat(
                messages,
                options={"temperature": 0.2, "num_predict": 700},
            )
        except OllamaError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=(
                    "The local AI coach is unavailable. Check that Ollama is running."
                ),
            ) from exc

        answer = (result.get("response") or "").strip()
        model_name = result.get("model", client.model)
        if not answer:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The AI coach returned an empty response. Please try again.",
            )

    user_message = AICoachMessage(
        conversation_id=conversation.id,
        role="user",
        content=data.content.strip(),
    )
    assistant_message = AICoachMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
    )
    db.add_all([user_message, assistant_message])

    if len(conversation.messages) == 0:
        conversation.title = data.content.strip()[:70]
    conversation.model_name = model_name

    try:
        db.commit()
        db.refresh(user_message)
        db.refresh(assistant_message)
    except Exception:
        db.rollback()
        raise

    return {
        "conversation_id": str(conversation.id),
        "model": model_name,
        "user_message": {
            "id": str(user_message.id),
            "role": user_message.role,
            "content": user_message.content,
            "created_at": user_message.created_at,
        },
        "assistant_message": {
            "id": str(assistant_message.id),
            "role": assistant_message.role,
            "content": assistant_message.content,
            "created_at": assistant_message.created_at,
        },
    }
