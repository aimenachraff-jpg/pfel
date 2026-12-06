#!/usr/bin/env bash
# Render start step.
# The free plan wipes the filesystem on every restart or spin-down, so the
# SQLite database and collected static files are rebuilt on each boot.
set -o errexit

python manage.py migrate --noinput
python manage.py collectstatic --noinput
if [ -n "${DEMO_PASSWORD:-}" ]; then
  python manage.py seed_demo --password "$DEMO_PASSWORD"
else
  python manage.py seed_demo
fi

exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers 2 \
  --timeout 60 \
  --access-logfile -
