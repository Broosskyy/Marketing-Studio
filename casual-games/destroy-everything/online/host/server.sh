#!/usr/bin/env bash
# Ein Befehl für alles rund um den eigenen Server. Aufruf ohne Angabe zeigt die Hilfe.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

say() { printf '%s\n' "$*"; }
die() { printf 'FEHLER: %s\n' "$*" >&2; exit 1; }
dc() { docker compose --env-file .env -f compose.yml "$@"; }
value() { sed -n "s/^$1=//p" .env | tail -n 1; }
need_env() { [ -f .env ] || die "Noch nicht eingerichtet. Zuerst: ./server.sh einrichten"; }
image() { printf '%s-server' "$(value DE_PROJECT)"; }
psql_db() { dc exec -T db psql -v ON_ERROR_STOP=1 -qAtX -U destroy "$@"; }

# Waits until the server answers. One that keeps falling over at the start is given up early.
healthy() {
	local end=$((SECONDS + ${1:-90})) falls
	while [ $SECONDS -lt $end ]; do
		falls=$(docker inspect -f '{{.RestartCount}}' "$(dc ps -aq server | head -n 1)" 2>/dev/null || echo 0)
		if [ "$falls" -ge 4 ] && [ "${1:-90}" -gt 5 ]; then return 1; fi
		if dc exec -T server python3 -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=4)" >/dev/null 2>&1; then return 0; fi
		sleep 1
	done
	return 1
}

