#!/bin/bash
# Makes the Instagram reels from real gameplay. Needs: godot (GODOT=path), xvfb-run, ffmpeg, node with playwright,
# python3 with numpy, opencv and pillow. All pictures and videos go to $REEL_WORK (never into the repository).
#   reels.sh setup                       copy of the project for recording, art layers for the end card
#   reels.sh record [NAME...]            record all scenes of jobs.txt, or only the named ones
#   reels.sh film tall|wide [NAME...]    record the scenes of film_jobs.txt: 3D arena, film camera (film.gd), no words, for all languages
#   reels.sh flat tall|wide [NAME...]    record the scenes of flat_jobs.txt: 2D arena, close, with REEL_LANG
#   reels.sh flat_cut tall|wide EDIT...  trailer|giant|duels|shot_of_you|boom|towers (flat.py), covers: flat_covers
#   reels.sh try key=value ...           play a scene without pictures and print how the boss fight goes
#   reels.sh still EDIT 10,200 OUT.png   single pictures of an edit
#   reels.sh render EDIT ...             finished reels in $REEL_WORK/out (grow boss trailer run skins bosses defense arena; wide = trailer in 1920x1080)
#   reels.sh covers                      cover pictures (the profile picture comes with setup)
#   reels.sh cinema tall|wide EDIT ...   trailer and teasers from the film scenes (cinema.py); cinema_covers for their covers
#   REEL_LANG=en reels.sh ...            the same in English (recordings NAME_en, reels and covers in $REEL_WORK/out/en)
#   reels.sh check FILE...               format, loudness, black or frozen pictures, contact sheets
set -e
export REEL_WORK="${REEL_WORK:-/tmp/destroy-reels}"; export GODOT="${GODOT:-godot}"
HERE="$(cd "$(dirname "$0")" && pwd)"; PROJECT="$(cd "$HERE/../.." && pwd)"; export HERE; R="$REEL_WORK"
export REEL_LANG="${REEL_LANG:-de}"
mkdir -p "$R/raw" "$R/out/check" "$R/out/en" "$R/art"; cmd="$1"; shift || true

scene() { # NAME key=value... -> raw/NAME.mp4 and raw/NAME.wav, cut to the first real picture
	local name="$1"; shift; [ "$REEL_LANG" = de ] || { name="${name}_$REEL_LANG"; set -- "$@" "lang=$REEL_LANG"; }; local home; home="$(mktemp -d)"; local R="$REEL_WORK"
	local src="$R/src"; [ "${REEL_SHAPE:-tall}" = tall ] || { src="$R/src_wide"; name="w_$name"; set -- "$@" shape=wide; }
	(cd "$src" && XDG_DATA_HOME="$home" XDG_CONFIG_HOME="$home" xvfb-run -a -s "-screen 0 2000x2000x24" "$GODOT" --path . --rendering-driver opengl3 --fixed-fps 30 \
		--write-movie "$R/raw/$name.avi" --script res://tools/reels/record.gd -- "$@") > "$R/raw/$name.log" 2>&1
	local first; first="$(grep -oP 'REEL first picture \K\d+' "$R/raw/$name.log")"; rm -rf "$home"
	grep -E "SCRIPT ERROR|Parse Error" "$R/raw/$name.log" | head -3
	ffmpeg -y -loglevel error -i "$R/raw/$name.avi" -vf "trim=start_frame=$first,setpts=PTS-STARTPTS" -an -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p "$R/raw/$name.mp4"
	ffmpeg -y -loglevel error -ss "$(python3 -c "print($first/30)")" -i "$R/raw/$name.avi" -vn -ar 48000 -ac 2 "$R/raw/$name.wav"
	rm -f "$R/raw/$name.avi"; echo "$name $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$R/raw/$name.mp4") s"
}
check() {
	local n p a l; n="$(basename "$1" .mp4)"
	p="$(ffprobe -v error -select_streams v -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of csv=p=0 "$1")"; a="$(ffprobe -v error -select_streams a -show_entries stream=codec_name,sample_rate,duration -of csv=p=0 "$1")"
	l="$(ffmpeg -hide_banner -i "$1" -af ebur128=peak=true -vf "blackdetect=d=0.03:pic_th=0.985:pix_th=0.06,freezedetect=n=0.0005:d=0.7" -f null - 2>&1)"
	echo "$n | $p | $a | $(grep -oP '^\s+I:\s+\K\S+' <<<"$l" | tail -1) LUFS, peak $(grep -oP 'Peak:\s+\K\S+' <<<"$l" | tail -1) dB | black: $(grep -c black_start <<<"$l") frozen: $(grep -c freeze_start <<<"$l") | $(du -m "$1" | cut -f1) MB"
	ffmpeg -y -loglevel error -i "$1" -vf "fps=2,scale=132:-1,tile=14x7" -frames:v 1 "$REEL_WORK/out/check/$n.png"
}
film() { # tall|wide NAME key=value... -> raw/NAME (tall) or raw/w_NAME (wide): the 3D arena with a film camera, no words in it
	local shape="$1" name="$2" size=1080:1920; shift 2; local R="$REEL_WORK" home first; home="$(mktemp -d)"; mkdir "$home/pictures"
	[ "$shape" = tall ] || { name="w_$name"; size=1920:1080; }
	(cd "$R/src_film" && XDG_DATA_HOME="$home" XDG_CONFIG_HOME="$home" xvfb-run -a -s "-screen 0 800x800x24" "$GODOT" --path . --rendering-driver opengl3 --fixed-fps 30 \
		--write-movie "$home/sound.avi" --script res://tools/reels/film.gd -- "shape=$shape" "pictures=$home/pictures" "$@") > "$R/raw/$name.log" 2>&1
	first="$(grep -oP 'REEL first picture \K\d+' "$R/raw/$name.log")"
	grep -E "SCRIPT ERROR|Parse Error" "$R/raw/$name.log" | head -3
	ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i "$home/pictures/%05d.jpg" -vf "scale=$size:flags=lanczos,unsharp=5:5:0.5" -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p "$R/raw/$name.mp4"
	ffmpeg -y -loglevel error -ss "$(python3 -c "print($first/30)")" -i "$home/sound.avi" -vn -ar 48000 -ac 2 "$R/raw/$name.wav"
	rm -rf "$home"; echo "$name $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$R/raw/$name.mp4") s"
}
export -f scene check film

