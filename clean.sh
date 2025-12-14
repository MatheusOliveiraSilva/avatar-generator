#!/bin/bash

#######################################################################################
# Avatar Generator - Cleanup Script
# Description: Removes all containers, volumes, and temporary files
# Usage: ./clean.sh
# WARNING: This will delete all data in the database and MinIO!
#######################################################################################

# Color codes for output
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ""
log_warning "⚠️  This will remove ALL Docker containers, volumes, and data!"
echo ""
echo -e "This includes:"
echo -e "  • All database data (PostgreSQL)"
echo -e "  • All cached data (Redis)"
echo -e "  • All uploaded files (MinIO)"
echo -e "  • All containers"
echo ""
read -p "Are you sure you want to continue? (yes/no): " -r
echo

if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
    log_info "Cleanup cancelled"
    exit 0
fi

log_info "Stopping and removing all containers and volumes..."

cd "${PROJECT_ROOT}"

# Stop all running processes
log_info "Stopping running processes..."
pkill -f "next dev" 2>/dev/null || true
pkill -f "uvicorn avatar_api" 2>/dev/null || true
pkill -f "celery.*avatar_api" 2>/dev/null || true

# Remove Docker containers and volumes
log_info "Removing Docker containers and volumes..."
docker-compose down -v

# Clean up log files
log_info "Removing log files..."
rm -f /tmp/avatar-*.log

# Optional: Clean Python cache
log_info "Cleaning Python cache..."
find "${PROJECT_ROOT}/apps/api" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find "${PROJECT_ROOT}/apps/api" -type f -name "*.pyc" -delete 2>/dev/null || true

# Optional: Clean Node modules (commented out by default)
# log_info "Removing node_modules..."
# rm -rf "${PROJECT_ROOT}/apps/web/node_modules"

log_success "Cleanup complete!"
echo ""
echo -e "${GREEN}✓${NC} All containers and data removed"
echo -e "${GREEN}✓${NC} Log files cleaned"
echo -e "${GREEN}✓${NC} Python cache cleaned"
echo ""
echo -e "To start fresh, run: ${BLUE}./start.sh --fresh${NC}"
echo ""

