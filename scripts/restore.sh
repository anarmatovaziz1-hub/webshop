#!/usr/bin/env bash
# Дамптан қалпына келтіру: ./scripts/restore.sh backups/shop_YYYYMMDD_HHMMSS.sql.gz
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a

FILE="${1:-}"
[ -f "$FILE" ] || { echo "Қолданылуы: $0 <дамп.sql.gz>"; exit 1; }

echo "Қалпына келтіру: $FILE"
gunzip -c "$FILE" | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"
echo "Дайын. Тексеру:"
docker compose exec -T db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT count(*) AS products FROM products;"
