#!/bin/bash

BACKUP_DIR="/var/lib/influxdb/backups"
BACKUP_DEST="/var/lib/influxdb/backups/tickers"
BACKUP_DEST_ALT="/var/lib/influxdb/backups/tickers_temp"
HOST="127.0.0.1:8088"

# Drop privileges to influxdb user
if [[ "$(id -u)" -eq 0 ]]; then
    exec sudo -H -u influxdb $0 "$@"
    echo "This should never execute, script restarts as influxdb"

# Else not running as root, do backup
else

    # Make sure backup directory exists (it should)
    if [[ ! -e ${BACKUP_DIR} ]]; then
        mkdir ${BACKUP_DIR}
    fi

    # If destination folder does not exist, create it and back up
    if [[ ! -e ${BACKUP_DEST} ]]; then
        mkdir ${BACKUP_DEST}
        influxd backup -portable -host ${HOST} ${BACKUP_DEST}

    # Else a prev backup is there, create a temp and then overwrite
    else
        mkdir ${BACKUP_DEST_ALT}
        influxd backup -portable -host ${HOST} ${BACKUP_DEST_ALT}
        rm -rf ${BACKUP_DEST}
        mv ${BACKUP_DEST_ALT} ${BACKUP_DEST}
    fi
fi