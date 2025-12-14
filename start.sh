#!/bin/bash

#######################################################################################
# Avatar Generator - Complete Project Startup Script
# Description: Starts all services (Docker, API, Celery, Web) with graceful shutdown
# Usage: ./start.sh [--fresh]
# Options:
#   --fresh    Force recreate all Docker containers and volumes (clean slate)
# Exit: Press Ctrl+C for graceful shutdown
#######################################################################################

set -e  # Exit on error

# Parse command line arguments
FRESH_START=false
if [[ "$1" == "--fresh" ]]; then
    FRESH_START=true
    shift
fi

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# PIDs storage
declare -a PIDS=()
declare -a SERVICE_NAMES=()

# Project directories
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
API_DIR="${PROJECT_ROOT}/apps/api"
WEB_DIR="${PROJECT_ROOT}/apps/web"

#######################################################################################
# Helper Functions
#######################################################################################

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_step() {
    echo -e "\n${MAGENTA}==>${NC} ${CYAN}$1${NC}\n"
}

# Cleanup function for graceful shutdown
cleanup() {
    log_step "Shutting down all services gracefully..."
    
    # Kill all background processes
    for i in "${!PIDS[@]}"; do
        local pid="${PIDS[$i]}"
        local service_name="${SERVICE_NAMES[$i]}"
        
        if ps -p "$pid" > /dev/null 2>&1; then
            log_info "Stopping ${service_name} (PID: ${pid})..."
            kill -TERM "$pid" 2>/dev/null || true
        fi
    done
    
    # Wait for all processes to terminate gracefully
    log_info "Waiting for processes to terminate..."
    for pid in "${PIDS[@]}"; do
        if ps -p "$pid" > /dev/null 2>&1; then
            wait "$pid" 2>/dev/null || true
        fi
    done
    
    # Stop Docker services
    log_info "Stopping Docker services..."
    cd "${PROJECT_ROOT}"
    docker-compose down
    
    log_success "All services stopped successfully!"
    exit 0
}

# Register cleanup function for SIGINT and SIGTERM
trap cleanup SIGINT SIGTERM

# Check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Wait for a service to be ready
wait_for_service() {
    local service_name=$1
    local check_command=$2
    local max_attempts=30
    local attempt=0
    
    log_info "Waiting for ${service_name} to be ready..."
    
    while ! eval "$check_command" > /dev/null 2>&1; do
        attempt=$((attempt + 1))
        if [ $attempt -ge $max_attempts ]; then
            log_error "${service_name} failed to start after ${max_attempts} attempts"
            cleanup
            exit 1
        fi
        echo -n "."
        sleep 2
    done
    
    echo ""
    log_success "${service_name} is ready!"
}

#######################################################################################
# Pre-flight Checks
#######################################################################################

log_step "Running pre-flight checks..."

# Check required commands
REQUIRED_COMMANDS=("docker" "docker-compose" "uv" "node" "npm")
for cmd in "${REQUIRED_COMMANDS[@]}"; do
    if ! command_exists "$cmd"; then
        log_error "Required command not found: ${cmd}"
        log_error "Please install ${cmd} before running this script"
        exit 1
    fi
done

log_success "All required commands are available"

# Check if .env file exists
if [ ! -f "${API_DIR}/.env" ]; then
    log_warning ".env file not found in ${API_DIR}"
    log_info "Creating .env from env.example..."
    
    if [ -f "${API_DIR}/env.example" ]; then
        cp "${API_DIR}/env.example" "${API_DIR}/.env"
        log_success ".env file created!"
        log_warning "⚠️  IMPORTANT: Edit ${API_DIR}/.env and add your Google API credentials!"
        log_info "Press Enter to continue after updating .env, or Ctrl+C to exit..."
        read -r
    else
        log_error "env.example not found in ${API_DIR}"
        log_info "Please create a .env file manually"
        exit 1
    fi
fi

#######################################################################################
# Step 1: Start Docker Services
#######################################################################################

log_step "Step 1: Starting Docker services (PostgreSQL, Redis, MinIO)..."

cd "${PROJECT_ROOT}"

# Handle fresh start option
if [ "$FRESH_START" = true ]; then
    log_warning "Fresh start requested - removing all containers and volumes..."
    docker-compose down -v
    log_success "Cleanup complete. Starting with fresh containers..."
