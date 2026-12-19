#!/bin/sh
set -eu

if [ -z "${POSTGRES_PASSWORD:-}" ]; then
    echo "POSTGRES_PASSWORD is required."
    exit 1
fi

export DATABASE_URL="postgresql+psycopg://careerpilot:$(python -c 'import os, urllib.parse; print(urllib.parse.quote(os.environ["POSTGRES_PASSWORD"], safe=""))')@database:5432/careerpilot"

echo "Applying database migrations..."
alembic upgrade head

echo "Starting CareerPilot API..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
