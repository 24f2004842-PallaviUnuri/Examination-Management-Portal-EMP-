#!/usr/bin/env bash
set -e

BACKEND_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$BACKEND_DIR")"
FRONTEND_DIR="$ROOT_DIR/frontend"
PYTHON="$ROOT_DIR/venv-emp/bin/python"

if [[ ! -x "$PYTHON" ]]; then
    echo "Virtual environment Python not found: $PYTHON"
    exit 1
fi

pids=()

cleanup() {
    echo "Stopping EMP services..."
    for pid in "${pids[@]}"; do
        kill "$pid" 2>/dev/null || true
    done
    wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Starting Redis..."
redis-server --daemonize yes

cd "$BACKEND_DIR"

echo "Starting Flask..."
"$PYTHON" app.py &
pids+=("$!")

echo "Starting Celery worker..."
"$PYTHON" -m celery -A run_celery.celery worker --loglevel=info &
pids+=("$!")

echo "Starting Celery Beat..."
"$PYTHON" -m celery -A run_celery.celery beat --loglevel=info &
pids+=("$!")

echo "Starting Vue frontend..."
cd "$FRONTEND_DIR"
npm run dev