else
    # Check if containers exist and might have stale data
    if docker ps -a --format '{{.Names}}' | grep -q "avatar-postgres"; then
        log_info "Existing containers found. Checking database configuration..."
        
        # Start containers if they're not running
        docker-compose up -d
        
        # Wait a bit for PostgreSQL to start
        sleep 3
        
        # Test if the user exists
        if ! docker exec avatar-postgres psql -U postgres -tAc "SELECT 1 FROM pg_roles WHERE rolname='avatar_user'" 2>/dev/null | grep -q 1; then
            log_warning "Database user 'avatar_user' not found in existing PostgreSQL container"
            log_info "This usually happens when the container was created with different settings"
            log_warning "Removing old containers and volumes to start fresh..."
            docker-compose down -v
            log_success "Cleanup complete. Recreating containers with correct configuration..."
        fi
    fi
fi

# Start Docker Compose in detached mode
docker-compose up -d

# Wait for services to be healthy
log_info "Waiting for PostgreSQL to fully initialize..."

# Give PostgreSQL time to complete initialization (it restarts after running init scripts)
sleep 10

# Wait for PostgreSQL to be accepting connections (running on port 54320 to avoid conflicts)
wait_for_service "PostgreSQL" "docker exec avatar-postgres pg_isready -U avatar_user -d avatar_db"

# Additional verification - try to actually connect and run a query (inside container)
log_info "Verifying database connection (internal)..."
max_attempts=10
attempt=0
while ! docker exec avatar-postgres psql -U avatar_user -d avatar_db -c "SELECT 1" >/dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ $attempt -ge $max_attempts ]; then
        log_error "Could not connect to database after ${max_attempts} attempts"
        cleanup
        exit 1
    fi
    echo -n "."
    sleep 2
done
echo ""
log_success "Database connection verified (internal)!"

# Critical: Verify TCP connection from host (how Alembic/app will connect)
log_info "Verifying TCP connection from host (this is how the app connects)..."
cd "${API_DIR}"
attempt=0
max_attempts=20

# Create a simple Python script to test the connection
cat > /tmp/test_db_connection.py << 'EOTEST'
import asyncio
import sys
try:
    import asyncpg
    
    async def test_connection():
        try:
            conn = await asyncpg.connect(
                host='localhost',
                port=54320,
                user='avatar_user',
                password='avatar_pass',
                database='avatar_db',
                timeout=5
            )
            await conn.execute('SELECT 1')
            await conn.close()
            return True
        except Exception as e:
            return False
    
    result = asyncio.run(test_connection())
    sys.exit(0 if result else 1)
except ImportError:
    # asyncpg not available, skip test
    sys.exit(0)
EOTEST

while ! uv run python /tmp/test_db_connection.py >/dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ $attempt -ge $max_attempts ]; then
        log_error "Could not connect via TCP from host after ${max_attempts} attempts"
        log_error "The database is running but not accepting external TCP connections"
        log_info "Checking PostgreSQL logs..."
        docker logs avatar-postgres --tail 30
        rm -f /tmp/test_db_connection.py
        cleanup
        exit 1
    fi
    echo -n "."
    sleep 3
done

rm -f /tmp/test_db_connection.py
echo ""
log_success "TCP connection from host verified!"
cd "${PROJECT_ROOT}"

wait_for_service "Redis" "docker exec avatar-redis valkey-cli ping"
wait_for_service "MinIO" "curl -f http://localhost:9000/minio/health/live"

log_success "All Docker services are running"

#######################################################################################
# Step 2: Run Database Migrations
#######################################################################################

log_step "Step 2: Running database migrations..."

cd "${API_DIR}"

# Run Alembic migrations
log_info "Running Alembic migrations..."
uv run alembic upgrade head

log_success "Database migrations completed"

#######################################################################################
# Step 3: Start FastAPI Server
#######################################################################################

log_step "Step 3: Starting FastAPI server..."

cd "${API_DIR}"

# Start uvicorn in background
uv run uvicorn avatar_api.main:app --host 0.0.0.0 --port 8000 --reload > /tmp/avatar-api.log 2>&1 &
API_PID=$!
PIDS+=("$API_PID")
SERVICE_NAMES+=("FastAPI")

log_info "FastAPI server starting (PID: ${API_PID})..."

# Wait for API to be ready
wait_for_service "FastAPI" "curl -f http://localhost:8000/api/v1/health"

log_success "FastAPI server is running at http://localhost:8000"
log_info "API logs: tail -f /tmp/avatar-api.log"

#######################################################################################
# Step 4: Start Celery Worker
#######################################################################################

log_step "Step 4: Starting Celery worker..."

