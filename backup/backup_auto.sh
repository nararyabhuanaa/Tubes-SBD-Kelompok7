#!/bin/bash

BACKUP_DIR="./backup/hasil_backup"
CONTAINER_NAME="tubes_sbd_mysql"
DB_NAME="IF_05_03"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/full_backup_${DB_NAME}_${TIMESTAMP}.sql"
LOG_FILE="$BACKUP_DIR/backup_history.log"

mkdir -p "$BACKUP_DIR"

echo "[$TIMESTAMP] Memulai proses backup database $DB_NAME..." | tee -a "$LOG_FILE"

docker exec "$CONTAINER_NAME" mysqldump -u root --single-transaction --flush-logs --master-data=2 "$DB_NAME" > "$BACKUP_FILE"

if [ $? -eq 0 ] && [ -s "$BACKUP_FILE" ]; then
    gzip -f "$BACKUP_FILE"
    FILE_SIZE=$(ls -lh "${BACKUP_FILE}.gz" | awk '{print $5}')
    echo "[$TIMESTAMP] SUKSES: Backup tersimpan di ${BACKUP_FILE}.gz ($FILE_SIZE)" | tee -a "$LOG_FILE"
else
    echo "[$TIMESTAMP] GAGAL: Proses mysqldump mengalami error!" | tee -a "$LOG_FILE"
    exit 1
fi

find "$BACKUP_DIR" -name "full_backup_${DB_NAME}_*.sql.gz" -type f -mtime +7 -delete
echo "[$TIMESTAMP] Rotasi retensi 7 hari selesai dijalankan." | tee -a "$LOG_FILE"