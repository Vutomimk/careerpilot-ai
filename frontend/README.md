# CareerPilot AI — Frontend

The CareerPilot AI frontend is a React and TypeScript single-page application built with Vite.

## Technology Stack

- React 19
- TypeScript
- Vite
- Tailwind CSS 4
- React Router
- Axios
- Recharts
- Lucide React
- React Markdown
- Remark GFM

## Features

The frontend provides the interface for:

- User registration and login.
- CV upload and analysis.
- Career planning and skills development.
- Job discovery and job matching.
- Job application tracking.
- AI-powered CV feedback and interview preparation.
- Persistent AI career-coach conversations.
- Dashboard and career workspaces.

## Requirements

- Node.js 22 or compatible supported version.
- npm.
- A running CareerPilot AI backend.

## Installation

Run from the frontend directory:

```powershell
npm ci
```

## API Configuration

The frontend uses `VITE_API_URL` to configure its API base URL.

For local development, the default is:

```text
http://127.0.0.1:8000
```

For Docker deployment, Nginx proxies API requests to the backend.

## Development

Start the Vite development server:

```powershell
npm run dev
```

The application normally runs at:

```text
http://localhost:5173
```

## Quality Checks

Run ESLint:

```powershell
npm run lint
```

Create a production build:

```powershell
npm run build
```

Preview the production build:

```powershell
npm run preview
```

## Docker

The frontend Dockerfile uses a multi-stage build and Nginx to serve the production application.

When started through the root Docker Compose configuration, the frontend is available at:

```text
http://localhost:8080
```

See the root [CareerPilot AI README](../README.md) for complete application setup instructions.
