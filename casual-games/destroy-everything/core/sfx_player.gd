extends Node
# Plays the effects of one screen: takes in turn, short pauses between equal sounds, overlapping sounds
# instead of cut ones, and the music steps back for the big moments.
const Bank = preload("res://core/arcade_audio.gd")
const Music = preload("res://core/music_player.gd")
const LEVEL_DB := -10.0
const PER_FRAME := 3
# Shortest time between two of the same kind in seconds (everything else: 0.05).
const GAPS := {
	"laser":0.09,"hit":0.10,"crit":0.16,"kill":0.06,"zap":0.10,"turret":0.10,"metal":0.12,"explosive":0.10,"impact_big":0.50,
	"thunder":0.22,"blade":0.18,"frost":0.25,"hurt":0.22,"pistol":0.07,"rifle":0.06,"shotgun":0.10,"horn":1.20,"step":0.18,"pickup":0.10,"repair":0.40,"shield":0.30,"heartbeat":0.40,
	"wave":0.60,"boss_alarm":1.50,"elite_alarm":0.80,"evolve":0.80,"eruption":0.35,"signal":0.12,"open":0.12,"close":0.12,"claim":0.10}
# The music is quieter for so many seconds.
const MUSIC_DIP := {"boss_alarm":1.4,"boss_down":2.2,"victory":2.6,"defeat":1.8,"evolve":1.1,"wave":0.9,"unlock":1.0,"chest":1.2,"levelup":0.8}
# Loudest events first when many happen in the same frame.
const IMPORTANT := ["boss_down","hurt","elite_down","impact_big","thunder","wave","elite_alarm","levelup","upgrade","shield","signal","claim","reward","pickup","denied","explosive","crit","pulse","frost","dash","kill","build","metal","repair","turret","blade","zap","hit","laser"]

var enabled := true
var clock := 0.0
var last_played := ""
var voices: Dictionary = {}
var last_time: Dictionary = {}
var turn: Dictionary = {}

func _process(delta: float) -> void:
	clock += delta

# Returns true when the sound really started. take -1 = the next one.
func play(kind: String, take: int = -1) -> bool:
	if not enabled or not is_inside_tree() or not Bank.TAKES.has(kind):
		return false
	if clock-float(last_time.get(kind,-100.0))<float(GAPS.get(kind,0.05)):
		return false
	last_time[kind] = clock
	last_played = kind
	var takes := int(Bank.TAKES[kind])
	if take<0:
		turn[kind] = (int(turn.get(kind,randi()%takes))+1)%takes
		take = int(turn[kind])
	take = posmod(take,takes)
	var key := "%s:%d" % [kind,take]
	if not voices.has(key):
		var fresh := AudioStreamPlayer.new()
		fresh.stream = Bank.stream(kind,take)
		fresh.volume_db = LEVEL_DB
		fresh.bus = "SFX"
		fresh.max_polyphony = 3
		add_child(fresh)
		voices[key] = fresh
	var voice: AudioStreamPlayer = voices[key]
	# Only noisy sounds change their pitch a little; anything with notes stays in tune with the music.
	voice.pitch_scale = randf_range(0.95,1.06) if takes>1 and not kind in ["combo","pickup"] else 1.0
	voice.play()
	if MUSIC_DIP.has(kind):
		var music := Music.find(get_tree())
		if music!=null:
			music.dip(float(MUSIC_DIP[kind]))
	return true

# Several events of one frame: every kind once, the most important first.
func play_all(kinds: Array) -> void:
	var left := PER_FRAME
	for kind in IMPORTANT:
		if left>0 and kind in kinds and play(kind):
			left -= 1

func stop() -> void:
	for voice in voices.values():
		voice.stop()
