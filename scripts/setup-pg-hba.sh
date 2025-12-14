#!/bin/bash
# Script to configure pg_hba.conf for Docker host access

set -e

# Copy custom pg_hba.conf
if [ -f "/docker-entrypoint-initdb.d/custom-pg_hba.conf" ]; then
    cp /docker-entrypoint-initdb.d/custom-pg_hba.conf "$PGDATA/pg_hba.conf"
    echo "Custom pg_hba.conf applied"
    
    # Reload PostgreSQL configuration
    pg_ctl reload -D "$PGDATA"
fi

