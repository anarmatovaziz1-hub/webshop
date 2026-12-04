#!/usr/bin/env bash
# SQL-дамп жасау: ./scripts/backup.sh  (cron-ға қоюға болады)
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a

mkdir -p backups
FILE="backups/shop_$(date +%Y%m%d_%H%M%S).sql.gz"

docker compose exec -T db pg_dump -U "$POSTGRES_USER" --clean --if-exists "$POSTGRES_DB" \
  | gzip > "$FILE"

# дамп бос емес екенін тексеру
[ -s "$FILE" ] || { echo "ҚАТЕ: дамп бос"; rm -f "$FILE"; exit 1; }
echo "Дамп сақталды: $FILE"

# ескілерін өшіру (соңғы BACKUP_KEEP файл қалады)
KEEP=${BACKUP_KEEP:-7}
ls -1t backups/shop_*.sql.gz 2>/dev/null | tail -n +$((KEEP + 1)) | xargs -r rm -f
