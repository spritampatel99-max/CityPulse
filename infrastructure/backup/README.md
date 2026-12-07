# Backups and restore

## Create a backup

From the repository root, with the stack running:

```sh
sh infrastructure/backup/backup.sh
```

This writes a MySQL dump and a media archive to `./backups/` and keeps 14 days
by default (`RETENTION_DAYS` and `BACKUP_DIR` can be overridden). Store the
output off-host (object storage, another machine) - a backup on the same disk
is not a backup.

## Restore

```sh
# Stop the app so nothing writes while restoring
docker compose stop backend worker beat web

# Database
docker compose exec -T mysql sh -c \
  'exec mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' < backups/db-YYYYmmdd-HHMMSS.sql

# Media
docker compose exec -T backend sh -c 'rm -rf /app/media && mkdir -p /app/media && tar xzf - -C /app' \
  < backups/media-YYYYmmdd-HHMMSS.tar.gz

docker compose start backend worker beat web
```

**Rehearse the restore at least once** before relying on it - an untested
backup is a guess, not a backup.
