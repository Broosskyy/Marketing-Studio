#!/bin/sh
# Backups of the database, inside the backup container. "daily" keeps running, "now [LABEL]" makes one.
set -eu
umask 077
make() {
	name="destroy-$(date -u +%Y%m%d-%H%M%S)${1:+-$1}.dump"
	rm -f /backups/*.part
	pg_dump --format=custom --file="/backups/$name.part"
	# Readable from beginning to end? Only then does it count as a backup.
	pg_restore --file=/dev/null "/backups/$name.part"
	mv "/backups/$name.part" "/backups/$name"
	echo "$name"
}
clean() {
	# Old ones go (deleted accounts must not live on in backups), but never the newest.
	newest=$(ls -1t /backups/destroy-*.dump 2>/dev/null | head -n 1)
	find /backups -maxdepth 1 -name 'destroy-*.dump' -mmin "+$((KEEP_DAYS * 1440))" ! -path "$newest" -exec rm -f {} +
}
case "${1:-}" in
now) make "${2:-}"; clean ;;
daily)
	while true; do
		if [ -z "$(find /backups -maxdepth 1 -name 'destroy-*.dump' -mmin -1430)" ]; then
			if made=$(make ""); then echo "$(date -u +%FT%TZ) backup $made"; clean; else echo "$(date -u +%FT%TZ) BACKUP FAILED"; fi
		fi
		sleep 300
	done ;;
*) echo "usage: backup.sh daily | now [LABEL]" >&2; exit 2 ;;
esac