case "$cmd" in
setup)
	rm -rf "$R/src"; cp -r "$PROJECT" "$R/src"
	printf '[display]\nwindow/size/viewport_width=1080\nwindow/size/viewport_height=1920\n[editor]\nmovie_writer/mjpeg_quality=0.95\nmovie_writer/mix_rate=48000\n' > "$R/src/override.cfg"
	(cd "$R/src" && "$GODOT" --headless --path . --import > "$R/import.log" 2>&1) || true
	node "$HERE/layers.js";;
record) { if [ $# -gt 0 ]; then for n in "$@"; do grep "^$n " "$HERE/jobs.txt"; done; else cat "$HERE/jobs.txt"; fi; } | nice xargs -P3 -L1 bash -c 'scene "$@"' _;;
flat) shape="$1"; shift # flat tall|wide [NAME...]
	if [ "$shape" = wide ] && [ ! -d "$R/src_wide" ]; then cp -r "$R/src" "$R/src_wide"; sed -i 's/viewport_width=1080/viewport_width=1920/; s/viewport_height=1920/viewport_height=1080/' "$R/src_wide/override.cfg"; fi
	{ if [ $# -gt 0 ]; then for n in "$@"; do grep "^$n " "$HERE/flat_jobs.txt"; done; else cat "$HERE/flat_jobs.txt"; fi; } | REEL_SHAPE="$shape" nice xargs -P3 -L1 bash -c 'scene "$@" clean=1 pick=0' _;;
film) shape="$1"; shift # film tall|wide [NAME...]
	if [ ! -d "$R/src_film" ]; then cp -r "$R/src" "$R/src_film"; sed -i 's/viewport_width=1080/viewport_width=270/; s/viewport_height=1920/viewport_height=480/' "$R/src_film/override.cfg"; fi
	{ if [ $# -gt 0 ]; then for n in "$@"; do grep "^$n " "$HERE/film_jobs.txt"; done; else cat "$HERE/film_jobs.txt"; fi; } | nice xargs -P3 -L1 bash -c 'film "$@"' _ "$shape";;
try) h="$(mktemp -d)"; (cd "$R/src" && XDG_DATA_HOME="$h" XDG_CONFIG_HOME="$h" timeout 100 "$GODOT" --headless --path . --fixed-fps 30 --script res://tools/reels/record.gd -- scout=2 secs=90 after=0.5 "$@" 2>&1 | grep -E "SCORE|SCRIPT|played" | head -5); rm -rf "$h";;
still) cd "$HERE" && python3 still.py "$@";;
render) cd "$HERE" && printf '%s\n' "$@" | nice xargs -P2 -I{} bash -c 'if [ {} = wide ]; then export REEL_SHAPE=wide; fi; python3 -c "import edits; edits.{}().render()"';;
cinema) shape="$1"; shift; cd "$HERE" && printf '%s\n' "$@" | REEL_SHAPE="$shape" nice xargs -P2 -I{} bash -c 'python3 -c "import cinema; cinema.{}().render()"';;
flat_cut) shape="$1"; shift; cd "$HERE" && printf '%s\n' "$@" | REEL_SHAPE="$shape" nice xargs -P2 -I{} bash -c 'python3 -c "import flat; flat.{}().render()"';;
flat_covers) cd "$HERE" && python3 -c "import flat; flat.covers()";;
cinema_covers) cd "$HERE" && python3 -c "import cinema; cinema.covers()";;
covers) cd "$HERE" && python3 covers.py;;
check) printf '%s\0' "$@" | xargs -0 -P2 -I{} bash -c 'check "$1"' _ {};;
*) sed -n 2,16p "$0";;
esac
