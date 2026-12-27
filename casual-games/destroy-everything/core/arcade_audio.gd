extends RefCounted
# Sound bank: every effect of the game, made by tools/sfx_gen.py (original, no samples, no licences).
# The files already have their final loudness, measured the way a phone speaker plays them; do not
# correct single sounds in the scenes, change their level in the generator. core/sfx_player.gd plays them.
const FOLDER := "res://audio/sfx/"
# kind -> number of takes (frequent sounds have several, so nothing ticks like a machine)
const TAKES := {
	"laser":4,"zap":3,"hit":4,"crit":2,"kill":4,"turret":3,"metal":3,"wood":3,"crystal":3,"explosive":3,"impact_big":2,
	"thunder":2,"blade":3,"pulse":1,"dash":2,"frost":2,"repair":1,"shield":1,"hurt":3,"heartbeat":1,"grid":1,"steam":1,"whistle":1,"eruption":1,"signal":1,
	"combo":4,"evolve":1,"wave":1,"wave_clear":1,"boss_alarm":1,"elite_alarm":1,"elite_down":1,"boss_down":1,"victory":1,"defeat":1,"fight":1,
	"build":1,"sell":1,"upgrade":1,"levelup":1,
	"pistol":2,"rifle":3,"shotgun":2,"launcher":1,"step":4,"magazine":1,"motor":1,"horn":1,
	"click":1,"tab":1,"open":1,"close":1,"denied":1,"pickup":3,"reward":1,"claim":1,"chest":1,"unlock":1,
	"purchase":1,"gift":1,"voucher":1,"tier":1,"equip":1,"stage_clear":1}

static var bank: Dictionary = {}

static func path(kind: String, take: int = 0) -> String:
	return FOLDER+(kind if int(TAKES[kind])==1 else "%s_%d" % [kind,take+1])+".wav"

static func stream(kind: String, take: int = 0) -> AudioStreamWAV:
	if not TAKES.has(kind):
		push_warning("Unknown sound: "+kind)
		return null
	var file := path(kind,posmod(take,int(TAKES[kind])))
	if not bank.has(file):
		bank[file] = load(file)
	return bank[file]

# Loads the next file that is not in memory yet; false when everything is there.
static func warm() -> bool:
	for kind in TAKES:
		for take in range(int(TAKES[kind])):
			if not bank.has(path(kind,take)):
				stream(kind,take)
				return true
	return false
