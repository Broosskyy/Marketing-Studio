#!/bin/bash
# Spieltests ohne Bildschirm, hoechstens 4 zugleich: tools/spieltests.sh ["teile"]; ein Teil mit Zusatz (4halle) prueft nur diesen Abschnitt
# Alle: "1 2 3 5" "4halle 4platz 4drift 13" "6 6hoch 7 12" "10beute_schrein 10gold_boss 10cyber_job 10heli_duell" "11mech_rad 11rucksack 11ausbruch 11magmor"
# 8 und 9 brauchen einen Server und Echtzeit (ohne --fixed-fps), siehe README, Abschnitt Online
cd "$(dirname "$0")/../godot" || exit 1; export G=${GODOT:-godot} L=${OUT:-/tmp/spieltests}; mkdir -p "$L"; T=${1:-1 2 3 5}
echo $T | tr ' ' '\n' | xargs -P4 -I{} sh -c 'n=$(echo {} | tr -d a-z_); u=$(echo {} | tr -d 0-9); [ $n = 1 ] && n=; mkdir -p $L/h{}; HOME=$L/h{} timeout 110 $G --headless --path . --fixed-fps 60 -- probe=test$n q=1 ${u:+nur=$u} > $L/{}.log 2>&1'
for i in $T; do echo "Teil $i: $(grep -c '^ok' "$L/$i.log") ok, $(grep -c '^FEHL\|SCRIPT ERROR' "$L/$i.log") Fehler"; grep '^FEHL\|SCRIPT ERROR' "$L/$i.log" | head -5; done
