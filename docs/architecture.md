# CareerPilot AI — System Architecture

## 1. Overview

CareerPilot AI uses a containerised full-stack architecture. The React frontend communicates with a FastAPI backend, which handles authentication, application logic, document processing, database operations and local AI integration.

## 2. Architecture Diagram

```mermaid
flowchart TD
    User[User / Browser]
    Frontend[React and TypeScript Frontend]
    Nginx[Nginx Web Server and API Proxy]
    API[FastAPI Backend]
    Auth[JWT Authentication]
    Services[Application Services]
    Database[(PostgreSQL 16)]
    Migrations[Alembic Migrations]
    CVStorage[(Persistent CV Storage)]
    Ollama[Ollama Local AI Runtime]
    Model[Local Language Model]

    User --> Frontend
    Frontend --> Nginx
    Nginx --> API
    API --> Auth
    API --> Services
    Services --> Database
    API --> Migrations
    Services --> CVStorage
    Services --> Ollama
    Ollama --> Model
```

## 3. Main Components

### Frontend

The React and TypeScript application provides the user interface for:

- Authentication.
- CV management and analysis.
- Career planning.
- Job discovery and matching.
- Application tracking.
- AI career coaching.

### Backend

FastAPI exposes REST API endpoints under `/api/v1`.

The backend contains:

- API routes.
- Authentication and configuration.
- Database models.
- Request and response schemas.
- Application services.
- AI integration.

### Database

PostgreSQL stores application data, including:

- User accounts.
- CV records.
- Job records.
- Job matches.
- Job applications.
- AI coach conversations and messages.

### Database Migrations

Alembic manages database schema changes. The Docker backend entrypoint applies database migrations before starting the API server.

### CV Storage

Uploaded CV documents are stored separately from relational database records using persistent Docker storage.

### AI Integration

The backend communicates with Ollama for local language-model inference.

The default configured model is:

`llama3.2:3b`

Ollama runs on the host machine and is accessed by the backend container through:

`http://host.docker.internal:11434`

## 4. Docker Services

| Service | Container | Host Port |
|---|---|---|
| Frontend | careerpilot-frontend | 8080 |
| Backend | careerpilot-backend | 8000 |
| Database | careerpilot-postgres | 5433 |

The internal PostgreSQL port is `5432`.

### Persistent Volumes

Docker Compose defines two persistent volumes:

- `careerpilot_postgres_data` — PostgreSQL database files.
- `careerpilot_cv_storage` — Uploaded CV documents.

Stopping the application with `docker compose down` does not remove these named volumes.

## 5. Application Data Flow

1. The user interacts with the React frontend.
2. The frontend sends API requests through Nginx or directly to the backend during local development.
3. FastAPI validates incoming requests and enforces authentication where required.
4. Application services process the request.
5. PostgreSQL stores or retrieves structured application data.
6. CV documents are accessed through persistent storage.
7. When AI assistance is required, the backend sends relevant context to Ollama.
8. The API returns the response to the frontend.

## 6. Security Considerations

- JWT bearer tokens protect authenticated API endpoints.
- Passwords are hashed using Argon2.
- User-owned resources are protected through ownership checks.
- Sensitive configuration is provided through environment variables.
- Environment files are excluded from source control.
- CV files are stored separately from application source code.

## 7. Deployment Architecture

The application is designed to run through Docker Compose.

The frontend is served by Nginx, which also proxies API requests to the FastAPI backend. The backend communicates with PostgreSQL and the host Ollama service.

This architecture supports local development and reproducible container-based deployment.