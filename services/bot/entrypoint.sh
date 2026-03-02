#!/bin/sh
set -e

# Если нужно что-то вывести перед стартом
echo "Starting Bot service..."

# Передаем управление команде CMD
exec "$@"