cd "${API_DIR}"

# Start Celery worker in background
uv run celery -A avatar_api.infrastructure.tasks.celery_app worker --loglevel=info > /tmp/avatar-celery.log 2>&1 &
CELERY_PID=$!
PIDS+=("$CELERY_PID")
SERVICE_NAMES+=("Celery")

log_info "Celery worker starting (PID: ${CELERY_PID})..."
sleep 3  # Give Celery time to start

if ps -p "$CELERY_PID" > /dev/null; then
    log_success "Celery worker is running"
    log_info "Celery logs: tail -f /tmp/avatar-celery.log"
else
    log_error "Celery worker failed to start"
    cleanup
    exit 1
fi

#######################################################################################
# Step 5: Start Next.js Development Server
#######################################################################################

log_step "Step 5: Starting Next.js development server..."

cd "${WEB_DIR}"

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    log_info "Installing Node.js dependencies..."
    npm install
fi

# Start Next.js in background
npm run dev > /tmp/avatar-web.log 2>&1 &
WEB_PID=$!
PIDS+=("$WEB_PID")
SERVICE_NAMES+=("Next.js")

log_info "Next.js server starting (PID: ${WEB_PID})..."

# Wait for Next.js to be ready
wait_for_service "Next.js" "curl -f http://localhost:3000"

log_success "Next.js server is running at http://localhost:3000"
log_info "Web logs: tail -f /tmp/avatar-web.log"

#######################################################################################
# All Services Running
#######################################################################################

log_step "All services are running successfully!"

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║${NC}              ${CYAN}Avatar Generator - Services Running${NC}              ${GREEN}║${NC}"
echo -e "${GREEN}╠════════════════════════════════════════════════════════════════╣${NC}"
echo -e "${GREEN}║${NC} ${YELLOW}Service${NC}           ${YELLOW}URL${NC}                              ${YELLOW}Status${NC}    ${GREEN}║${NC}"
echo -e "${GREEN}╠════════════════════════════════════════════════════════════════╣${NC}"
echo -e "${GREEN}║${NC} Web App          http://localhost:3000               ${GREEN}✓${NC}         ${GREEN}║${NC}"
echo -e "${GREEN}║${NC} API              http://localhost:8000               ${GREEN}✓${NC}         ${GREEN}║${NC}"
echo -e "${GREEN}║${NC} API Docs         http://localhost:8000/docs          ${GREEN}✓${NC}         ${GREEN}║${NC}"
echo -e "${GREEN}║${NC} PostgreSQL       localhost:54320                      ${GREEN}✓${NC}         ${GREEN}║${NC}"
echo -e "${GREEN}║${NC} Redis            localhost:6379                      ${GREEN}✓${NC}         ${GREEN}║${NC}"
echo -e "${GREEN}║${NC} MinIO API        http://localhost:9000               ${GREEN}✓${NC}         ${GREEN}║${NC}"
echo -e "${GREEN}║${NC} MinIO Console    http://localhost:9001               ${GREEN}✓${NC}         ${GREEN}║${NC}"
echo -e "${GREEN}╠════════════════════════════════════════════════════════════════╣${NC}"
echo -e "${GREEN}║${NC} ${YELLOW}Logs:${NC}                                                         ${GREEN}║${NC}"
echo -e "${GREEN}║${NC}   • API:    tail -f /tmp/avatar-api.log                     ${GREEN}║${NC}"
echo -e "${GREEN}║${NC}   • Celery: tail -f /tmp/avatar-celery.log                  ${GREEN}║${NC}"
echo -e "${GREEN}║${NC}   • Web:    tail -f /tmp/avatar-web.log                     ${GREEN}║${NC}"
echo -e "${GREEN}╠════════════════════════════════════════════════════════════════╣${NC}"
echo -e "${GREEN}║${NC} ${RED}Press Ctrl+C to stop all services gracefully${NC}              ${GREEN}║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

#######################################################################################
# Keep script running and wait for signals
#######################################################################################

# Wait indefinitely (until Ctrl+C)
while true; do
    # Check if any process has died
    for i in "${!PIDS[@]}"; do
        pid="${PIDS[$i]}"
        service_name="${SERVICE_NAMES[$i]}"
        
        if ! ps -p "$pid" > /dev/null 2>&1; then
            log_error "${service_name} (PID: ${pid}) has stopped unexpectedly!"
            log_info "Check logs for details: /tmp/avatar-*.log"
            cleanup
            exit 1
        fi
    done
    
    sleep 5
done

