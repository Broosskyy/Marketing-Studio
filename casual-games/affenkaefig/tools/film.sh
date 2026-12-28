#!/bin/bash
# Dreht, vertont und schneidet: tools/film.sh trailer|teaser. Schon gedrehte Einstellungen bleiben liegen.
cd "$(dirname "$0")/.." || exit 1; G=${GODOT:-godot}; A=$1; Z=$PWD/dist-film; mkdir -p "$Z/$A"
case "$A" in
  trailer) GR=2240x1260; L="stadt see gasse affe platz buehne jubel tor hangar:3-7 strasse monster bike kart jet tanz royale feuer kampf gold strahl koloss keller vulkan magmor mech finale:0-12";;
  teaser) GR=1260x2240; L="affe:1-5 vulkan:1-5 magmor:2-8 buehne:2-4 hangar:5-7 strasse:0-2 monster:2-4 kampf:3-6 gold:2-5 jet:1-3 koloss:1-3 mech:3-7 augen:0-4";;
  *) echo "trailer oder teaser?"; exit 1;;
esac
X=; [ -n "$DISPLAY" ] || X='xvfb-run -a -s "-screen 0 2300x2300x24"'
for q in $L; do n=${q%:*}; v=0-99; [ "$q" = "$n" ] || v=${q#*:}; echo "$n $v"; done | xargs -P2 -L1 sh -c '[ -f "'"$Z/$A"'/$0.ok" ] || { '"$X \"$G\""' --path godot --rendering-method gl_compatibility --fixed-fps 30 --audio-driver Dummy --resolution '$GR' -- probe=film shot=$0 vb=$1 msaa=0 q=2 "aus='"$Z/$A"'" >/dev/null 2>&1; [ -n "$(ls "'"$Z/$A"'" | grep "^$0_")" ] && touch "'"$Z/$A"'/$0.ok" && echo "$0 fertig"; }'
python3 tools/film_musik.py "$A" "$Z/$A.wav" || exit 1
for i in 0 1 2; do python3 tools/film_schnitt.py "$A" "$Z/$A" "$Z/$A.wav" "$Z/$A.$i.mp4" teil=$i/3 & done; wait
for i in 0 1 2; do echo "file '$Z/$A.$i.mp4'"; done > "$Z/$A.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$Z/$A.txt" -i "$Z/$A.wav" -c:v copy -af alimiter=limit=.79:level=0 -c:a aac -b:a 256k -shortest -movflags +faststart "$Z/$A.mp4" && rm "$Z/$A".[012].mp4 "$Z/$A.txt" && ls -la "$Z/$A.mp4"
