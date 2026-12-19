# CareerPilot AI

**An AI-powered career and job application assistant.**

CareerPilot AI is a full-stack application designed to help job seekers analyse their CVs, explore career opportunities, understand job requirements, identify skills gaps, prepare for interviews and manage job applications.

It combines a React and TypeScript frontend, Python FastAPI backend, PostgreSQL database and locally hosted AI through Ollama.

## Features

### CV Management and Analysis
- Upload and manage CV documents in PDF and Word formats.
- Extract and analyse CV content.
- Identify professional skills, experience and strengths.
- Generate AI-assisted CV feedback and improvement recommendations.
- Keep recommendations grounded in the user's actual CV evidence.

### Career Development
- Explore suitable career directions.
- Identify skills gaps and development opportunities.
- Generate practical career development plans.
- Prepare for interviews using AI-assisted guidance.

### Job Discovery and Matching
- Search application-provided job listings.
- Compare job requirements against CV evidence.
- Generate job match results.
- Identify matching skills and development areas.

*Note: Job discovery listings are application-provided/demo listings, not a live comprehensive feed from external job boards.*

### Job Application Tracking
- Record job applications.
- Manage application records and progress.
- View application summaries.

### AI Career Coach
- Chat with a locally hosted AI career coach.
- Create and revisit conversations.
- Persist conversation history.
- Ask questions about career direction, CV evidence and skills development.
- Receive responses informed by the selected CV where applicable.

## Application Screenshots

The following screenshots demonstrate the main CareerPilot AI application workspaces.

### Dashboard

![CareerPilot AI Dashboard](docs/dashboard.png)

### CV Analysis

![CV Management and Analysis](docs/cv-analysis.png)

### Job Matching

![Job Matching](docs/job-matching.png)

### AI Career Coach

![AI Career Coach](docs/ai-career-coach.png)

### Applications

![Job Applications](docs/applications.png)

### Skills Gap

![Skills Gap Analysis](docs/skills-gap.png)

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python 3.13, FastAPI |
| Frontend | React 19, TypeScript |
| Build tooling | Vite |
| Styling | Tailwind CSS 4 |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT |
| Password security | Argon2, pwdlib |
| Document processing | pypdf, python-docx |
| AI runtime | Ollama |
| Default AI model | Llama 3.2 3B |
| API communication | Axios |
| Charts | Recharts |
| Backend testing | pytest |
| Code quality | Ruff, ESLint |
| Containers | Docker, Docker Compose |
| CI | GitHub Actions |

## Architecture

CareerPilot AI follows a frontend/backend architecture:

- React and TypeScript provide the user interface.
- FastAPI exposes REST API endpoints.
- PostgreSQL stores application data.
- SQLAlchemy manages database operations.
- Alembic manages database migrations.
- Ollama provides local AI inference.
- Docker Compose coordinates the application services.

See [System Architecture](docs/architecture.md).

## Project Structure

```text
careerpilot-ai/
|-- .github/
|   `-- workflows/
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |   `-- routes/
|   |   |-- core/
|   |   |-- models/
|   |   |-- schemas/
|   |   `-- services/
|   |-- migrations/
|   |-- tests/
|   `-- Dockerfile
|-- docs/
|   |-- architecture.md
|   |-- dashboard.png
|   |-- cv-analysis.png
|   |-- job-matching.png
|   |-- ai-career-coach.png
|   |-- applications.png
|   `-- skills-gap.png
|-- frontend/
|   |-- src/
|   |   |-- api/
|   |   `-- components/
|   `-- Dockerfile
|-- infrastructure/
|   `-- docker/
|-- scripts/
|-- .env.example
|-- .gitignore
|-- alembic.ini
|-- docker-compose.yml
`-- README.md
```

## Prerequisites

For the Docker setup:

- Git
- Docker Desktop with Docker Compose
- Ollama installed on the host machine
- An Ollama model downloaded locally

The default model is `llama3.2:3b`.

## Getting Started with Docker

### 1. Clone the repository

```powershell
git clone https://github.com/Vutomimk/careerpilot-ai.git
cd careerpilot-ai
```

### 2. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Edit `.env` and configure the required settings, including:

- `POSTGRES_PASSWORD`
- `SECRET_KEY`
- `OLLAMA_MODEL`
- `OLLAMA_TIMEOUT_SECONDS`

Use strong private credentials. Never commit `.env` to GitHub.

### 3. Prepare Ollama

Install Ollama and download the default model:

```powershell
ollama pull llama3.2:3b
```

Ensure Ollama is running on the host machine.

Docker accesses the host Ollama service through:

```text
http://host.docker.internal:11434
```

### 4. Start the application

```powershell
docker compose up --build -d
```

Check the containers:

```powershell
docker compose ps
```

View application logs:

```powershell
docker compose logs -f
```

### 5. Access the application

| Service | Address |
|---|---|
| Frontend | http://localhost:8080 |
| Backend API | http://localhost:8000 |
| Swagger API documentation | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| API health | http://localhost:8000/api/v1/health |
| PostgreSQL | localhost:5433 |

Database migrations are applied automatically when the backend container starts.

### 6. Stop the application

```powershell
docker compose down
```

The named PostgreSQL and CV storage volumes persist when containers are stopped this way.

## Local Development

### Backend

From the project root:

```powershell
python -m venv backend\.venv

.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

Ensure the database and required backend environment settings are configured before starting the API.

### Frontend

```powershell
Set-Location "frontend"

npm ci
npm run dev
```

The frontend development server normally runs at:

```text
http://localhost:5173
```

The frontend supports the `VITE_API_URL` environment variable for API configuration.

## API Overview

The REST API uses the `/api/v1` prefix.

| API Area | Functionality |
|---|---|
| Authentication | Registration, login and user profile |
| CVs | CV upload and management |
| Jobs | Job management |
| Job discovery | Job discovery searches |
| Matches | CV and job matching |
| AI | CV feedback, interview preparation and career coaching |
| AI chat | Persistent coach conversations |
| Applications | Job application tracking |
| Health | Application health checks |

Interactive documentation is available at `/docs`.

## Testing

Run backend tests from the project root:

```powershell
Set-Location "backend"

.\.venv\Scripts\python.exe -m pytest -q
```

Run Ruff checks:

```powershell
.\.venv\Scripts\python.exe -m ruff check app tests

.\.venv\Scripts\python.exe -m ruff format --check app tests
```

Run frontend checks:

```powershell
Set-Location "..\frontend"

npm run lint
npm run build
```

## Continuous Integration

GitHub Actions is configured to automate project validation, including:

- Backend automated tests.
- Python linting and formatting checks.
- Frontend linting.
- Frontend production builds.
- Backend Docker image builds.
- Frontend Docker image builds.

Workflow files are maintained in `.github/workflows/`.

## Security and Privacy

- Passwords are hashed using Argon2.
- JWT authentication protects secured API endpoints.
- Sensitive configuration is stored in environment variables.
- Environment files are excluded from Git.
- User CV records and application data are associated with user accounts.
- Local Ollama inference avoids requiring a paid external AI API.

AI-generated career guidance should be reviewed and is not a guarantee of employment.

## Project Purpose

CareerPilot AI is a portfolio project demonstrating practical full-stack software development, including:

- REST API development.
- Authentication and authorisation.
- Relational database design.
- Document processing.
- AI integration.
- Frontend development.
- Automated testing.
- Docker containerisation.
- Continuous integration.

## Author

**Vutomi Mkhombo**

GitHub: [Vutomimk](https://github.com/Vutomimk)

Repository: [CareerPilot AI](https://github.com/Vutomimk/careerpilot-ai)