#!/bin/bash
# Records the scenes for the videos of Block City. Needs godot (GODOT=path), xvfb-run and ffmpeg.
#   film.sh setup            copies of the project; the pictures of tools/brand belong into $FILM_WORK/brand
#   film.sh record [NAME…]   recordings of jobs.txt in $FILM_WORK/raw, never into the repository
#   film.sh render EDIT…     house duel trailer match looks wide -> $FILM_WORK/out/$FILM_LANG (de or en)
#   film.sh covers           cover pictures for the five tall videos
# jobs.txt: name, shape (tall 1080x1920 or wide 1920x1080), then the scene.
set -e
export FILM_WORK="${FILM_WORK:-/tmp/block-film}"; export GODOT="${GODOT:-godot}"
HERE="$(cd "$(dirname "$0")" && pwd)"; R="$FILM_WORK"; mkdir -p "$R/raw" "$R/out" "$R/brand"
cmd="$1"; shift || true
scene() { # NAME SHAPE key=value…
	local name="$1" shape="$2" R="$FILM_WORK" home first; shift 2; home="$(mktemp -d)"
	(cd "$R/$shape" && XDG_DATA_HOME="$home" LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a -s "-screen 0 2000x2000x24" "$GODOT" --path . --rendering-driver opengl3 --fixed-fps 30 \
		--write-movie "$R/raw/$name.avi" --script "$R/$shape/film_record.gd" -- "$@") > "$R/raw/$name.log" 2>&1 || true
	grep -E "SCRIPT ERROR|Parse Error" -A2 "$R/raw/$name.log" | head -4
	first="$(grep -oP 'FILM first picture \K\d+' "$R/raw/$name.log")"
	ffmpeg -y -loglevel error -i "$R/raw/$name.avi" -vf "trim=start_frame=$first,setpts=PTS-STARTPTS" -an -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p "$R/raw/$name.mp4"
	ffmpeg -y -loglevel error -ss "$(python3 -c "print($first/30)")" -i "$R/raw/$name.avi" -vn -ar 48000 -ac 2 "$R/raw/$name.wav"
	rm -f "$R/raw/$name.avi"; echo "$name $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$R/raw/$name.mp4") s, $(grep 'FILM done' "$R/raw/$name.log")"
}
export -f scene
case "$cmd" in
setup)
	for shape in tall wide; do
		mkdir -p "$R/$shape"; cp -r "$HERE/../../." "$R/$shape/"; cp "$HERE/record.gd" "$R/$shape/film_record.gd"
		size="1080 1920"; [ $shape = wide ] && size="1920 1080"; set -- $size
		printf '[display]\nwindow/size/window_width_override=%s\nwindow/size/window_height_override=%s\nwindow/size/viewport_width=%s\nwindow/size/viewport_height=%s\n[editor]\nmovie_writer/mjpeg_quality=0.95\nmovie_writer/mix_rate=48000\n' $1 $2 $1 $2 > "$R/$shape/override.cfg"
	done;;
record) { if [ $# -gt 0 ]; then for n in "$@"; do grep "^$n " "$HERE/jobs.txt"; done; else grep -v "^#" "$HERE/jobs.txt"; fi; } | nice xargs -P3 -L1 bash -c 'scene "$@"' _;;
render) # EDIT… in $FILM_LANG (de or en); "wide" is the trailer in 1920x1080
	cd "$HERE" && printf '%s\n' "$@" | nice xargs -P2 -I{} bash -c 'if [ {} = wide ]; then export FILM_SHAPE=wide; fi; python3 -c "import edits; edits.{}().render()"';;
covers) cd "$HERE" && python3 covers.py;;
*) sed -n 2,8p "$0";;
esac
