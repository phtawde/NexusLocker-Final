# File: Dockerfile
# Description: Accounts docker build instructions
# Author: Prashant Tawde

FROM python:3.13-slim

# Disable __pycache__ and print logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies separately
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Run app as an unprivileged user
RUN useradd --create-home appuser \
    && mkdir /data \
    && chown appuser:appuser /data

COPY --chown=appuser:appuser backend/ ./backend/
COPY --chown=appuser:appuser database/ ./database/

USER appuser

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "--error-logfile", "-", "backend.app:app"]