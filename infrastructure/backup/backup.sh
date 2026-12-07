#!/usr/bin/env sh
# CityPulse backup: MySQL dump + uploaded media archive.
# Usage: infrastructure/backup/backup.sh  (run from the repository root)
set -eu

BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
STAMP="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP_DIR"

# Database: consistent dump from inside the MySQL container.
docker compose exec -T mysql sh -c \
  'exec mysqldump --single-transaction --quick -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' \
  > "$BACKUP_DIR/db-$STAMP.sql"

# Uploaded media (complaint attachments).
docker compose exec -T backend tar czf - -C /app media \
  > "$BACKUP_DIR/media-$STAMP.tar.gz"

# Retention.
find "$BACKUP_DIR" -name 'db-*.sql' -mtime +"$RETENTION_DAYS" -delete
find "$BACKUP_DIR" -name 'media-*.tar.gz' -mtime +"$RETENTION_DAYS" -delete

echo "Backup written to $BACKUP_DIR (db-$STAMP.sql, media-$STAMP.tar.gz)"
