# Avatar Video Generator

A monorepo project for generating AI-powered short-form videos (Reels/TikTok) with fictional avatars using Google's Gemini 2.5 Flash for images and Veo 3.1 for video generation.

## Architecture

- **Frontend**: Next.js 15 (App Router), TypeScript, TailwindCSS, shadcn/ui
- **Backend**: FastAPI (Python 3.13), SQLAlchemy, Celery
- **Infrastructure**: PostgreSQL, Redis (Valkey), MinIO (S3-compatible storage)
- **AI Providers**: Google Gemini 2.5 Flash, Veo 3.1

## Project Structure

```
avatar-generator/
├── apps/
│   ├── web/              # Next.js frontend
│   └── api/              # FastAPI backend
├── assets/               # Reference images for avatars
├── docker-compose.yml    # Local infrastructure
└── .cursorrules          # Development guidelines
```

## Prerequisites

- **Python 3.13**: [Download](https://www.python.org/downloads/)
- **uv**: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- **Node.js 20+**: [Download](https://nodejs.org/)
- **Docker & Docker Compose**: [Download](https://www.docker.com/)
- **Google Cloud API Keys**: 
  - [Gemini API Key](https://ai.google.dev/)
  - [Veo API Access](https://cloud.google.com/vertex-ai)

## 🚀 Quick Start (Automated)

### Forma Mais Rápida (1 comando):

```bash
./start.sh
```

**Esse script faz tudo automaticamente:**
- ✅ Verifica pré-requisitos (Docker, uv, Node.js)
- ✅ Inicia infraestrutura Docker (PostgreSQL, Redis, MinIO)
- ✅ Aguarda healthchecks dos serviços
- ✅ Roda migrações do banco de dados
- ✅ Inicia FastAPI (port 8000)
- ✅ Inicia Celery worker
- ✅ Inicia Next.js (port 3000)
- ✅ **Graceful shutdown** com Ctrl+C

### Antes da Primeira Execução:

1. **Crie o arquivo de configuração**:
   ```bash
   cp apps/api/env.example apps/api/.env
   ```

2. **Adicione suas API keys** em `apps/api/.env`:
   ```bash
   GOOGLE_API_KEY=sua_chave_aqui
   GOOGLE_PROJECT_ID=seu_projeto_id
   GOOGLE_LOCATION=us-central1
   SECRET_KEY=$(openssl rand -hex 32)
   ```

3. **Execute o script** (ele criará o .env automaticamente se não existir):
   ```bash
   ./start.sh
   ```

4. **Acesse a aplicação**:
   - Web App: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Para Parar Todos os Serviços:

```bash
# Opção 1: Pressione Ctrl+C no terminal rodando ./start.sh

# Opção 2: Execute o script de parada
./stop.sh
```

### Problemas Comuns:

**Erro: `role "avatar_user" does not exist`**

Containers Docker foram criados com configurações antigas. Execute:
```bash
./start.sh --fresh
```

Ou limpe tudo manualmente:
```bash
./clean.sh
```

### Ver Logs em Tempo Real:

```bash
# API logs
tail -f /tmp/avatar-api.log

# Celery worker logs
tail -f /tmp/avatar-celery.log

# Next.js logs
tail -f /tmp/avatar-web.log
```

📖 **Guia completo de setup**: Veja [SETUP.md](SETUP.md) para mais detalhes e troubleshooting.

---

## Setup Manual (Opcional)

Se preferir executar cada serviço separadamente, veja as instruções completas em [SETUP.md](SETUP.md).

## Development Workflow

### Running Tests

**Backend:**
```bash
cd apps/api
source .venv/bin/activate
pytest tests/ -v
```

**Frontend:**
```bash
cd apps/web
npm test
```

### Database Migrations

```bash
cd apps/api

# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Code Quality

**Python (Backend):**
```bash
cd apps/api
ruff check .
ruff format .
```

**TypeScript (Frontend):**
```bash
cd apps/web
npm run lint
npm run format
```

## Project Features

### Phase 0: Setup ✅
- Monorepo structure
- Docker infrastructure
- FastAPI hello world
- Next.js scaffold

### Phase 1: CRUD Operations (In Progress)
- Agent management (create, edit, delete, list)
- Voice management
- Job creation and tracking
- Image upload to MinIO

### Phase 2: Video Generation Pipeline (Planned)
- Script generation with Gemini
- Image generation with Gemini 2.5 Flash
- Video generation with Veo 3.1
- LangGraph orchestration
- Cost estimation and guardrails

### Phase 3: Observability (Planned)
- Structured logging (JSON)
- Job status tracking
- Error handling and reporting
- OpenAPI documentation

## Environment Variables

### Backend (`apps/api/.env`)

```bash
# Database
DATABASE_URL=postgresql+asyncpg://avatar_user:avatar_pass@localhost:5432/avatar_db

# Redis
REDIS_URL=redis://localhost:6379/0

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
MINIO_BUCKET=avatar-assets
MINIO_SECURE=false

# Google AI
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_PROJECT_ID=your_google_project_id_here
GOOGLE_LOCATION=us-central1

# Cost Settings
MAX_COST_PER_JOB=10.0
COST_BUFFER_MULTIPLIER=1.1

# Video Generation
VIDEO_GENERATION_TIMEOUT=300
VIDEO_POLL_INTERVAL=10

# Security
SECRET_KEY=generate_with_openssl_rand_hex_32

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### Frontend (`apps/web/.env.local`)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## API Endpoints

### Agents
- `GET /api/v1/agents` - List all agents
- `POST /api/v1/agents` - Create agent (with image upload)
- `GET /api/v1/agents/{id}` - Get agent details
- `PUT /api/v1/agents/{id}` - Update agent
- `DELETE /api/v1/agents/{id}` - Delete agent

### Voices
- `GET /api/v1/voices` - List all voices
- `POST /api/v1/voices` - Register voice
- `DELETE /api/v1/voices/{id}` - Delete voice

### Jobs
- `GET /api/v1/jobs` - List jobs (with filters)
- `POST /api/v1/jobs` - Create job (start video generation)
- `GET /api/v1/jobs/{id}` - Get job status and details
- `POST /api/v1/jobs/{id}/cancel` - Cancel running job

## Troubleshooting

### Docker services won't start
```bash
# Stop all containers
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Start fresh
docker-compose up -d
```

### Database connection errors
```bash
# Check if Postgres is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Test connection
docker exec -it avatar-postgres psql -U avatar_user -d avatar_db
```

### MinIO bucket not found
```bash
# Recreate bucket
docker-compose up minio-init
```

### Celery worker not processing jobs
```bash
# Check Redis connection
redis-cli -h localhost -p 6379 ping

# Check Celery logs
celery -A avatar_api.infrastructure.tasks.celery_app inspect active
```

## Cost Estimation

Approximate costs per video generation:
- Script generation (Gemini Flash): ~$0.001
- Image generation (3 images): ~$0.006
- Video generation (15 seconds): ~$1.50
- **Total**: ~$1.51 per video

Cost guardrails are configured to prevent jobs exceeding `MAX_COST_PER_JOB_USD`.

## Contributing

1. Create a feature branch from `main`
2. Follow the guidelines in `.cursorrules`
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

Private project - All rights reserved.

## Support

For issues or questions, please contact the development team.

