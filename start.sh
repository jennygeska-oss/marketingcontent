#!/bin/sh
set -e
flask --app "app:create_app('production')" db upgrade
exec gunicorn --bind "0.0.0.0:${PORT:-8000}" "app:create_app('production')"
