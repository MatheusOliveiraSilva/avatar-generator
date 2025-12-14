-- Initialization script for PostgreSQL
-- This runs automatically when the container is first created

-- The user and database are already created by environment variables
-- This file is here for any additional setup if needed in the future

-- Grant all privileges (backup/ensure)
GRANT ALL PRIVILEGES ON DATABASE avatar_db TO avatar_user;

