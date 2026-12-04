#!/usr/bin/env bash
# Орналастыруды автоматтандыру: ./scripts/deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."

log() { echo "[deploy] $*"; }

command -v docker >/dev/null || { log "Docker табылмады"; exit 1; }

if [ ! -f .env ]; then
  cp .env.example .env
  log ".env жасалды. POSTGRES_PASSWORD мәнін өзгертіп, скриптті қайта іске қосыңыз."
  exit 1
fi

if [ -d .git ] && git remote | grep -q .; then
  log "git pull"
  git pull --ff-only
fi

log "Бейнені құрастыру"
docker compose build

log "Сервистерді іске қосу"
docker compose up -d

PORT=$(grep -E '^APP_PORT=' .env | cut -d= -f2 || true)
PORT=${PORT:-8000}

log "/health тексеруі (60 с дейін күту)"
for i in $(seq 1 30); do
  if curl -fsS "http://localhost:${PORT}/health" >/dev/null 2>&1; then
    log "Қосымша дайын (${i}-әрекет)"
    ./scripts/status.sh
    exit 0
  fi
  sleep 2
done

log "ҚАТЕ: қосымша уақытында жауап бермеді. Соңғы логтар:"
docker compose logs --tail=30 app
exit 1
