#!/bin/bash

#######################################################################################
# Avatar Generator - Stop All Services Script
# Description: Stops all running services (Docker, API, Celery, Web)
# Usage: ./stop.sh
#######################################################################################

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_step() {
    echo -e "\n${CYAN}==>${NC} $1\n"
}

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

log_step "Stopping all Avatar Generator services..."

# Kill Node.js processes (Next.js)
log_info "Stopping Next.js..."
pkill -f "next dev" || true

# Kill Python processes (FastAPI, Celery)
log_info "Stopping FastAPI and Celery..."
pkill -f "uvicorn avatar_api" || true
pkill -f "celery.*avatar_api" || true

# Stop Docker services
log_info "Stopping Docker services..."
cd "${PROJECT_ROOT}"
docker-compose down

# Clean up log files (optional)
log_info "Cleaning up log files..."
rm -f /tmp/avatar-*.log

log_success "All services stopped!"

echo ""
echo -e "${GREEN}✓${NC} Avatar Generator services have been stopped"
echo -e "${YELLOW}Note:${NC} Data in Docker volumes has been preserved"
echo -e "      Run ${CYAN}docker-compose down -v${NC} to remove volumes"
echo ""

