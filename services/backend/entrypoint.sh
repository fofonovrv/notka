#!/bin/sh
set -e 

if [ "$SERVICE_ROLE" = "backend" ]; then
    echo "Running migrations..."
    # python manage.py migrate --noinput
    
    echo "Collecting static files..."
    python manage.py collectstatic --noinput
fi

exec "$@"