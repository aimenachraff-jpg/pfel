#!/usr/bin/env bash
# Render build step: install dependencies and prepare the app.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
if [ -n "${DEMO_PASSWORD:-}" ]; then
  python manage.py seed_demo --password "$DEMO_PASSWORD"
else
  python manage.py seed_demo
fi
