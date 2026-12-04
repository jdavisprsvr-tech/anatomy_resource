#!/bin/sh
set -e

echo "Applying database migrations..."
flask --app 'anatomy_resource:create_app("production")' db upgrade

echo "Starting Gunicorn..."
exec gunicorn --bind "0.0.0.0:${PORT:-8000}" 'anatomy_resource:create_app("production")'
