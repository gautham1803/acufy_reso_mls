#!/bin/bash
set -e

HOST="${APP_DB_HOST:-localhost}"
PORT="${APP_DB_PORT:-5432}"
USER="${APP_DB_USERNAME:-postgres}"

echo "⏳ Waiting for PostgreSQL at ${HOST}:${PORT}..."
until pg_isready -h "$HOST" -p "$PORT" -U "$USER" -q; do
  sleep 1
done
echo "✅ PostgreSQL ready"

echo "🔄 Running database migrations..."
alembic upgrade head
echo "✅ Migrations complete"

echo "🚀 Starting application..."
exec "$@"
