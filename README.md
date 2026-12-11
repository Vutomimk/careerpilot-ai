\# CareerPilot AI



An AI-powered career and job application assistant.



CareerPilot AI helps job seekers analyse CVs, compare their experience with job advertisements, identify skills gaps, prepare for interviews and manage job applications.



\## Features



\- CV analysis (PDF and Word)

\- Intelligent job matching

\- Skills gap analysis

\- CV improvement suggestions

\- AI interview preparation

\- Job application tracking

\- Career dashboard



\## Technology Stack



\### Backend

\- Python 3.13

\- FastAPI

\- SQLAlchemy

\- PostgreSQL



\### Artificial Intelligence

\- Ollama

\- Llama 3.2

\- Natural Language Processing

\- Semantic matching



\### Frontend

\- React

\- TypeScript



\### Testing and Quality

\- Pytest

\- Pytest-Cov

\- Ruff



\### DevOps

\- Docker

\- GitHub Actions



\## Project Structure



```text

careerpilot-ai/

├── .github/

│   └── workflows/

├── backend/

│   ├── app/

│   ├── tests/

│   └── requirements.txt

├── docs/

├── frontend/

├── infrastructure/

├── .gitignore

├── pyproject.toml

└── README.md

```



\## Local Development



The backend uses Python and FastAPI.



\### Run the backend



```powershell

.\\backend\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --app-dir backend --reload

```



\### API documentation



Once the backend is running, visit:



http://127.0.0.1:8000/docs



\## Testing



Run the automated tests:



```powershell

.\\backend\\.venv\\Scripts\\python.exe -m pytest

```



\## Code Quality



Run Ruff:



```powershell

.\\backend\\.venv\\Scripts\\python.exe -m ruff check backend

.\\backend\\.venv\\Scripts\\python.exe -m ruff format --check backend

```



\## Privacy and Security



CV documents and personal information must be handled securely. Local AI processing through Ollama is intended to avoid sending CV data to paid external AI services.



\## Project Status



CareerPilot AI is under active development.

