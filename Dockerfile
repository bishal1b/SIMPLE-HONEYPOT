# Educational Honeypot Dockerfile
# NOTE: Do not expose this container publicly without controls.

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install system deps if needed (none for now)

# Copy application
COPY app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY app /app/app

# Create data directory for SQLite volume
RUN mkdir -p /app/data
VOLUME ["/app/data"]

EXPOSE 5000

# Default command: run gunicorn
# Bind on all interfaces, 2 workers, 4 threads for light concurrency
CMD ["gunicorn", "-w", "2", "-k", "gthread", "--threads", "4", "-b", "0.0.0.0:5000", "app.honeypot:app"]