setup() {
	command -v docker >/dev/null || die "Docker fehlt. Anleitung: docs/11_SERVER.md"
	docker compose version >/dev/null 2>&1 || die "Docker Compose fehlt (Paket docker-compose-v2)."
	command -v openssl >/dev/null || die "openssl fehlt."
	[ -f .env ] && die "Ist schon eingerichtet (.env gibt es). Die Datei enthält das Datenbank-Passwort und wird nicht überschrieben."
	local host="${1:-}" origins="${2:-}"
	[ -n "$host" ] || read -rp "Adresse des Servers (z. B. spiel.example.de): " host
	[[ "$host" =~ ^[A-Za-z0-9.-]+$ ]] || die "Bitte nur die Adresse, ohne https:// und ohne /"
	[ -n "$origins" ] || read -rp "Webseite, auf der das Spiel liegt (z. B. https://name.github.io, leer = keine): " origins
	[[ "$origins" =~ ^(https?://[A-Za-z0-9.:-]+(,https?://[A-Za-z0-9.:-]+)*)?$ ]] || die "Bitte in der Form https://name.github.io, ohne Pfad"
	mkdir -p backups && chmod 755 backups
	(umask 077; printf '%s\n' "DE_PROJECT=${DE_PROJECT:-destroy-everything}" "DE_HOST=$host" "DE_ORIGINS=$origins" "DE_DB_PASSWORD=$(openssl rand -hex 24)" "DE_KEEP_DAYS=14" > .env)
	say "Eingerichtet für $host. Weiter mit: ./server.sh start"
}

start() {
	need_env
	docker image inspect "$(image):current" >/dev/null 2>&1 || dc build server
	dc up -d --remove-orphans
	healthy 120 || { dc logs --tail 40 server; die "Der Server antwortet nicht. Meldungen stehen oben."; }
	say "Läuft: https://$(value DE_HOST)/   Dashboard: https://$(value DE_HOST)/admin"
}

stop() {
	need_env
	say "Laufende Kämpfe dürfen zu Ende gehen (höchstens gut vier Minuten)."
	dc stop
}

backup() { need_env; dc exec -T backup /bin/sh /backup.sh now "${1:-hand}"; }

status() {
	need_env
	dc ps --format 'table {{.Service}}\t{{.Status}}'
	if healthy 5; then say "Server: antwortet"; else say "Server: ANTWORTET NICHT"; fi
	say "Letzte Sicherung: $(ls -1t backups/*.dump 2>/dev/null | head -n 1 || true)"
	say "Freier Platz: $(df -h --output=avail . | tail -n 1 | tr -d ' ')"
	say "Stand: $(git log -1 --format='%h vom %cd' --date=short 2>/dev/null || echo unbekannt)"
}

admin() {
	need_env
	[ -n "${1:-}" ] || die "Aufruf: ./server.sh admin NAME"
	dc exec server python3 server.py --create-admin "$1"
}

restore() {
	need_env
	local file="${1:-}" name
	[ -n "$file" ] || { ls -1t backups/*.dump 2>/dev/null || true; die "Aufruf: ./server.sh zurueckspielen backups/NAME.dump"; }
	name=$(basename "$file")
	[ -s "backups/$name" ] || die "backups/$name gibt es nicht."
	if [ "${2:-}" != "--ja" ]; then
		say "Alles seit dieser Sicherung geht verloren: neue Konten, Spielstände, Käufe, Punkte."
		read -rp "Wirklich zurückspielen? Dann JA eingeben: " answer
		[ "$answer" = "JA" ] || die "Abgebrochen, nichts geändert."
	fi
	say "Heutiger Stand wird gesichert: $(backup vor-zurueckspielen)"
	psql_db -d postgres -c 'DROP DATABASE IF EXISTS destroy_neu' -c 'CREATE DATABASE destroy_neu'
	# First into a second database: a broken file changes nothing.
	dc exec -T backup pg_restore --exit-on-error --no-owner -d destroy_neu "/backups/$name" || { psql_db -d postgres -c 'DROP DATABASE destroy_neu'; die "Die Sicherung ist nicht lesbar. Nichts geändert."; }
	stop_server
	swap destroy_alt destroy_neu
	local url password
	password=$(value DE_DB_PASSWORD)
	url="postgresql://destroy:$password@db:5432/destroy_alt"
	if dc run --rm --no-deps -T server python3 server.py --forget-from "$url" && dc up -d server && healthy 120; then
		psql_db -d postgres -c 'DROP DATABASE destroy_alt'
		say "Zurückgespielt: $name. Seitdem gelöschte Konten sind wieder gelöscht."
	else
		dc stop -t 5 server
		swap destroy_kaputt destroy_alt
		psql_db -d postgres -c 'DROP DATABASE destroy_kaputt'
		dc up -d server
		die "Hat nicht geklappt. Der bisherige Stand läuft weiter."
	fi
}

stop_server() { say "Laufende Kämpfe dürfen zu Ende gehen (höchstens gut vier Minuten)."; dc stop server; dc stop backup; }
# swap OLD NEW: today's database gets the name OLD, NEW becomes today's.
swap() {
	psql_db -d postgres -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname IN ('destroy','$2')" >/dev/null
	psql_db -d postgres -c "ALTER DATABASE destroy RENAME TO $1" -c "ALTER DATABASE $2 RENAME TO destroy"
	dc up -d backup
}

update() {
	need_env
	local before
	say "Sicherung: $(backup vor-update)"
	before=$(git rev-parse HEAD)
	git pull --ff-only -q || die "Die neue Fassung ließ sich nicht holen. Nichts geändert."
	if [ "$(git rev-parse HEAD)" = "$before" ] && [ "${1:-}" != "--trotzdem" ]; then say "Schon auf dem neuesten Stand."; return; fi
	docker tag "$(image):current" "$(image):before"
	if dc build -q server && docker compose --env-file .env -f compose.yml config -q; then
		say "Neue Fassung ist gebaut. Laufende Kämpfe dürfen zu Ende gehen."
		if dc up -d --remove-orphans && healthy 120; then
			say "Aktualisiert auf $(git log -1 --format='%h vom %cd' --date=short)."
			docker image prune -f >/dev/null
			return
		fi
		dc logs --tail 30 server || true
	fi
	say "Die neue Fassung läuft nicht. Zurück zur bisherigen."
	docker tag "$(image):before" "$(image):current"
	git reset -q --keep "$before"
	dc up -d --remove-orphans
	healthy 120 || die "Auch die bisherige Fassung antwortet nicht. Meldungen: ./server.sh protokoll"
	die "Update abgebrochen, die bisherige Fassung läuft wieder."
}

measure() {
	need_env
	say "Wie viele Arenen schafft diese Maschine? 50 ms sind je Schritt erlaubt, unter 35 ms ist gut."
	for n in 8 16 32 64; do dc run --rm --no-deps -T -v "$PWD/../dev:/app/dev:ro" server python3 dev/arena_load.py "$n"; done
}

main() {
case "${1:-}" in
einrichten) setup "${@:2}" ;;
start) start ;;
stop) stop ;;
status) status ;;
protokoll) need_env; dc logs --tail "${2:-100}" ;;
admin) admin "${2:-}" ;;
sichern) backup ;;
zurueckspielen) restore "${@:2}" ;;
update) update "${2:-}" ;;
messen) measure ;;
*) cat <<'HELP'
./server.sh einrichten                Adresse abfragen, Passwort für die Datenbank erzeugen
./server.sh start | stop | status     starten, anhalten, nachsehen
./server.sh admin NAME                Admin-Konto fürs Dashboard anlegen
./server.sh sichern                   jetzt sichern (läuft sonst täglich von selbst)
./server.sh zurueckspielen DATEI      eine Sicherung zurückholen
./server.sh update                    neue Fassung holen; läuft sie nicht, kommt die alte zurück
./server.sh messen                    wie viele Live-Arenen schafft diese Maschine?
./server.sh protokoll                 letzte Meldungen
HELP
esac
}
# One line: an update replaces this file while it runs.
main "$@"; exit $?
