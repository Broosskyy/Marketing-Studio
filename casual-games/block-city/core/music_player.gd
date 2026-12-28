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
const DIP_DB := -7.0

var enabled := true
var current := ""
var players: Array[AudioStreamPlayer] = []
var active := 0
var levels: Array[float] = [-80.0,-80.0]
var dip_db := 0.0
var dip_tween: Tween
var fade_tween: Tween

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
	_level(-40.0,active)
	fresh.play()
	# Two changes in a row: the first fade must not go on, it would stop the new track at its end.
	if fade_tween!=null and fade_tween.is_valid():
		fade_tween.kill()
	fade_tween = create_tween().set_parallel(true)
	fade_tween.tween_method(_level.bind(active),-40.0,VOLUME_DB,FADE)
	fade_tween.tween_method(_level.bind(1-active),levels[1-active],-80.0,FADE)
	fade_tween.chain().tween_callback(old.stop)

func _level(value: float, index: int) -> void:
	levels[index] = value
	players[index].volume_db = value+dip_db

# Steps back for a big moment and returns slowly.
func dip(seconds: float) -> void:
	if not enabled or players.is_empty():
		return
	if dip_tween!=null and dip_tween.is_valid():
		dip_tween.kill()
	dip_tween = create_tween()
	dip_tween.tween_method(_set_dip,dip_db,DIP_DB,0.08)
	dip_tween.tween_interval(seconds)
	dip_tween.tween_method(_set_dip,DIP_DB,0.0,0.7)

func _set_dip(value: float) -> void:
	dip_db = value
	for index in range(players.size()):
		players[index].volume_db = levels[index]+dip_db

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
