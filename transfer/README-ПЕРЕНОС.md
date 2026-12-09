# GeeksPro Control 2.0 — пакет для переноса (09.12.2026)

Состав:
- code-GeeksProControl2.0.bundle — весь git-репозиторий (все ветки и история). Прод-коммит: ae52de3
  Развернуть: git clone code-GeeksProControl2.0.bundle GeeksProControl2.0
- data/gp2.dump — свежий дамп PostgreSQL 16 (pg_dump -Fc), data/media.tar.gz — загруженные файлы, SHA256SUMS — контрольные суммы
- env.prod — боевой .env (СЕКРЕТЫ: SECRET_KEY, пароли БД, TELEGRAM_BOT_TOKEN и др.) — хранить только у ответственного
- nginx-geekspro.zeastudio.su.conf — текущий конфиг nginx (прокси на 127.0.0.1:8100, static/media)
- cron-backup-script.sh, cron.d-geekspro2-backup — ежедневный бэкап (03:40)

Порядок переноса:
1. Клонировать код из bundle, положить env.prod как .env (поправить POSTGRES_* при необходимости).
2. scripts/gp2-compose.sh --prod up -d db redis
3. Восстановить базу:
   scripts/gp2-compose.sh --prod exec -T db sh -c 'pg_restore --no-owner --role="$POSTGRES_USER" -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < data/gp2.dump
4. Распаковать media: tar xzf data/media.tar.gz -C storage/  (проверить, что файлы легли в storage/media)
5. scripts/gp2-compose.sh --prod --profile bot up -d --build ; проверка: curl 127.0.0.1:8100/healthz/
6. ВАЖНО про Telegram-бота: бот работает в режиме polling — одновременно может работать только ОДНА копия.
   Перед запуском бота у себя сообщите нам — мы остановим бота на нашем сервере.
7. Домен geekspro.zeastudio.su остаётся прежним: сообщите IP нового сервера — мы переключим DNS (A-запись),
   после этого выпустите SSL (certbot --nginx -d geekspro.zeastudio.su -d gpro.zeastudio.su).
8. Финальный шаг: за ~1 час до переключения DNS мы делаем последний свежий дамп (данные, внесённые после 09.12),
   его нужно восстановить повторно (шаг 3) перед переключением.
