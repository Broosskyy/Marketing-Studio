extends Node
# Background music with crossfades. Tracks are original loops from tools/music_gen.py.
# Found by other scenes through the "music" group, so the World Eater view can switch tracks.

const TRACKS := {
	"menu": preload("res://audio/music/menu.ogg"),
	"battle": preload("res://audio/music/battle.ogg"),
	"boss": preload("res://audio/music/boss.ogg"),
}
const FADE := 0.8
const VOLUME_DB := -9.0

var enabled := true
var current := ""
var players: Array[AudioStreamPlayer] = []
var active := 0

func _ready() -> void:
	add_to_group("music")
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in range(2):
		var p := AudioStreamPlayer.new()
		p.volume_db = -80.0
		p.bus = "Music"
		add_child(p)
		players.append(p)

func play(track: String) -> void:
	if not TRACKS.has(track) or track==current:
		return
	current = track
	if not enabled or players.is_empty():
		return
	var old := players[active]
	active = 1-active
	var fresh := players[active]
	var stream: AudioStreamOggVorbis = TRACKS[track]
	stream.loop = true
	fresh.stream = stream
	fresh.volume_db = -40.0
	fresh.play()
	var tween := create_tween().set_parallel(true)
	tween.tween_property(fresh,"volume_db",VOLUME_DB,FADE)
	tween.tween_property(old,"volume_db",-80.0,FADE)
	tween.chain().tween_callback(old.stop)

func set_enabled(on: bool) -> void:
	enabled = on
	if not on:
		for p in players:
			p.stop()
		return
	var wanted := current
	current = ""
	if wanted!="":
		play(wanted)

static func find(tree: SceneTree) -> Node:
	return tree.get_first_node_in_group("music") if tree!=null else null
