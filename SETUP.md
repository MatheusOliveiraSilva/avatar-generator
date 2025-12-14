# Avatar Generator - Setup Guide

## Quick Start

### 1. Prerequisites

Make sure you have the following installed:
- Docker & Docker Compose
- Python 3.13+ with `uv` package manager
- Node.js 20+ with `npm`

### 2. Environment Configuration

Create a `.env` file in `apps/api/` directory:

```bash
cp .env.example apps/api/.env
```

Then edit `apps/api/.env` and configure:

```env
# Required: Google AI API credentials
GOOGLE_API_KEY=your_actual_google_api_key
GOOGLE_PROJECT_ID=your_google_project_id

# Optional: Generate a secure secret key
SECRET_KEY=$(openssl rand -hex 32)
```

### 3. Start All Services

Run the startup script:

```bash
./start.sh
```

This will:
1. Start Docker services (PostgreSQL, Redis, MinIO)
2. Run database migrations
3. Start FastAPI server (port 8000)
4. Start Celery worker
5. Start Next.js dev server (port 3000)

### 4. Access the Application

Once all services are running:

- **Web App**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001 (minioadmin / minioadmin123)

### 5. Stop All Services

Press `Ctrl+C` in the terminal running `./start.sh` for graceful shutdown.

Or run the stop script:

```bash
./stop.sh
```

## Service Logs

View real-time logs for each service:

```bash
# API logs
tail -f /tmp/avatar-api.log

# Celery worker logs
tail -f /tmp/avatar-celery.log

# Next.js logs
tail -f /tmp/avatar-web.log
```

## Troubleshooting

### Port Already in Use

If you get port conflicts, check what's using the ports:

```bash
# Check port 3000 (Next.js)
lsof -i :3000

# Check port 8000 (FastAPI)
lsof -i :8000

# Check port 54320 (PostgreSQL - custom port to avoid conflicts)
lsof -i :54320
```

Kill the process or change the port in the respective configuration.

### Docker Services Not Starting

Check Docker service status:

```bash
docker-compose ps
docker-compose logs
```

Restart Docker services:

```bash
docker-compose down
docker-compose up -d
```

### Database Migration Errors

Reset the database (WARNING: This will delete all data):

```bash
cd apps/api
uv run alembic downgrade base
uv run alembic upgrade head
```

### Celery Worker Not Connecting

Check Redis connection:

```bash
docker exec -it avatar-redis valkey-cli ping
# Should return: PONG
```

Check Celery logs for connection errors:

```bash
tail -f /tmp/avatar-celery.log
```

## Manual Service Management

If you prefer to run services individually:

### Start Docker Services

```bash
docker-compose up -d
```

### Start API Server

```bash
cd apps/api
uv run uvicorn avatar_api.main:app --reload --port 8000
```

### Start Celery Worker

```bash
cd apps/api
uv run celery -A avatar_api.infrastructure.tasks.celery_app worker --loglevel=info
```

### Start Web App

```bash
cd apps/web
npm run dev
```

## Development Tips

### Python Dependencies

Install Python dependencies:

```bash
cd apps/api
uv sync
```

### Node Dependencies

Install Node dependencies:

```bash
cd apps/web
npm install
```

### Database Migrations

Create a new migration:

```bash
cd apps/api
uv run alembic revision --autogenerate -m "description"
```

Apply migrations:

```bash
cd apps/api
uv run alembic upgrade head
```

### Code Formatting

Format Python code:

```bash
cd apps/api
uv run ruff format .
uv run ruff check . --fix
```

Format TypeScript code:

```bash
cd apps/web
npm run format
```

## Environment Variables Reference

### Database
- `DATABASE_URL`: PostgreSQL connection string
- Default: `postgresql+asyncpg://avatar_user:avatar_pass@localhost:5432/avatar_db`

### Redis
- `REDIS_URL`: Redis connection string
- `CELERY_BROKER_URL`: Celery broker URL (Redis)
- `CELERY_RESULT_BACKEND`: Celery result backend URL (Redis)

### MinIO/S3
- `MINIO_ENDPOINT`: MinIO server endpoint
- `MINIO_ACCESS_KEY`: MinIO access key
- `MINIO_SECRET_KEY`: MinIO secret key
- `MINIO_BUCKET`: Bucket name for avatar assets
- `MINIO_SECURE`: Use HTTPS (false for local dev)

### Google AI
- `GOOGLE_API_KEY`: Google AI API key (required)
- `GOOGLE_PROJECT_ID`: Google Cloud project ID (required)
- `GOOGLE_LOCATION`: Google Cloud region (default: us-central1)

### Application
- `APP_ENV`: Environment (development/production)
- `APP_DEBUG`: Enable debug mode (true/false)
- `LOG_LEVEL`: Logging level (DEBUG/INFO/WARNING/ERROR)
- `SECRET_KEY`: Secret key for signing tokens (required)

### Cost & Limits
- `MAX_COST_PER_JOB`: Maximum cost per video generation job (USD)
- `COST_BUFFER_MULTIPLIER`: Cost estimation buffer multiplier
- `VIDEO_GENERATION_TIMEOUT`: Video generation timeout (seconds)
- `VIDEO_POLL_INTERVAL`: Polling interval for video status (seconds)

### API
- `API_TITLE`: API title for docs
- `API_VERSION`: API version
- `API_PREFIX`: API route prefix (default: /api/v1)
- `CORS_ORIGINS`: Allowed CORS origins (comma-separated)

