FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

WORKDIR /app

COPY backend/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY backend/app /app/app
COPY backend/migrations /app/backend/migrations
COPY alembic.ini /app/alembic.ini
COPY infrastructure/docker/backend-entrypoint.sh /app/backend-entrypoint.sh

RUN mkdir -p /app/storage/cvs \
    && chmod +x /app/backend-entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/backend-entrypoint.sh"]
