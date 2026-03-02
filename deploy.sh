#!/bin/bash
set -e

./init.sh

echo "=== Начинаю развёртывание... ==="

cd /opt/notka_bot || exit

echo "Забираю свежий код из git..."
git pull origin main

if git diff --name-only HEAD~1 HEAD | grep -qE "(services/backend/Dockerfile|services/backend/requirements.txt)"; then
    echo "Изменился Dockerfile или requirements.txt для backend. Пересобираю образ 'backend'..."
    docker-compose build backend
else
    echo "Критичных изменений для backend не найдено. Пропускаю пересборку."
fi

if git diff --name-only HEAD~1 HEAD | grep -qE "(services/bot/Dockerfile|services/bot/requirements.txt)"; then
    echo "Изменился Dockerfile или requirements.txt для bot. Пересобираю образ 'bot'..."
    docker-compose build bot
else
    echo "Критичных изменений для bot не найдено. Пропускаю пересборку."
fi

echo "Перезапускаю сервисы..."
docker-compose up -d --force-recreate --no-deps backend worker beat bot nginx

echo "Очищаю старые Docker-образы..."
docker image prune -f

echo "=== Развёртывание успешно завершено! ==="