#!/usr/bin/env bash
# Render build step: install dependencies and prepare the app.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py seed_demo --password "${DEMO_PASSWORD:-}"
