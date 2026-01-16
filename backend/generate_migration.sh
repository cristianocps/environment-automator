#!/bin/bash
# Script to generate Alembic migrations
# Usage: ./generate_migration.sh "migration message"

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 \"migration message\""
    echo "Example: $0 \"Initial migration: create all tables\""
    exit 1
fi

MESSAGE="$1"

echo "Generating Alembic migration: $MESSAGE"
echo ""

# Check if we're in Docker or local
if [ -f /.dockerenv ] || [ -n "$DOCKER_CONTAINER" ]; then
    # Running in Docker
    echo "Running in Docker container..."
    alembic revision --autogenerate -m "$MESSAGE"
else
    # Running locally - use Docker Compose
    echo "Running via Docker Compose..."
    cd "$(dirname "$0")/.."
    docker compose exec backend alembic revision --autogenerate -m "$MESSAGE"
fi

echo ""
echo "Migration generated successfully!"
echo "Review the migration file in backend/app/migrations/versions/"
echo ""
echo "To apply the migration, run:"
if [ -f /.dockerenv ] || [ -n "$DOCKER_CONTAINER" ]; then
    echo "  alembic upgrade head"
else
    echo "  docker compose exec backend alembic upgrade head"
fi
