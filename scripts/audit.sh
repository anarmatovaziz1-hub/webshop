#!/usr/bin/env bash
# Базалық қауіпсіздік аудиті: ./scripts/audit.sh
set -uo pipefail
cd "$(dirname "$0")/.."

echo "== 1. Контейнер пайдаланушысы (root болмауы керек) =="
docker compose exec -T app id

echo; echo "== 2. Сыртқа ашық порттар =="
docker compose ps --format "table {{.Service}}\t{{.Ports}}"
docker compose ps db --format '{{.Ports}}' | grep -q '0.0.0.0' \
  && echo "ЕСКЕРТУ: db порты сыртқа ашық!" || echo "OK: db порты сыртқа ашылмаған"

echo; echo "== 3. .env Git-те бақыланбайды ма? =="
if [ -d .git ] && git ls-files --error-unmatch .env >/dev/null 2>&1; then
  echo "ЕСКЕРТУ: .env репозиторийде!"
else
  echo "OK: .env репозиторийде жоқ"
fi

echo; echo "== 4. Ресурс шектеулері =="
docker inspect -f '{{.Name}} mem={{.HostConfig.Memory}}' $(docker compose ps -q)

echo; echo "== 5. (қосымша) бейне осалдықтары, Trivy орнатылған болса =="
if command -v trivy >/dev/null; then trivy image --severity HIGH,CRITICAL webshop-app:1.0; else echo "Trivy жоқ, өткізілді"; fi
