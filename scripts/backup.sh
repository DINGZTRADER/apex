#!/bin/bash
# APEX Daily Backup Script
# Run via cron: 0 2 * * * /path/to/backup.sh

set -e

# Configuration
BACKUP_DIR="/backups/apex"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=7

# Database credentials
DB_HOST="${POSTGRES_HOST:-postgres}"
DB_USER="${POSTGRES_USER:-odoo}"
DB_NAME="${POSTGRES_DB:-apex}"
PGPASSWORD="${POSTGRES_PASSWORD:-odoo}"

# Create backup directory
mkdir -p "$BACKUP_DIR"

echo "[$DATE] Starting APEX backup..."

# 1. Backup PostgreSQL database
echo "Backing up PostgreSQL database..."
PGPASSWORD=$PGPASSWORD pg_dump -h $DB_HOST -U $DB_USER $DB_NAME | gzip > "$BACKUP_DIR/db_$DATE.sql.gz"

# 2. Backup Odoo filestore
echo "Backing up Odoo filestore..."
if [ -d "/var/lib/odoo/filestore" ]; then
    tar -czf "$BACKUP_DIR/filestore_$DATE.tar.gz" -C /var/lib/odoo filestore
fi

# 3. Backup uploaded files
echo "Backing up uploads..."
if [ -d "/app/uploads" ]; then
    tar -czf "$BACKUP_DIR/uploads_$DATE.tar.gz" -C /app uploads
fi

# 4. Create combined backup archive
echo "Creating combined archive..."
tar -czf "$BACKUP_DIR/apex_full_$DATE.tar.gz" \
    "$BACKUP_DIR/db_$DATE.sql.gz" \
    "$BACKUP_DIR/filestore_$DATE.tar.gz" 2>/dev/null || true

# 5. Clean up individual files
rm -f "$BACKUP_DIR/db_$DATE.sql.gz"
rm -f "$BACKUP_DIR/filestore_$DATE.tar.gz"
rm -f "$BACKUP_DIR/uploads_$DATE.tar.gz"

# 6. Remove old backups
echo "Cleaning up old backups (older than $RETENTION_DAYS days)..."
find "$BACKUP_DIR" -name "apex_full_*.tar.gz" -type f -mtime +$RETENTION_DAYS -delete

# 7. Optional: Upload to cloud storage
# Uncomment and configure as needed:
# aws s3 cp "$BACKUP_DIR/apex_full_$DATE.tar.gz" s3://your-bucket/backups/
# gsutil cp "$BACKUP_DIR/apex_full_$DATE.tar.gz" gs://your-bucket/backups/

echo "[$DATE] Backup completed: apex_full_$DATE.tar.gz"
echo "Backup size: $(du -h "$BACKUP_DIR/apex_full_$DATE.tar.gz" | cut -f1)"
