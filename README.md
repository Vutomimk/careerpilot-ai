# CareerPilot AI

**An AI-powered career and job application assistant.**

CareerPilot AI is a portfolio project designed to help job seekers analyse their CVs, understand job requirements, identify skills gaps, prepare for interviews and manage job applications.

The project uses a Python backend, PostgreSQL database and locally hosted AI through Ollama. The aim is to build a practical career assistant while demonstrating modern software development practices.

## Current Project Status

The backend foundation and authentication system have been implemented.

### Implemented

- FastAPI backend.
- PostgreSQL database integration.
- SQLAlchemy database models.
- Alembic database migrations.
- User registration.
- Secure password hashing using Argon2.
- User login with JWT authentication.
- Protected user profile endpoint.
- Automated backend tests using pytest.
- Code quality checks using Ruff.
- Docker Compose configuration for PostgreSQL.
- GitHub Actions workflow for automated testing and code quality.

### Planned

- CV upload and document extraction.
- CV analysis and skills identification.
- Job description management.
- Job and CV matching.
- Skills gap analysis.
- Local AI integration using Ollama.
- CV improvement recommendations.
- Interview preparation.
- Job application tracking.
- React and TypeScript frontend.

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python 3.13, FastAPI |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Authentication | JWT, PyJWT |
| Password security | Argon2, pwdlib |
| Document processing | pypdf, python-docx |
| API testing | HTTPX |
| Automated testing | pytest, pytest-cov |
| Code quality | Ruff |
| Development server | Uvicorn |
| Containers | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Planned frontend | React, TypeScript |
| Planned AI | Ollama, Llama 3.2 |

## Project Structure

```text
careerpilot-ai/
├── .github/
│   └── workflows/
│       └── backend-ci.yml
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── migrations/
│   │   └── versions/
│   ├── tests/
│   └── requirements.txt
├── docs/
├── frontend/
├── infrastructure/
├── .env.example
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## Prerequisites

Install the following:

- Python 3.13
- Docker Desktop
- Git

PowerShell 5.1 or later is recommended on Windows.

## Local Development Setup

### 1. Clone the repository

```powershell
git clone https://github.com/Vutomimk/careerpilot-ai.git
cd careerpilot-ai
```

### 2. Configure environment variables

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and configure a strong PostgreSQL password and secret key.

The PostgreSQL password in `DATABASE_URL` must match `POSTGRES_PASSWORD`.

Never commit `.env` or share its contents.

### 3. Start PostgreSQL

```powershell
docker compose up -d database
```

Check the database container:

```powershell
docker compose ps
```

Wait until PostgreSQL reports a healthy status.

### 4. Install backend dependencies

Create a virtual environment if one does not already exist:

```powershell
python -m venv backend\.venv
```

Install dependencies:

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

### 5. Apply database migrations

```powershell
.\backend\.venv\Scripts\python.exe -m alembic upgrade head
```

### 6. Start the backend

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## API Endpoints

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET | `/` | API welcome message | No |
| GET | `/api/v1/health` | Health check | No |
| POST | `/api/v1/auth/register` | Register a user | No |
| POST | `/api/v1/auth/login` | Log in and receive a JWT | No |
| GET | `/api/v1/auth/me` | Retrieve authenticated user profile | Yes |

### API Documentation

FastAPI provides interactive API documentation.

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Testing

Run the automated test suite:

```powershell
.\backend\.venv\Scripts\python.exe -m pytest
```

Run tests with coverage:

```powershell
.\backend\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```

## Code Quality

Run Ruff lint checks:

```powershell
.\backend\.venv\Scripts\python.exe -m ruff check backend
```

Check formatting:

```powershell
.\backend\.venv\Scripts\python.exe -m ruff format --check backend
```

Apply formatting when needed:

```powershell
.\backend\.venv\Scripts\python.exe -m ruff format backend
```

## Continuous Integration

GitHub Actions automatically runs backend quality checks when code is pushed to `main` or a pull request targets `main`.

The workflow checks:

- Python dependency installation.
- Automated tests.
- Ruff linting.
- Ruff formatting.

## Security and Privacy

The project follows basic security practices:

- Passwords are hashed using Argon2.
- JWT bearer tokens protect authenticated endpoints.
- Environment variables hold sensitive configuration.
- `.env` files are excluded from Git.
- Uploaded CVs and personal documents are excluded from version control.

The planned AI functionality will use local Ollama models to support private document processing without relying on paid external AI APIs.

## Development Roadmap

1. Development foundation and GitHub publication.
2. Backend architecture and database.
3. CV upload and analysis.
4. Job descriptions and matching.
5. Local AI integration using Ollama.
6. CV improvements and interview preparation.
7. Job application management.
8. React and TypeScript frontend.
9. Integration, testing, security and Docker.
10. Deployment and portfolio presentation.

## Project Status

CareerPilot AI is actively under development. Features listed as planned are not yet implemented.

**Repository:** https://github.com/Vutomimk/careerpilot-ai
