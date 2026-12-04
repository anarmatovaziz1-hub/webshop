#!/usr/bin/env bash
# Күйді тексеру: ./scripts/status.sh
set -uo pipefail
cd "$(dirname "$0")/.."
PORT=$(grep -E '^APP_PORT=' .env 2>/dev/null | cut -d= -f2)
PORT=${PORT:-8000}

echo "== docker compose ps =="
docker compose ps
echo
echo "== /health =="
if curl -fsS "http://localhost:${PORT}/health"; then echo; else echo "Қолжетімсіз (HTTP қате)"; fi
echo
echo "== docker stats =="
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}"
echo
echo "== Соңғы қателер (app логы) =="
docker compose logs --tail=200 app 2>&1 | grep -iE "error|exception|traceback" | tail -n 5 || echo "Қате жоқ"
