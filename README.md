# WebShop — Интернет-дүкен (СӨЖ №15, 4-нұсқа)

Каталог, себет және тапсырыс прототипі. Стек: Python/Flask, PostgreSQL 16, Docker Compose, GitHub Actions.

## Іске қосу
```bash
cp .env.example .env        # POSTGRES_PASSWORD өзгертіңіз
./scripts/deploy.sh
curl localhost:8000/health
```

## API
| Әдіс | Жол | Сипаттама |
|---|---|---|
| GET | /health | қосымша және ДҚ күйі |
| GET/POST | /products, /products?q= | каталог, іздеу, қосу |
| POST | /cart/<user>/items | себетке қосу `{"product_id":1,"qty":2}` |
| GET | /cart/<user> | себет және жалпы сома |
| POST | /orders | тапсырыс беру `{"user":"ali"}` |
| GET | /orders/<id> | тапсырыс |

## Тесттер (ДҚ-мен)
```bash
docker run -d --name pgtest -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=shop -e POSTGRES_DB=shop_test -p 5432:5432 postgres:16.4-alpine
pip install -r app/requirements-dev.txt && pytest -v
```

## Бэкап / қалпына келтіру
```bash
./scripts/backup.sh
./scripts/restore.sh backups/shop_<уақыт>.sql.gz
# cron (күн сайын 02:00): 0 2 * * * cd /path/webshop && ./scripts/backup.sh
```

## Мониторинг және аудит
`./scripts/status.sh`, `docker compose logs -f app`, `docker stats`, `./scripts/audit.sh`

## Git тармақтары
`main` — тұрақты нұсқа, `feature/*` — жаңа функциялар, PR арқылы main-ге қосылады.

Демо: ./scripts/demo.sh
