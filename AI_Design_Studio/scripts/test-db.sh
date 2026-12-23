#!/usr/bin/env bash
# Start a throwaway PostgreSQL for the tests and print the variable to export:
#   eval "$(scripts/test-db.sh)"
set -euo pipefail
name=studio-test-db
port=${TEST_DB_PORT:-55432}
if [ -z "$(docker ps -q -f name="^${name}$")" ]; then
  docker run -d --rm --name "$name" -e POSTGRES_PASSWORD=postgres \
    -p "127.0.0.1:${port}:5432" postgres:17-alpine >/dev/null
  until docker exec "$name" pg_isready -q -h 127.0.0.1 -U postgres; do sleep 0.5; done
fi
echo "export TEST_DATABASE_ADMIN_URL=postgresql://postgres:postgres@127.0.0.1:${port}/postgres"
