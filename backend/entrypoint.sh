#!/bin/sh
set -e

echo "Esperando y aplicando migraciones de base de datos..."
python manage.py makemigrations users groups --noinput
python manage.py migrate --noinput

echo "Iniciando servidor Django en 0.0.0.0:8000..."
exec "$@"

