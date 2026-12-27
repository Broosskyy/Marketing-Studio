extends RefCounted
# All models of the 3D arena. Size 1 is the radius of the thing in the rules, the front looks towards +Z.
# A model is a list of parts: [name, mesh, pivot]. The first letters of the name say how it moves:
# leg, arm, spin (turns around its height), wheel, gun (recoil), float (hovers), body.
const Kit := preload("res://ui/mesh_kit.gd")
const STEEL := Color("#8f98a6")
const DARK := Color("#3a404c")
const COAL := Color("#23272f")
const HAZARD := Color("#f2b01e")
const CYAN := Color(0.3,0.92,1.0,0.0)
const AMBER := Color(1.0,0.6,0.12,0.0)
const HOT := Color(1.0,0.32,0.08,0.0)

# main, second, steel, dark, eye, glow
const SKINS := {
	"original":["#f2ae22","#8d97a5","#59616e","#2e333d","#4fe6ff","#ff9a22"],
	"rust":["#a85a32","#7d5a48","#5a4a44","#2f2826","#ffb04a","#ff7a2a"],
	"jungle":["#5f8a3a","#a39a62","#56603f","#2c3323","#d8ff5a","#ffb83a"],
	"toxic":["#7fd62a","#54475e","#4a4458","#26222e","#e6ff3c","#a8ff2a"],
	"shadow":["#3b3650","#5a4f78","#34303f","#1a1822","#ff4fb0","#c04aff"],
	"frost":["#bfe6ff","#6fa4cf","#6d8298","#33424f","#4fd8ff","#7fe9ff"],
	"nova":["#6a5cff","#e9ecff","#5b5f86","#2a2c4a","#ffd84f","#ff7ae0"],
	"gold":["#ffd23c","#fff0b0","#b98a2a","#5a3f16","#ffffff","#ffef8a"],
	"master":["#1fb98a","#ffd86a","#3f6a62","#1c2f2d","#ffffff","#3dffb4"],
	"crystal":["#a99bff","#dff0ff","#7a86b8","#3a3f66","#8ffaff","#d9a8ff"],
	"emerald":["#17a866","#d9c25a","#2f5f4a","#152a22","#c8ffd8","#4dffa4"],
	"neon":["#2a2440","#ff2bd6","#3a3560","#171327","#2bf5ff","#ff2bd6"],
	"magma":["#4a2a24","#7a3a28","#3a2622","#1c1312","#ffd05a","#ff5a14"],
	"chrome":["#dfe9f5","#a8b8cc","#8696aa","#454f5e","#5ad0ff","#e8f6ff"],
	"founder":["#26356a","#ffc83c","#4a5478","#1c2238","#ffffff","#ffd76a"],
	"solar":["#ffb52e","#fff2c8","#c0702a","#4a2a18","#ffffff","#ffd84a"],
	"winter":["#d8362f","#f7f7f7","#5f7a6a","#274034","#ffffff","#7fffa8"],
	"blossom":["#ff9cc8","#fff0f6","#a86f8c","#4a3140","#ffffff","#ff7ab8"],
	"summer":["#22c0c8","#ffe28a","#e8855a","#2c4a55","#ffffff","#ffd24a"],
	"halloween":["#ff7a1e","#4a3563","#4b4058","#221b2c","#b6ff3c","#a65cff"],
	"void":["#2b1f4a","#6a48c8","#3a3160","#140f26","#c79cff","#9a5cff"],
	"royal":["#2f55d8","#ffd76a","#4a5a92","#1c2448","#ffffff","#8fb4ff"]}
static var _made := {}

static func glow(tone: Color) -> Color:
	return Color(tone,0.0)

static func get_model(id: String) -> Array:
	if not _made.has(id):
		var name := id.get_slice(":",0)
		var arg := id.get_slice(":",1) if id.contains(":") else ""
		_made[id] = _mech(arg,int(id.get_slice(":",2))) if name=="mech" else _build(name)
	return _made[id]

static func names() -> Array[String]:
	return ["scout","shooter","heavy","repair","guard","mortar","bomber","swarm","carrier","runner",
		"colossus","sentinel","leviathan","warden","titan","tyrant","overlord",
		"crate","tire","soda","explosive","toolbox","engine","barrel","dumpster","battery","gears","scrap","console","coolant","plasma","hazard","reactor","cables","emitter","containment","wall","pillar","cargo","bollard","tank","buoy","ice",
		"shack","crusher","workshop","container_blue","container_red","warehouse","frost_tower","frost_relay","magma_tower","neon_tower",
		"vault","core","truck","vent","pad","drone","turret","tesla","grid","td_gate","td_core"]

static func _part(list: Array, name: String, pivot: Vector3, draw: Callable) -> void:
	var kit := Kit.new()
	draw.call(kit)
	list.append([name,kit.mesh(),pivot])

# ---------------------------------------------------------------- the player
static func _mech(skin: String, form: int) -> Array:
	var tones: Array = SKINS.get(skin,SKINS.original)
	var a := Color(tones[0])
	var b := Color(tones[1])
	var steel := Color(tones[2])
	var dark := Color(tones[3])
	var eye := glow(Color(tones[4]))
	var hot := glow(Color(tones[5]))
	var list: Array = []
	var bulk: float = [0.92,1.0,1.08,1.16][form]
	for side in [-1.0,1.0]:
		_part(list,"leg_l" if side<0.0 else "leg_r",Vector3(side*0.36*bulk,1.02,0.0),func(k):
			k.ball(Vector3(0,0,0),Vector3.ONE*0.36,dark)
			k.box(Vector3(0,-0.2,0.05),Vector3(0.34*bulk,0.44,0.38),steel,Vector3(-0.18,0,0))
			k.box(Vector3(0,-0.17,0.24),Vector3(0.30*bulk,0.32,0.14),a,Vector3(-0.18,0,0))
			k.box(Vector3(0,-0.44,0.12),Vector3(0.26,0.18,0.26),dark)
			k.box(Vector3(0,-0.66,0.02),Vector3(0.38*bulk,0.46,0.42),b,Vector3(0.12,0,0),-1.0,0.8)
			k.box(Vector3(0,-0.63,0.22),Vector3(0.26*bulk,0.30,0.12),a,Vector3(0.12,0,0))
			if form>=2: k.box(Vector3(0,-0.62,0.30),Vector3(0.12,0.16,0.04),hot)
			k.box(Vector3(0,-0.92,0.14),Vector3(0.46*bulk,0.20,0.74),steel,Vector3.ZERO,-1.0,0.82)
			k.box(Vector3(0,-0.90,0.44),Vector3(0.38*bulk,0.15,0.18),a,Vector3(0.2,0,0)))
	_part(list,"body",Vector3(0,1.12,0),func(k):
		k.box(Vector3(0,-0.04,0),Vector3(0.62*bulk,0.26,0.44),dark)
		k.box(Vector3(0,-0.10,0.22),Vector3(0.24,0.26,0.14),a)
		k.box(Vector3(0,0.22,0),Vector3(0.46,0.28,0.40),steel)
		# Chest: broad, tilted forward, with a glowing core.
		k.box(Vector3(0,0.62,0.02),Vector3(1.02*bulk,0.62,0.72),a,Vector3(0.08,0,0),0.15,0.86)
		k.both(func(_s): k.box(Vector3(0.30*bulk,0.60,0.40),Vector3(0.36*bulk,0.38,0.14),a.lightened(0.12),Vector3(0.08,0.22,0)))
		k.box(Vector3(0,0.44,0.40),Vector3(0.26,0.22,0.12),dark)
		k.box(Vector3(0,0.44,0.46),Vector3(0.16,0.12,0.06),hot)
		k.box(Vector3(0,0.60,-0.42),Vector3(0.62*bulk,0.52,0.24),steel)
		k.both(func(_s): k.tube(Vector3(0.18,0.42,-0.52),Vector3(0.20,0.30,-0.70),0.11,0.14,dark))
		k.both(func(_s): k.tube(Vector3(0.20,0.31,-0.69),Vector3(0.20,0.28,-0.73),0.10,0.08,hot))
		# Head with a visor.
		k.box(Vector3(0,1.04,0.10),Vector3(0.40,0.32,0.42),b)
		k.box(Vector3(0,1.16,0.10),Vector3(0.30,0.14,0.44),a)
		k.box(Vector3(0,1.03,0.31),Vector3(0.32,0.10,0.06),eye)
		k.both(func(_s): k.box(Vector3(0.22,1.04,0.06),Vector3(0.08,0.20,0.20),dark))
		if form>=3:
			k.both(func(_s): k.tube(Vector3(0.17,1.18,0.0),Vector3(0.34,1.52,-0.16),0.045,0.0,a))
		# Shoulders.
		k.both(func(_s):
			k.box(Vector3(0.70*bulk,0.80,0.0),Vector3(0.48,0.44,0.62),a,Vector3(0,0,-0.22),0.13)
			k.box(Vector3(0.72*bulk,0.62,0.0),Vector3(0.40,0.12,0.54),b,Vector3(0,0,-0.22)))
		if form>=1:
			# Rocket boxes, larger with every step.
			var size := 0.34+0.07*form
			k.both(func(_s):
				k.box(Vector3(0.56*bulk,1.22,-0.10),Vector3(size,size*0.8,size*1.15),steel,Vector3(-0.12,0,0))
				for x in range(2):
					for y in range(2): k.box(Vector3(0.56*bulk+(x-0.5)*size*0.42,1.22+(y-0.5)*size*0.36,-0.10+size*0.60),Vector3(size*0.26,size*0.24,0.06),hot,Vector3(-0.12,0,0)))
		if form>=2:
			k.both(func(_s): k.box(Vector3(0.74*bulk,0.84,0.34),Vector3(0.26,0.10,0.06),hot,Vector3(0,0,-0.22))))
	_part(list,"arm_l",Vector3(-0.82*bulk,1.72,0.0),func(k):
		k.ball(Vector3.ZERO,Vector3.ONE*0.30,dark)
		k.box(Vector3(-0.02,-0.26,0.02),Vector3(0.26,0.36,0.28),steel)
		k.box(Vector3(-0.03,-0.58,0.16),Vector3(0.36,0.40,0.42),a,Vector3(-0.5,0,0))
		k.box(Vector3(-0.03,-0.78,0.34),Vector3(0.32,0.28,0.32),dark,Vector3(-0.5,0,0))
		k.box(Vector3(-0.03,-0.74,0.50),Vector3(0.30,0.12,0.12),b,Vector3(-0.5,0,0)))
	_part(list,"gun",Vector3(0.82*bulk,1.66,0.0),func(k):
		k.ball(Vector3.ZERO,Vector3.ONE*0.30,dark)
		k.box(Vector3(0.02,-0.24,0.04),Vector3(0.26,0.34,0.28),steel)
		var long: float = [0.62,0.74,0.86,0.96][form]
		k.box(Vector3(0.02,-0.46,0.28),Vector3(0.34,0.34,0.60),a)
		k.box(Vector3(0.02,-0.36,0.30),Vector3(0.20,0.12,0.42),b)
		if form<3:
			k.tube(Vector3(0.02,-0.46,0.55),Vector3(0.02,-0.46,0.55+long*0.6),0.13,0.11,steel)
			k.tube(Vector3(0.02,-0.46,0.55+long*0.6),Vector3(0.02,-0.46,0.66+long*0.6),0.15,0.15,dark)
			k.tube(Vector3(0.02,-0.46,0.66+long*0.6),Vector3(0.02,-0.46,0.68+long*0.6),0.09,0.09,hot)
		else:
			k.tube(Vector3(0.02,-0.46,0.52),Vector3(0.02,-0.46,0.66),0.24,0.24,dark,10)
			for i in range(6):
				var w := Vector3(cos(TAU*i/6.0),sin(TAU*i/6.0),0)*0.14
				k.tube(Vector3(0.02,-0.46,0.64)+w,Vector3(0.02,-0.46,1.28)+w,0.055,0.055,steel,6)
				k.tube(Vector3(0.02,-0.46,1.28)+w,Vector3(0.02,-0.46,1.30)+w,0.04,0.04,hot,6)
			k.tube(Vector3(0.02,-0.46,1.00),Vector3(0.02,-0.46,1.08),0.21,0.21,dark,10)
		if form>=2: k.box(Vector3(0.21,-0.46,0.30),Vector3(0.05,0.14,0.34),hot))
	return list

# ---------------------------------------------------------------- helpers for walkers
static func _leg(list: Array, name: String, at: Vector3, tone: Color, joint: Color, thick := 0.3, tall := 1.0) -> void:
	_part(list,name,at,func(k):
		k.ball(Vector3.ZERO,Vector3.ONE*thick,joint)
		k.box(Vector3(0,-tall*0.25,0.03),Vector3(thick,tall*0.42,thick*1.1),joint,Vector3(-0.15,0,0))
		k.box(Vector3(0,-tall*0.62,0.02),Vector3(thick*1.35,tall*0.46,thick*1.4),tone,Vector3(0.1,0,0),-1.0,0.8)
		k.box(Vector3(0,-tall*0.92,0.12),Vector3(thick*1.55,tall*0.17,thick*2.3),tone.darkened(0.25),Vector3.ZERO,-1.0,0.85))

# Insect or dog legs: from the body outwards, down to the floor.
static func _claw(list: Array, name: String, at: Vector3, out: Vector3, tone: Color, thick := 0.11) -> void:
	_part(list,name,at,func(k):
		var knee := Vector3(out.x*0.55,0.26,out.z*0.55)
		var foot := Vector3(out.x,-at.y,out.z)
		k.tube(Vector3.ZERO,knee,thick,thick*0.85,DARK,6)
		k.ball(knee,Vector3.ONE*thick*2.4,tone,Vector3.ZERO,6,4)
		k.tube(knee,foot,thick*1.25,thick*0.2,tone,6))

static func _rotor(list: Array, name: String, at: Vector3, r: float, tone: Color) -> void:
	_part(list,"body_"+name,at,func(k):
		for i in range(10):
			var a := TAU*i/10.0
			var b := TAU*(i+1)/10.0
			k.tube(Vector3(cos(a)*r,0,sin(a)*r),Vector3(cos(b)*r,0,sin(b)*r),r*0.14,r*0.14,tone,5))
	_part(list,"spin_"+name,at,func(k):
		k.ball(Vector3.ZERO,Vector3.ONE*r*0.4,DARK,Vector3.ZERO,6,4)
		k.box(Vector3.ZERO,Vector3(r*1.8,0.03,r*0.22),STEEL)
		k.box(Vector3.ZERO,Vector3(r*0.22,0.03,r*1.8),STEEL))

static func _build(name: String) -> Array:
	var list: Array = []
	if name.begins_with("tower_"): return _tower(int(name.get_slice("_",2)),int(name.get_slice("_",3)),name.begins_with("tower_base"))
	match name:
		"td_core":
			_part(list,"body",Vector3.ZERO,func(k):
				k.tube(Vector3.ZERO,Vector3(0,0.26,0),1.20,1.10,DARK,8)
				k.tube(Vector3(0,0.26,0),Vector3(0,0.34,0),0.98,0.94,CYAN,8)
				k.tube(Vector3(0,0.34,0),Vector3(0,0.60,0),0.80,0.62,STEEL,8)
				for i in range(4):
					var a := TAU*i/4.0+0.78
					k.box(Vector3(cos(a)*1.00,0.62,sin(a)*1.00),Vector3(0.34,1.24,0.40),HAZARD,Vector3(0,-a,0),-1.0,0.7)
					k.tube(Vector3(cos(a)*0.96,1.20,sin(a)*0.96),Vector3(cos(a)*0.62,1.62,sin(a)*0.62),0.12,0.07,STEEL,6))
			_part(list,"spin_ring",Vector3(0,0.66,0),func(k):
				k.crystal(Vector3(0,0,0),Vector3(0,1.55,0),0.52,glow(Color("#5fd4ff")),6)
				for i in range(3):
					var a := TAU*i/3.0
					k.crystal(Vector3(cos(a)*0.5,0.25,sin(a)*0.5),Vector3(cos(a)*0.62,0.80,sin(a)*0.62),0.16,glow(Color("#c9f6ff")),5))
		"td_gate":
			_part(list,"body",Vector3.ZERO,func(k):
				k.both(func(_s):
					k.box(Vector3(1.15,0.16,0),Vector3(0.62,0.32,0.86),DARK)
					k.box(Vector3(1.15,1.05,0),Vector3(0.40,1.70,0.52),STEEL,Vector3(0,0,0.06))
					k.box(Vector3(1.10,1.10,0.28),Vector3(0.12,1.20,0.05),glow(Color("#ff4f7a")),Vector3(0,0,0.06))
					k.box(Vector3(0.62,2.04,0),Vector3(0.96,0.34,0.50),STEEL,Vector3(0,0,0.30)))
				k.box(Vector3(0,2.24,0),Vector3(0.52,0.44,0.62),HAZARD)
				k.box(Vector3(0,2.24,0.32),Vector3(0.28,0.18,0.05),glow(Color("#ff4f7a"))))
		# ------------------------------------------------ gear of the six kits, worn on the back and shoulders
		"kit_1":
			_part(list,"body",Vector3(0,1.7,-0.55),func(k):
				k.both(func(_s): k.box(Vector3(0.46,0.30,-0.10),Vector3(0.80,0.07,0.34),Color("#69cfff"),Vector3(0.2,0.35,0.55),0.03,0.5))
				k.tube(Vector3(0,0.2,0),Vector3(0,1.15,-0.12),0.03,0.02,STEEL,5)
				k.ball(Vector3(0,1.18,-0.12),Vector3.ONE*0.13,glow(Color("#69cfff")),Vector3.ZERO,6,4))
		"kit_2":
			_part(list,"body",Vector3(0,1.75,0),func(k):
				k.both(func(_s):
					k.box(Vector3(1.10,0.05,0.10),Vector3(0.12,0.95,0.86),Color("#e6bd77"),Vector3(0,0,-0.14),0.04,0.8)
					k.box(Vector3(1.18,0.08,0.10),Vector3(0.08,0.50,0.16),glow(Color("#ffe2a0")),Vector3(0,0,-0.14))))
		"kit_3":
			_part(list,"body",Vector3(0,1.75,-0.62),func(k):
				k.box(Vector3.ZERO,Vector3(0.74,0.62,0.30),Color("#91e4aa"))
				k.box(Vector3(0,0.0,-0.17),Vector3(0.46,0.12,0.05),STEEL)
				k.box(Vector3(0,0.0,-0.17),Vector3(0.12,0.40,0.05),STEEL)
				k.tube(Vector3(0.28,0.25,0),Vector3(0.52,0.95,0.05),0.06,0.05,STEEL,6)
				k.box(Vector3(0.62,1.00,0.16),Vector3(0.36,0.12,0.12),HAZARD,Vector3(0,0,-0.5)))
		"kit_4":
			_part(list,"body",Vector3(0,1.85,-0.42),func(k):
				k.box(Vector3(0,-0.05,-0.12),Vector3(0.5,0.4,0.34),DARK)
				k.tube(Vector3(0,0.05,-0.20),Vector3(0,0.86,0.20),0.24,0.27,Color("#ff9f69"),8)
				k.tube(Vector3(0,0.86,0.20),Vector3(0,0.90,0.22),0.20,0.20,glow(Color("#ff6a1e")),8))
		"kit_5":
			_part(list,"body",Vector3(0,1.75,-0.66),func(k): k.box(Vector3.ZERO,Vector3(0.56,0.56,0.22),DARK))
			_part(list,"spin_core",Vector3(0,2.45,-0.62),func(k):
				k.crystal(Vector3(0,-0.32,0),Vector3(0,0.32,0),0.24,glow(Color("#bba4ff")),6)
				for i in range(3): k.box(Vector3(cos(TAU*i/3.0),0,sin(TAU*i/3.0))*0.40,Vector3(0.12,0.34,0.12),STEEL))
		"kit_6":
			_part(list,"body",Vector3(0,1.75,-0.52),func(k):
				k.both(func(_s):
					for i in range(3): k.box(Vector3(0.22+0.20*i,0.05-0.26*i,-0.16-0.05*i),Vector3(0.13,1.0-0.16*i,0.05),Color("#e59ee9") if i%2==0 else Color("#6a3f86"),Vector3(-0.35,0,-0.42-0.14*i),0.02,0.4)))
		# ------------------------------------------------ enemies
		"scout":
			var rust := Color("#b4552c")
			for i in range(6):
				var side := -1.0 if i<3 else 1.0
				var z := (float(i%3)-1.0)
				_claw(list,"leg_%s%d" % ["l" if (i%3+(0 if i<3 else 1))%2==0 else "r",i],Vector3(side*0.42,0.62,z*0.40),Vector3(side*0.78,0,z*0.42),rust)
			_part(list,"body",Vector3(0,0.72,0),func(k):
				k.box(Vector3(0,0.12,-0.12),Vector3(0.98,0.52,1.16),rust,Vector3.ZERO,0.13,0.84)
				k.box(Vector3(0,0.40,-0.16),Vector3(0.62,0.16,0.72),HAZARD)
				k.box(Vector3(0,0.02,0.56),Vector3(0.66,0.40,0.44),STEEL)
				k.both(func(_s): k.box(Vector3(0.18,0.06,0.79),Vector3(0.20,0.16,0.06),HOT))
				k.both(func(_s): k.tube(Vector3(0.52,0.14,-0.1),Vector3(0.62,0.14,-0.1),0.24,0.24,DARK))
				k.tube(Vector3(-0.3,0.4,-0.5),Vector3(-0.36,0.92,-0.6),0.025,0.02,DARK,5)
				k.ball(Vector3(-0.36,0.94,-0.6),Vector3.ONE*0.10,HOT,Vector3.ZERO,6,4))
		"shooter":
			var red := Color("#c23a2c")
			for s in [-1.0,1.0]: _leg(list,"leg_l" if s<0 else "leg_r",Vector3(s*0.30,0.96,0),red,DARK,0.26,0.96)
			_part(list,"body",Vector3(0,1.0,0),func(k):
				k.box(Vector3(0,0.02,0),Vector3(0.52,0.24,0.38),DARK)
				k.box(Vector3(0,0.44,0),Vector3(0.84,0.62,0.58),red,Vector3(0.1,0,0),0.12,0.86)
				k.box(Vector3(0,0.40,0.31),Vector3(0.32,0.30,0.08),Color("#e9dcc8"))
				k.ball(Vector3(0,0.96,0.06),Vector3(0.44,0.44,0.48),red)
				k.box(Vector3(0,0.95,0.27),Vector3(0.30,0.10,0.08),AMBER)
				for i in range(3): k.tube(Vector3((i-1)*0.10,1.12,-0.04),Vector3((i-1)*0.18,1.44,-0.20),0.06,0.0,COAL,5)
				k.both(func(_s):
					k.box(Vector3(0.54,0.64,0),Vector3(0.34,0.32,0.46),red.darkened(0.15),Vector3(0,0,-0.2))
					k.tube(Vector3(0.58,0.78,0),Vector3(0.78,1.04,-0.02),0.08,0.0,Color("#e9dcc8"),5)))
			_part(list,"gun",Vector3(0.56,1.42,0),func(k):
				k.box(Vector3(0,-0.24,0.05),Vector3(0.22,0.42,0.24),DARK)
				k.box(Vector3(0,-0.40,0.40),Vector3(0.30,0.28,0.70),COAL)
				k.tube(Vector3(0,-0.40,0.72),Vector3(0,-0.40,1.16),0.10,0.12,STEEL)
				k.tube(Vector3(0,-0.40,1.16),Vector3(0,-0.40,1.18),0.08,0.08,HOT))
			_part(list,"arm_l",Vector3(-0.56,1.42,0),func(k):
				k.box(Vector3(0,-0.24,0.05),Vector3(0.22,0.42,0.24),DARK)
				k.box(Vector3(0.04,-0.50,0.24),Vector3(0.28,0.28,0.36),red))
		"heavy","guard":
			var guard := name=="guard"
			var tone := Color("#e2a21e") if guard else Color("#7c858c")
			for s in [-1.0,1.0]: _leg(list,"leg_l" if s<0 else "leg_r",Vector3(s*0.36,0.84,0),tone,DARK,0.34,0.84)
			_part(list,"body",Vector3(0,0.9,0),func(k):
				k.box(Vector3(0,0.50,0),Vector3(1.20,0.88,0.84),tone,Vector3.ZERO,0.18,0.80)
				k.box(Vector3(0,0.28,0.42),Vector3(0.62,0.28,0.10),HAZARD if not guard else COAL)
				k.box(Vector3(0,1.02,0.14),Vector3(0.42,0.28,0.44),DARK)
				k.box(Vector3(0,1.03,0.37),Vector3(0.32,0.09,0.06),CYAN if guard else HOT)
				k.both(func(_s): k.box(Vector3(0.70,0.68,0),Vector3(0.46,0.56,0.66),tone.darkened(0.18),Vector3(0,0,-0.12),0.14))
				k.both(func(_s): k.tube(Vector3(0.26,0.86,-0.44),Vector3(0.26,1.20,-0.50),0.10,0.12,COAL)))
			_part(list,"arm_l",Vector3(-0.76,1.36,0),func(k):
				k.box(Vector3(0,-0.30,0.04),Vector3(0.28,0.46,0.32),DARK)
				k.box(Vector3(0,-0.64,0.14),Vector3(0.44,0.44,0.50),HAZARD if not guard else tone))
			_part(list,"arm_r",Vector3(0.76,1.36,0),func(k):
				k.box(Vector3(0,-0.30,0.04),Vector3(0.28,0.46,0.32),DARK)
				if guard:
					k.box(Vector3(-0.16,-0.42,0.52),Vector3(0.98,1.34,0.14),HAZARD,Vector3.ZERO,0.07,0.86)
					k.box(Vector3(-0.16,-0.42,0.60),Vector3(0.70,1.02,0.08),COAL,Vector3.ZERO,-1.0,0.86)
					k.box(Vector3(-0.16,-0.42,0.66),Vector3(0.10,0.70,0.04),CYAN,Vector3(0,0,0.5))
				else: k.box(Vector3(0,-0.64,0.14),Vector3(0.44,0.44,0.50),HAZARD))
		"mortar":
			var green := Color("#66803a")
			for i in range(4):
				var sx := -1.0 if i%2==0 else 1.0
				var sz := -1.0 if i<2 else 1.0
				_claw(list,"leg_%s%d" % ["l" if i in [0,3] else "r",i],Vector3(sx*0.42,0.56,sz*0.40),Vector3(sx*0.62,0,sz*0.56),green,0.15)
			_part(list,"body",Vector3(0,0.66,0),func(k):
				k.box(Vector3(0,0.12,0),Vector3(1.04,0.50,1.10),green,Vector3.ZERO,0.13,0.86)
				k.box(Vector3(0,0.04,0.56),Vector3(0.42,0.26,0.10),CYAN)
				k.both(func(_s): k.box(Vector3(0.56,0.28,-0.06),Vector3(0.22,0.36,0.62),DARK))
				k.both(func(_s):
					for i in range(3): k.tube(Vector3(0.56,0.44,-0.26+i*0.20),Vector3(0.56,0.60,-0.26+i*0.20),0.075,0.03,AMBER,6)))
			_part(list,"gun",Vector3(0,0.96,-0.1),func(k):
				k.ball(Vector3.ZERO,Vector3.ONE*0.52,DARK)
				k.tube(Vector3(0,0.04,0.02),Vector3(0,0.98,0.62),0.25,0.29,COAL,10)
				k.tube(Vector3(0,0.50,0.31),Vector3(0,0.62,0.38),0.31,0.31,HAZARD,10)
				k.tube(Vector3(0,0.98,0.62),Vector3(0,1.0,0.633),0.20,0.20,HOT,10))
		"bomber":
			var orange := Color("#d8622a")
			for s in [-1.0,1.0]: _leg(list,"leg_l" if s<0 else "leg_r",Vector3(s*0.36,0.62,0),STEEL,DARK,0.30,0.62)
			_part(list,"body",Vector3(0,0.98,0),func(k):
				k.ball(Vector3(0,0.10,0.08),Vector3(1.26,1.18,1.18),orange,Vector3.ZERO,10,7)
				k.tube(Vector3(0,0.10,0.56),Vector3(0,0.10,0.70),0.34,0.30,COAL,10)
				k.tube(Vector3(0,0.10,0.70),Vector3(0,0.10,0.72),0.24,0.24,AMBER,3)
				k.box(Vector3(0,0.70,0.12),Vector3(0.44,0.30,0.42),STEEL)
				k.both(func(_s): k.box(Vector3(0.12,0.72,0.34),Vector3(0.12,0.10,0.06),HOT))
				k.both(func(_s): k.tube(Vector3(0.30,0.46,-0.36),Vector3(0.34,1.10,-0.46),0.20,0.20,DARK))
				k.both(func(_s): k.tube(Vector3(0.34,1.10,-0.46),Vector3(0.34,1.16,-0.47),0.17,0.15,AMBER)))
			for s in [-1.0,1.0]: _part(list,"arm_l" if s<0 else "arm_r",Vector3(s*0.66,1.26,0),func(k):
				k.box(Vector3(s*0.05,-0.26,0.05),Vector3(0.24,0.44,0.28),STEEL)
				k.box(Vector3(s*0.05,-0.56,0.18),Vector3(0.32,0.30,0.38),DARK))
		"swarm":
			var red := Color("#d43a2e")
			_part(list,"float_body",Vector3(0,1.5,0),func(k):
				k.box(Vector3(0,0,0.06),Vector3(0.44,0.28,1.20),red,Vector3.ZERO,0.12,0.7)
				k.box(Vector3(0,0.02,0.62),Vector3(0.26,0.14,0.12),AMBER)
				k.both(func(_s):
					k.box(Vector3(0.46,0.04,-0.10),Vector3(0.62,0.09,0.36),red.darkened(0.2),Vector3(0,-0.3,0.12))
					k.tube(Vector3(0.30,-0.16,0.20),Vector3(0.34,-0.16,0.66),0.09,0.09,COAL)
					k.tube(Vector3(0.34,-0.16,0.66),Vector3(0.34,-0.16,0.68),0.07,0.07,HOT)))
			_rotor(list,"a",Vector3(0.94,1.54,-0.12),0.36,COAL)
			_rotor(list,"b",Vector3(-0.94,1.54,-0.12),0.36,COAL)
		"carrier","repair":
			var tone := Color("#e8eef2") if name=="carrier" else Color("#4fbf7a")
			_part(list,"float_body",Vector3(0,1.7,0),func(k):
				k.box(Vector3.ZERO,Vector3(0.84,0.56,0.80),tone,Vector3.ZERO,0.15,0.86)
				k.tube(Vector3(0,0,0.38),Vector3(0,0,0.48),0.22,0.19,DARK,10)
				k.tube(Vector3(0,0,0.48),Vector3(0,0,0.50),0.15,0.15,CYAN if name=="carrier" else glow(Color("#7dffb0")),10)
				k.box(Vector3(0,0.30,0),Vector3(0.40,0.10,0.40),HAZARD)
				k.both(func(_s): k.tube(Vector3(0.36,0.14,0),Vector3(0.88,0.30,0),0.07,0.06,DARK,6))
				if name=="carrier":
					k.tube(Vector3(0,-0.28,0),Vector3(0,-0.62,0),0.04,0.04,DARK,5)
					k.box(Vector3(0,-0.86,0),Vector3(0.62,0.46,0.52),HAZARD)
					k.box(Vector3(0,-0.86,0),Vector3(0.18,0.48,0.54),COAL)
				else:
					k.box(Vector3(0,-0.34,0.24),Vector3(0.12,0.34,0.05),glow(Color("#aaffcc")))
					k.box(Vector3(0,-0.34,0.24),Vector3(0.34,0.12,0.05),glow(Color("#aaffcc"))))
			_rotor(list,"a",Vector3(0.94,2.02,0),0.44,tone)
			_rotor(list,"b",Vector3(-0.94,2.02,0),0.44,tone)
		"runner":
			var tone := Color("#d3dae4")
			for i in range(4):
				var sx := -1.0 if i%2==0 else 1.0
				var sz := -0.52 if i<2 else 0.46
				_part(list,"leg_%s%d" % ["l" if i in [0,3] else "r",i],Vector3(sx*0.24,0.74,sz),func(k):
					k.box(Vector3(sx*0.05,-0.14,-0.02),Vector3(0.17,0.42,0.26),tone,Vector3(0.3,0,0))
					k.box(Vector3(sx*0.05,-0.44,0.0),Vector3(0.12,0.38,0.14),DARK,Vector3(-0.3,0,0))
					k.box(Vector3(sx*0.05,-0.67,0.08),Vector3(0.16,0.13,0.28),STEEL))
			_part(list,"body",Vector3(0,0.86,0),func(k):
				k.box(Vector3(0,0.04,-0.08),Vector3(0.48,0.42,1.28),tone,Vector3.ZERO,0.13,0.8)
				k.box(Vector3(0,0.26,0.72),Vector3(0.34,0.30,0.50),tone,Vector3(0.25,0,0))
				k.box(Vector3(0,0.14,1.00),Vector3(0.24,0.18,0.30),DARK)
				k.both(func(_s): k.box(Vector3(0.15,0.32,0.88),Vector3(0.08,0.07,0.16),CYAN))
				for i in range(4): k.tube(Vector3(0,0.22,0.36-i*0.28),Vector3(0,0.66-i*0.07,0.10-i*0.30),0.10,0.0,Color("#3f7dff"),4)
				k.tube(Vector3(0,0.12,-0.70),Vector3(0,0.42,-1.20),0.08,0.0,Color("#3f7dff"),5))
		# ------------------------------------------------ bosses
		"colossus":
			var rust := Color("#a4532d")
			_giant(list,rust,Color("#6d5a50"),COAL,HOT)
			_part(list,"body_crane",Vector3(-0.5,2.05,-0.4),func(k):
				k.tube(Vector3.ZERO,Vector3(-0.10,0.66,0),0.13,0.10,DARK)
				k.tube(Vector3(-0.10,0.64,0),Vector3(-0.52,1.02,0.70),0.07,0.05,HAZARD,4)
				k.tube(Vector3(-0.52,1.02,0.70),Vector3(-0.52,0.56,0.70),0.02,0.02,COAL,4)
				k.ball(Vector3(-0.52,0.44,0.70),Vector3.ONE*0.30,COAL,Vector3.ZERO,8,5))
			_part(list,"body_pipes",Vector3(0.32,2.1,-0.42),func(k):
				k.tube(Vector3.ZERO,Vector3(0,0.52,-0.06),0.12,0.14,COAL)
				k.tube(Vector3(0.30,-0.1,0),Vector3(0.30,0.36,-0.06),0.10,0.12,COAL)
				k.tube(Vector3(0,0.52,-0.06),Vector3(0,0.55,-0.06),0.11,0.11,HOT)
				k.tube(Vector3(0.30,0.36,-0.06),Vector3(0.30,0.39,-0.06),0.09,0.09,HOT))
		"sentinel":
			_giant(list,Color("#dbe3ea"),Color("#7f8c99"),DARK,CYAN)
			_part(list,"body_tanks",Vector3(0,2.0,-0.34),func(k):
				k.both(func(_s):
					k.tube(Vector3(0.36,-0.1,0),Vector3(0.38,0.56,0),0.21,0.21,CYAN,10)
					k.tube(Vector3(0.38,0.56,0),Vector3(0.38,0.68,0),0.25,0.20,DARK,10)
					k.tube(Vector3(0.36,-0.16,0),Vector3(0.36,-0.02,0),0.25,0.25,DARK,10)))
		"titan":
			_giant(list,Color("#43322f"),Color("#5a3a30"),Color("#241a1a"),HOT,true)
			_part(list,"body_rocks",Vector3(0,1.9,-0.1),func(k):
				var dice := RandomNumberGenerator.new()
				dice.seed = 5
				for i in range(9):
					var x := dice.randf_range(-0.85,0.85)
					var foot := Vector3(x,dice.randf_range(-0.2,0.05),dice.randf_range(-0.4,0.1))
					k.crystal(foot,foot+Vector3(x*0.35,dice.randf_range(0.4,0.8),-0.15),dice.randf_range(0.10,0.17),HOT if i%3==0 else Color("#3a2c2a")))
		"warden":
			_giant(list,Color("#d5e8f5"),Color("#7fa9c8"),Color("#3d5568"),glow(Color("#6fe0ff")))
			_part(list,"body_ice",Vector3(0,1.8,-0.2),func(k):
				var ice := Color(0.45,0.82,1.0,0.55)
				k.both(func(_s):
					for i in range(4): k.crystal(Vector3(0.34+i*0.20,0.10,-0.05),Vector3(0.55+i*0.36,0.95-i*0.10,-0.42),0.15-i*0.015,ice))
				for i in range(3): k.crystal(Vector3((i-1)*0.16,0.28,-0.12),Vector3((i-1)*0.34,1.12-absf(i-1)*0.24,-0.36),0.13,ice))
		"overlord":
			_giant(list,Color("#4b3f66"),Color("#6b5a94"),Color("#1f1a2b"),glow(Color("#d05cff")))
			_part(list,"body_pods",Vector3(0,2.05,-0.1),func(k):
				k.both(func(_s):
					k.box(Vector3(0.62,0.22,0),Vector3(0.52,0.44,0.62),Color("#4b3f66"))
					for x in range(2):
						for y in range(2): k.box(Vector3(0.62+(x-0.5)*0.22,0.22+(y-0.5)*0.18,0.32),Vector3(0.14,0.12,0.06),glow(Color("#d05cff")))
					k.tube(Vector3(0.16,0.2,-0.2),Vector3(0.42,0.95,-0.5),0.07,0.0,Color("#6b5a94"),4)))
		"leviathan":
			var navy := Color("#4c6488")
			var pale := Color("#dce6ee")
			for i in range(4):
				var sx := -1.0 if i%2==0 else 1.0
				_leg(list,"leg_%s%d" % ["l" if i in [0,3] else "r",i],Vector3(sx*0.62,0.66,-0.55 if i<2 else 0.55),navy,DARK,0.30,0.66)
			_part(list,"body",Vector3(0,0.9,0),func(k):
				k.box(Vector3(0,0.12,0),Vector3(1.16,0.72,1.86),navy,Vector3.ZERO,0.18,0.80)
				k.box(Vector3(0,-0.12,0),Vector3(1.20,0.14,1.80),pale)
				k.box(Vector3(0,0.60,-0.26),Vector3(0.66,0.42,0.62),HAZARD)
				k.box(Vector3(0,0.92,-0.30),Vector3(0.48,0.28,0.44),pale)
				k.box(Vector3(0,0.92,-0.07),Vector3(0.38,0.12,0.05),CYAN)
				k.tube(Vector3(0,1.05,-0.36),Vector3(0,1.55,-0.40),0.04,0.03,DARK,5)
				for i in range(5): k.tube(Vector3(0,0.44,-0.55-i*0.10),Vector3(0,0.72-i*0.05,-0.80-i*0.20),0.10,0.0,CYAN,4)
				k.tube(Vector3(0,0.10,-0.90),Vector3(0.30,0.06,-1.52),0.26,0.12,navy)
				k.tube(Vector3(0.30,0.06,-1.52),Vector3(0.10,0.40,-1.96),0.12,0.0,CYAN,5))
			_part(list,"arm_neck",Vector3(0,1.26,0.78),func(k):
				k.tube(Vector3(0,-0.14,-0.06),Vector3(0,0.40,0.34),0.32,0.25,navy)
				k.tube(Vector3(0,0.40,0.34),Vector3(0,0.92,0.42),0.25,0.21,pale)
				k.box(Vector3(0,1.10,0.66),Vector3(0.44,0.32,0.80),pale,Vector3(0.12,0,0),0.11,0.8)
				k.box(Vector3(0,0.86,0.70),Vector3(0.34,0.12,0.62),navy,Vector3(0.32,0,0))
				k.both(func(_s): k.box(Vector3(0.20,1.18,0.74),Vector3(0.07,0.09,0.20),CYAN))
				k.both(func(_s): k.tube(Vector3(0.16,1.24,0.34),Vector3(0.34,1.66,-0.02),0.09,0.0,CYAN,4)))
		"tyrant":
			var ink := Color("#2a2147")
			var pink := glow(Color("#ff3fd0"))
			_part(list,"float_body",Vector3(0,1.6,0),func(k):
				k.tube(Vector3(0,-0.8,0),Vector3(0,0,0),0.0,0.82,ink,6)
				k.tube(Vector3(0,0,0),Vector3(0,0.72,0),0.82,0.40,ink.lightened(0.10),6)
				k.box(Vector3(0,0.10,0.66),Vector3(0.62,0.44,0.22),COAL)
				k.crystal(Vector3(0,-0.14,0.80),Vector3(0,0.36,0.82),0.16,pink,4)
				k.both(func(_s): k.box(Vector3(0.22,0.30,0.70),Vector3(0.18,0.07,0.10),CYAN,Vector3(0,0,0.4)))
				for i in range(6):
					var w := Vector3(cos(TAU*i/6.0),0,sin(TAU*i/6.0))
					k.tube(w*0.40+Vector3(0,0.68,0),w*0.62+Vector3(0,1.20,0),0.09,0.0,pink if i%2==0 else CYAN,4))
			_part(list,"spin_ring",Vector3(0,1.6,0),func(k):
				for i in range(4):
					var w := Vector3(cos(TAU*i/4.0),0,sin(TAU*i/4.0))
					k.crystal(w*1.18+Vector3(0,-0.45,0),w*1.18+Vector3(0,0.45,0),0.20,ink.lightened(0.2),4)
					k.ball(w*1.18,Vector3.ONE*0.22,pink if i%2==0 else CYAN,Vector3.ZERO,6,4))
		_:
			_part(list,"body",Vector3.ZERO,func(k): _still(k,name))
			if name=="turret" or name=="tesla": pass
	return list

# The body shared by most bosses: huge shoulders, long arms, small head.
static func _giant(list: Array, tone: Color, second: Color, dark: Color, light: Color, cracks := false) -> void:
	for s in [-1.0,1.0]:
		_part(list,"leg_l" if s<0 else "leg_r",Vector3(s*0.40,0.92,-0.02),func(k):
			k.ball(Vector3.ZERO,Vector3.ONE*0.42,dark)
			k.box(Vector3(0,-0.22,0.04),Vector3(0.42,0.40,0.46),second,Vector3(-0.15,0,0))
			k.box(Vector3(0,-0.56,0.02),Vector3(0.56,0.50,0.58),tone,Vector3(0.08,0,0),-1.0,0.78)
			k.box(Vector3(0,-0.56,0.31),Vector3(0.26,0.20,0.06),light)
			k.box(Vector3(0,-0.84,0.12),Vector3(0.66,0.20,0.88),second,Vector3.ZERO,-1.0,0.84))
	_part(list,"body",Vector3(0,1.04,0),func(k):
		k.box(Vector3(0,0.02,0),Vector3(0.76,0.30,0.54),dark)
		k.box(Vector3(0,0.62,0.02),Vector3(1.42,0.92,0.92),tone,Vector3(0.12,0,0),0.20,0.92)
		k.box(Vector3(0,0.30,0.42),Vector3(0.62,0.30,0.20),second)
		k.tube(Vector3(0,0.64,0.46),Vector3(0,0.64,0.58),0.27,0.24,dark,10)
		k.tube(Vector3(0,0.64,0.58),Vector3(0,0.64,0.61),0.19,0.17,light,10)
		k.box(Vector3(0,1.08,0.34),Vector3(0.44,0.32,0.42),second)
		k.both(func(_s): k.box(Vector3(0.11,1.10,0.56),Vector3(0.13,0.08,0.05),light))
		if cracks:
			k.both(func(_s):
				k.box(Vector3(0.40,0.78,0.52),Vector3(0.05,0.50,0.05),light,Vector3(0.12,0,0.5))
				k.box(Vector3(0.50,0.44,0.50),Vector3(0.05,0.36,0.05),light,Vector3(0.12,0,-0.5)))
		k.both(func(_s): k.box(Vector3(0.92,0.92,0),Vector3(0.68,0.62,0.86),tone,Vector3(0,0,-0.24),0.19)))
	for s in [-1.0,1.0]:
		_part(list,"arm_l" if s<0 else "arm_r",Vector3(s*1.02,1.74,0.02),func(k):
			k.ball(Vector3.ZERO,Vector3.ONE*0.40,dark)
			k.box(Vector3(s*0.05,-0.34,0.04),Vector3(0.36,0.50,0.40),second)
			k.box(Vector3(s*0.07,-0.84,0.18),Vector3(0.58,0.64,0.62),tone,Vector3(-0.35,0,0),0.16)
			k.box(Vector3(s*0.07,-0.80,0.50),Vector3(0.30,0.22,0.06),light,Vector3(-0.35,0,0))
			for f in range(3): k.tube(Vector3(s*0.07+(f-1)*0.18,-1.06,0.34),Vector3(s*0.07+(f-1)*0.20,-1.36,0.62),0.11,0.03,dark,5))

# Everything that stands still.
# Tower defense: a base with one light per level and a head that looks more dangerous with every level.
const TOWER_TONES := ["#ff9d3c","#7fb4ff","#8ff0ff","#ff4f7a"]

static func _tower(type: int, level: int, base: bool) -> Array:
	var list: Array = []
	var tone := Color(TOWER_TONES[type])
	if base:
		_part(list,"body",Vector3.ZERO,func(k):
			k.tube(Vector3.ZERO,Vector3(0,0.22,0),1.08,1.00,DARK,8)
			k.tube(Vector3(0,0.22,0),Vector3(0,0.30,0),0.90,0.86,tone,8)
			k.tube(Vector3(0,0.30,0),Vector3(0,0.62,0),0.72,0.54,STEEL,8)
			for i in range(4):
				var a := TAU*i/4.0+0.78
				k.box(Vector3(cos(a)*0.86,0.24,sin(a)*0.86),Vector3(0.30,0.34,0.30),STEEL,Vector3(0,-a,0))
			for i in range(3): k.box(Vector3((i-1)*0.32,0.13,1.00),Vector3(0.22,0.16,0.14),glow(Color("#ffd24d")) if i<level else COAL))
		return list
	var big := 0.92+0.12*level
	match type:
		0:
			_part(list,"body",Vector3(0,0.86,0),func(k):
				k.box(Vector3(0,0.06,-0.06),Vector3(0.96,0.62,0.96)*big,tone,Vector3.ZERO,0.12,0.84)
				k.box(Vector3(0,0.42,-0.16),Vector3(0.52,0.18,0.52)*big,STEEL)
				k.both(func(_s): k.box(Vector3(0.52*big,0.02,0.02),Vector3(0.16,0.46,0.70)*big,DARK))
				if level>=2: k.both(func(_s): k.box(Vector3(0.40*big,0.12,0.50),Vector3(0.40,0.62,0.12)*big,STEEL,Vector3(0,0.35,0)))
				if level>=3: k.box(Vector3(0,0.56,-0.42),Vector3(0.70,0.12,0.12),glow(tone)))
			_part(list,"gun",Vector3(0,0.92,0.36),func(k):
				for x in ([-0.22,0.22] if level>=3 else [0.0]):
					var r := 0.17 if level>=3 else 0.17+0.03*level
					k.tube(Vector3(x,0,0),Vector3(x,0,0.80+0.12*level),r,r*0.86,STEEL)
					k.tube(Vector3(x,0,0.72+0.12*level),Vector3(x,0,0.98+0.12*level),r*1.35,r*1.35,DARK)
					k.tube(Vector3(x,0,0.98+0.12*level),Vector3(x,0,1.00+0.12*level),r*0.9,r*0.9,HOT))
		1:
			_part(list,"body",Vector3(0,0.60,0),func(k):
				k.tube(Vector3.ZERO,Vector3(0,0.90+0.22*level,0),0.30,0.20,STEEL)
				for i in range(2+level): k.tube(Vector3(0,0.14+0.26*i,0),Vector3(0,0.26+0.26*i,0),0.56-0.05*i,0.56-0.05*i,Color("#c77b3a"),10))
			_part(list,"spin_ring",Vector3(0,1.72+0.22*level,0),func(k):
				k.ball(Vector3.ZERO,Vector3.ONE*(0.62+0.10*level),glow(tone))
				for i in range(level+1):
					var a := TAU*i/float(level+1)
					k.box(Vector3(cos(a),0,sin(a))*0.62,Vector3(0.30,0.12,0.12),STEEL,Vector3(0,-a,0)))
		2:
			_part(list,"body",Vector3(0,0.60,0),func(k): k.tube(Vector3.ZERO,Vector3(0,0.24,0),0.56,0.70,Color("#4f7ea6"),8))
			_part(list,"spin_ring",Vector3(0,0.80,0),func(k):
				k.crystal(Vector3(0,0,0),Vector3(0,1.20+0.26*level,0),0.36+0.04*level,glow(tone),6)
				for i in range(2+level):
					var a := TAU*i/float(2+level)
					k.crystal(Vector3(cos(a),0,sin(a))*0.34,Vector3(cos(a)*0.78,0.62+0.12*level,sin(a)*0.78),0.18,Color("#c9f3ff"),5))
		3:
			_part(list,"body",Vector3(0,0.94,0),func(k):
				k.ball(Vector3.ZERO,Vector3(0.94,0.86,0.94)*big,Color("#4a4f63"))
				k.box(Vector3(0,0.40,-0.10),Vector3(0.30,0.24,0.80)*big,tone)
				if level>=2: k.both(func(_s): k.box(Vector3(0.54*big,0.06,-0.16),Vector3(0.12,0.70,0.60)*big,tone,Vector3(0,0,-0.35)))
				if level>=3: k.both(func(_s): k.tube(Vector3(0.30,0.40,-0.40),Vector3(0.46,1.10,-0.62),0.07,0.02,glow(tone),5)))
			_part(list,"gun",Vector3(0,0.98,0.34),func(k):
				var long := 0.80+0.16*level
				k.both(func(_s): k.box(Vector3(0.17,0,long*0.5),Vector3(0.12,0.22,long),STEEL))
				k.tube(Vector3(0,0,0),Vector3(0,0,long*0.92),0.08,0.08,glow(tone),6)
				k.ball(Vector3(0,0,long),Vector3.ONE*0.24,glow(Color("#fff0f4")),Vector3.ZERO,6,4))
	return list

static func _still(k, name: String) -> void:
	match name:
		"crate","cargo":
			var wood := Color("#d49a24") if name=="crate" else Color("#a8472c")
			k.box(Vector3(0,0.80,0),Vector3(1.44,1.36,1.44),wood)
			for x in [-1.0,1.0]:
				for z in [-1.0,1.0]: k.box(Vector3(x*0.66,0.80,z*0.66),Vector3(0.26,1.56,0.26),DARK if name=="crate" else HAZARD)
			k.box(Vector3(0,1.50,0),Vector3(1.10,0.12,0.26),DARK)
			k.box(Vector3(0,0.86,0.74),Vector3(0.34,0.30,0.08),AMBER)
		"tire":
			for i in range(3):
				var y := 0.24+i*0.44
				k.tube(Vector3(-0.1,y-0.20,0),Vector3(-0.1,y+0.20,0),0.76,0.76,COAL if i!=1 else Color("#30343d"),12)
				k.tube(Vector3(-0.1,y+0.19,0),Vector3(-0.1,y+0.215,0),0.42,0.42,DARK,10)
			k.tube(Vector3(0.78,0.70,0.42),Vector3(1.02,0.62,0.66),0.70,0.70,Color("#30343d"),12)
		"soda":
			k.box(Vector3(0,1.10,0),Vector3(1.10,2.10,0.86),Color("#c8342e"),Vector3.ZERO,0.11)
			k.box(Vector3(-0.12,1.32,0.44),Vector3(0.66,1.20,0.06),CYAN)
			for r in range(3):
				for c in range(3): k.box(Vector3(-0.32+c*0.20,0.94+r*0.38,0.49),Vector3(0.13,0.24,0.06),[Color("#f3c13a"),Color("#3a7bff"),Color("#ff5a4a")][r])
			k.box(Vector3(0.40,1.30,0.44),Vector3(0.18,0.50,0.06),AMBER)
			k.box(Vector3(-0.10,0.36,0.44),Vector3(0.60,0.22,0.06),COAL)
		"explosive","barrel","hazard":
			var tone := Color("#d23a2c") if name=="explosive" else Color("#e7b21c") if name=="hazard" else Color("#5c7f94")
			k.tube(Vector3(0,0.06,0),Vector3(0,1.72,0),0.70,0.70,tone,12)
			for y in [0.10,0.62,1.14,1.66]: k.tube(Vector3(0,y-0.07,0),Vector3(0,y+0.07,0),0.76,0.76,DARK if name!="barrel" else STEEL,12)
			k.tube(Vector3(0,1.72,0),Vector3(0,1.80,0),0.30,0.26,AMBER if name!="barrel" else DARK,8)
			k.box(Vector3(0,0.88,0.70),Vector3(0.52,0.34,0.08),COAL if name!="explosive" else HAZARD)
		"toolbox":
			k.box(Vector3(0,0.48,0),Vector3(1.70,0.80,0.92),Color("#c93a30"))
			k.box(Vector3(0,0.98,0),Vector3(1.62,0.32,0.84),Color("#a92c26"),Vector3.ZERO,-1.0,0.78)
			k.both(func(_s): k.box(Vector3(0.44,0.80,0.46),Vector3(0.20,0.34,0.08),STEEL))
			k.tube(Vector3(-0.42,1.36,0),Vector3(0.42,1.36,0),0.09,0.09,DARK,6)
			k.both(func(_s): k.tube(Vector3(0.42,1.10,0),Vector3(0.42,1.36,0),0.07,0.07,DARK,6))
		"engine":
			k.box(Vector3(0,0.66,0),Vector3(1.10,0.90,1.10),STEEL)
			k.both(func(_s):
				k.box(Vector3(0.50,1.16,0),Vector3(0.42,0.46,1.06),Color("#c9382c"),Vector3(0,0,-0.5))
				for i in range(3): k.tube(Vector3(0.60,0.72,-0.34+i*0.34),Vector3(0.92,0.24,-0.34+i*0.34),0.10,0.09,Color("#d8c8b0"),6))
			k.box(Vector3(0,1.44,0),Vector3(0.46,0.30,0.72),DARK)
			k.box(Vector3(0,1.46,0.37),Vector3(0.32,0.14,0.05),AMBER)
			k.tube(Vector3(0,0.60,0.54),Vector3(0,0.60,0.70),0.36,0.36,COAL,10)
		"dumpster":
			k.box(Vector3(0,0.76,0),Vector3(1.80,1.02,1.16),Color("#4c8a45"),Vector3.ZERO,0.09)
			k.box(Vector3(0,1.36,-0.06),Vector3(1.86,0.20,1.14),COAL,Vector3(0.12,0,0))
			k.box(Vector3(0,0.76,0.60),Vector3(1.20,0.12,0.06),HAZARD)
			for x in [-0.7,0.7]:
				for z in [-0.42,0.42]: k.tube(Vector3(x-0.07,0.13,z),Vector3(x+0.07,0.13,z),0.15,0.15,COAL,8)
		"battery":
			k.box(Vector3(0,0.72,0),Vector3(1.60,1.20,1.04),DARK)
			for x in [-1.0,1.0]:
				for y in [0.22,1.22]: k.box(Vector3(x*0.70,y,0),Vector3(0.30,0.30,1.14),HAZARD)
			k.box(Vector3(-0.22,0.72,0.53),Vector3(0.18,0.52,0.05),CYAN,Vector3(0,0,-0.4))
			k.box(Vector3(0.28,0.72,0.53),Vector3(0.36,0.12,0.05),CYAN)
			k.tube(Vector3(-0.40,1.30,0),Vector3(-0.40,1.56,0),0.17,0.17,Color("#d23a2c"))
			k.tube(Vector3(0.40,1.30,0),Vector3(0.40,1.56,0),0.17,0.17,STEEL)
		"gears":
			for g in [[Vector3(-0.30,0.72,0.0),0.66,HAZARD],[Vector3(0.58,0.46,0.28),0.44,STEEL]]:
				var at: Vector3 = g[0]
				k.tube(at-Vector3(0,0,0.13),at+Vector3(0,0,0.13),g[1],g[1],g[2],12)
				k.tube(at-Vector3(0,0,0.17),at+Vector3(0,0,0.17),g[1]*0.4,g[1]*0.4,COAL,8)
				for i in range(8):
					var a := TAU*i/8.0
					k.box(at+Vector3(cos(a),sin(a),0)*g[1]*1.05,Vector3(0.20,0.20,0.22),g[2],Vector3(0,0,a))
		"scrap":
			var dice := RandomNumberGenerator.new()
			dice.seed = 11
			for i in range(9):
				var a := TAU*i/9.0
				var r := dice.randf_range(0.15,0.72)
				k.box(Vector3(cos(a)*r,0.20+dice.randf_range(0,0.55)*(1.0-r),sin(a)*r),Vector3(dice.randf_range(0.35,0.8),dice.randf_range(0.12,0.4),dice.randf_range(0.3,0.6)),[Color("#a4532d"),STEEL,DARK,Color("#7c6a52")][i%4],Vector3(dice.randf_range(-0.6,0.6),a,dice.randf_range(-0.6,0.6)))
		"console":
			k.box(Vector3(0,0.42,0),Vector3(1.50,0.84,0.90),STEEL,Vector3.ZERO,-1.0,0.92)
			k.box(Vector3(0,0.90,0.18),Vector3(1.36,0.14,0.66),DARK,Vector3(0.35,0,0))
			for i in range(4): k.box(Vector3(-0.45+i*0.30,0.99,0.24),Vector3(0.18,0.05,0.30),AMBER if i%2==0 else CYAN,Vector3(0.35,0,0))
			k.box(Vector3(0,1.50,-0.28),Vector3(1.34,0.90,0.16),DARK,Vector3(-0.14,0,0))
			k.box(Vector3(0,1.50,-0.18),Vector3(1.14,0.70,0.06),CYAN,Vector3(-0.14,0,0))
		"coolant","plasma","containment":
			var light := CYAN if name!="plasma" else glow(Color("#c25cff"))
			k.tube(Vector3(0,0,0),Vector3(0,0.42,0),0.80,0.66,STEEL,10)
			k.tube(Vector3(0,0.40,0),Vector3(0,1.44,0),0.50,0.50,light,10)
			k.tube(Vector3(0,1.42,0),Vector3(0,1.74,0),0.66,0.48,DARK,10)
			for i in range(4):
				var a := TAU*i/4.0+0.78
				k.box(Vector3(cos(a)*0.58,0.92,sin(a)*0.58),Vector3(0.16,1.10,0.16),HAZARD if name!="containment" else STEEL,Vector3(0,-a,0))
			k.box(Vector3(0,1.84,0),Vector3(0.56,0.12,0.16),STEEL)
		"reactor":
			k.tube(Vector3(0,0,0),Vector3(0,0.44,0),1.10,0.92,DARK,12)
			k.ball(Vector3(0,1.14,0),Vector3.ONE*1.22,CYAN,Vector3.ZERO,10,7)
			for i in range(4):
				var a := TAU*i/4.0
				k.tube(Vector3(cos(a)*0.95,0.2,sin(a)*0.95),Vector3(cos(a)*0.72,1.86,sin(a)*0.72),0.15,0.11,STEEL,6)
			k.tube(Vector3(0,1.80,0),Vector3(0,2.04,0),0.82,0.60,DARK,12)
		"cables":
			for i in range(3):
				var y := 0.16+i*0.22
				for j in range(10):
					var a := TAU*j/10.0
					var b := TAU*(j+1)/10.0
					var r := 0.74-i*0.12
					k.tube(Vector3(cos(a)*r,y,sin(a)*r),Vector3(cos(b)*r,y,sin(b)*r),0.13,0.13,[COAL,Color("#d9772c"),DARK][i],5)
			k.box(Vector3(0.70,0.30,0.40),Vector3(0.30,0.24,0.24),AMBER)
		"emitter","turret","tesla":
			k.tube(Vector3(0,0,0),Vector3(0,0.34,0),0.95,0.72,DARK,8)
			for i in range(4):
				var a := TAU*i/4.0+0.78
				k.box(Vector3(cos(a)*0.72,0.22,sin(a)*0.72),Vector3(0.40,0.34,0.30),HAZARD,Vector3(0,-a,0))
			k.tube(Vector3(0,0.34,0),Vector3(0,1.20,0),0.34,0.26,STEEL)
			if name=="tesla":
				for y in [0.62,0.86,1.10]: k.tube(Vector3(0,y,0),Vector3(0,y+0.10,0),0.44,0.44,Color("#c77b3a"),10)
				k.ball(Vector3(0,1.60,0),Vector3.ONE*0.74,glow(Color("#8fb8ff")))
			else:
				k.box(Vector3(0,1.46,0),Vector3(0.66,0.54,0.72),STEEL)
				k.box(Vector3(0,1.76,-0.05),Vector3(0.46,0.14,0.46),HAZARD)
				k.tube(Vector3(0,1.46,0.34),Vector3(0,1.46,1.02),0.17,0.15,COAL)
				k.tube(Vector3(0,1.46,1.02),Vector3(0,1.46,1.05),0.12,0.12,CYAN)
		"wall":
			k.box(Vector3(0,0.86,0),Vector3(1.90,1.60,0.50),STEEL)
			for x in [-0.8,0.0,0.8]: k.box(Vector3(x,0.92,0),Vector3(0.30,1.90,0.68),DARK)
			for x in [-0.4,0.4]: k.box(Vector3(x,0.98,0.26),Vector3(0.24,0.92,0.06),CYAN)
		"pillar":
			k.tube(Vector3(0,0,0),Vector3(0,0.30,0),0.72,0.62,DARK,8)
			k.tube(Vector3(0,0.30,0),Vector3(0,2.10,0),0.42,0.42,STEEL,8)
			for y in [0.70,1.30,1.90]: k.tube(Vector3(0,y,0),Vector3(0,y+0.14,0),0.50,0.50,CYAN,8)
			k.tube(Vector3(0,2.10,0),Vector3(0,2.36,0),0.60,0.40,DARK,8)
		"bollard":
			k.box(Vector3(0,0.20,0),Vector3(1.50,0.36,1.10),DARK)
			k.tube(Vector3(0,0.36,0),Vector3(0,1.02,0),0.36,0.40,HAZARD)
			for y in [0.50,0.68]: k.tube(Vector3(0,y,0),Vector3(0,y+0.13,0),0.48,0.48,Color("#c99a5c"),10)
			k.box(Vector3(0,1.16,0),Vector3(1.24,0.32,0.62),HAZARD)
		"tank":
			k.tube(Vector3(-0.82,0.86,0),Vector3(0.82,0.86,0),0.58,0.58,Color("#ece6dc"),12)
			k.both(func(_s): k.tube(Vector3(0.82,0.86,0),Vector3(1.02,0.86,0),0.58,0.30,Color("#e07a2e"),12))
			k.tube(Vector3(-0.24,0.86,0),Vector3(0.24,0.86,0),0.61,0.61,Color("#e07a2e"),12)
			k.both(func(_s): k.box(Vector3(0.56,0.24,0),Vector3(0.26,0.50,0.90),DARK))
			k.tube(Vector3(0.1,1.40,0),Vector3(0.1,1.72,0),0.12,0.12,STEEL,6)
		"buoy":
			k.tube(Vector3(0,0.02,0),Vector3(0,0.52,0),0.58,0.86,Color("#e0602c"),12)
			k.tube(Vector3(0,0.52,0),Vector3(0,0.74,0),0.86,0.60,Color("#eee6da"),12)
			for i in range(3):
				var a := TAU*i/3.0
				k.tube(Vector3(cos(a)*0.46,0.74,sin(a)*0.46),Vector3(cos(a)*0.16,1.70,sin(a)*0.16),0.06,0.05,DARK,5)
			k.tube(Vector3(0,1.66,0),Vector3(0,2.02,0),0.26,0.22,AMBER,8)
		"ice":
			var ice := Color(0.50,0.84,1.0,0.6)
			for i in range(6):
				var a := TAU*i/6.0
				k.crystal(Vector3(cos(a)*0.32,0,sin(a)*0.32),Vector3(cos(a)*0.90,1.00+0.4*(i%2),sin(a)*0.90),0.26,ice)
			k.crystal(Vector3.ZERO,Vector3(0,2.05,0),0.40,ice)
		"shack":
			k.box(Vector3(0,0.68,0),Vector3(1.64,1.32,1.40),Color("#9a7450"),Vector3.ZERO,0.05)
			k.box(Vector3(-0.46,1.50,0),Vector3(1.24,0.13,1.76),Color("#c2542e"),Vector3(0,0,0.55),0.04)
			k.box(Vector3(0.46,1.50,0),Vector3(1.24,0.13,1.76),Color("#a9441f"),Vector3(0,0,-0.55),0.04)
			k.box(Vector3(0.28,0.54,0.71),Vector3(0.46,0.98,0.07),Color("#5c4330"))
			k.box(Vector3(-0.40,0.78,0.71),Vector3(0.44,0.40,0.07),CYAN)
			k.tube(Vector3(-0.5,1.5,-0.3),Vector3(-0.5,2.20,-0.3),0.05,0.04,DARK,5)
			k.tube(Vector3(0.98,0,0.50),Vector3(0.98,0.60,0.50),0.24,0.24,Color("#a4532d"))
		"crusher":
			k.box(Vector3(0,0.40,-0.2),Vector3(1.80,0.80,1.20),DARK)
			k.both(func(_s): k.box(Vector3(0.72,1.14,-0.3),Vector3(0.36,1.50,0.66),HAZARD))
			k.box(Vector3(0,1.78,-0.3),Vector3(1.84,0.48,0.82),HAZARD)
			k.box(Vector3(0,1.24,-0.3),Vector3(1.00,0.60,0.56),STEEL)
			for i in range(4): k.tube(Vector3(-0.36+i*0.24,0.94,-0.3),Vector3(-0.36+i*0.24,0.72,-0.3),0.11,0.0,COAL,4)
			k.box(Vector3(0,0.44,0.84),Vector3(0.86,0.14,1.10),COAL,Vector3(0.28,0,0))
			k.tube(Vector3(-0.92,1.0,-0.6),Vector3(-0.92,2.30,-0.6),0.13,0.15,STEEL)
			k.box(Vector3(0,1.80,0.13),Vector3(0.70,0.16,0.05),AMBER)
		"workshop","warehouse":
			var tone := HAZARD if name=="workshop" else Color("#56688c")
			k.box(Vector3(0,0.76,0),Vector3(2.00,1.50,1.60),STEEL if name=="workshop" else tone,Vector3.ZERO,0.10)
			k.box(Vector3(0,1.62,0),Vector3(2.08,0.34,1.68),tone,Vector3.ZERO,-1.0,0.84)
			k.box(Vector3(0.1,0.62,0.80),Vector3(1.16,1.08,0.08),COAL)
			if name=="workshop": k.box(Vector3(0.1,0.80,0.83),Vector3(0.90,0.12,0.05),CYAN)
			else:
				for i in range(4): k.box(Vector3(0.1,0.26+i*0.25,0.84),Vector3(1.04,0.18,0.05),STEEL)
			k.box(Vector3(0.1,1.30,0.84),Vector3(0.70,0.12,0.06),AMBER)
			k.tube(Vector3(-0.66,1.76,-0.3),Vector3(-0.66,2.40,-0.3),0.14,0.17,DARK)
			k.ball(Vector3(0.56,2.04,-0.2),Vector3(0.60,0.34,0.60),Color("#dfe5ea"),Vector3(0.6,0,0))
		"container_blue","container_red":
			var tone := Color("#2f62c8") if name=="container_blue" else Color("#c2372e")
			var stack := [[Vector3(0,0.48,0.10),0.0],[Vector3(0.06,1.40,-0.08),0.16]]
			for s in stack:
				var keep: Transform3D = k.place
				k.place = Transform3D(Basis.from_euler(Vector3(0,s[1],0)),s[0])
				k.box(Vector3.ZERO,Vector3(2.10,0.90,0.94),tone,Vector3.ZERO,0.05)
				for i in range(6): k.box(Vector3(-0.84+i*0.34,0,0.47),Vector3(0.12,0.70,0.06),tone.darkened(0.25))
				for x in [-1.0,1.0]:
					for y in [-0.38,0.38]: k.box(Vector3(x*0.98,y,0),Vector3(0.18,0.18,1.02),HAZARD)
				k.place = keep
		"frost_tower","frost_relay","magma_tower","neon_tower":
			var cold := name.begins_with("frost")
			var tone := Color("#8fb2c8") if cold else Color("#4a322c") if name=="magma_tower" else Color("#2c2450")
			var light := glow(Color("#7fe4ff")) if cold else HOT if name=="magma_tower" else glow(Color("#ff3fd0"))
			k.tube(Vector3(0,0,0),Vector3(0,0.36,0),1.02,0.86,DARK,8)
			k.tube(Vector3(0,0.36,0),Vector3(0,1.86,0),0.70,0.48,tone,8 if name!="neon_tower" else 4)
			for i in range(3): k.tube(Vector3(0,0.60+i*0.46,0),Vector3(0,0.74+i*0.46,0),0.72-i*0.06,0.71-i*0.06,light,8 if name!="neon_tower" else 4)
			if name=="frost_relay": k.ball(Vector3(0,2.14,0),Vector3.ONE*0.66,light)
			elif cold:
				for i in range(4): k.crystal(Vector3(0,1.8,0),Vector3(cos(TAU*i/4.0)*0.5,2.55,sin(TAU*i/4.0)*0.5),0.18,Color(0.5,0.84,1.0,0.6))
			elif name=="magma_tower":
				k.tube(Vector3(0,1.86,0),Vector3(0,2.20,0),0.60,0.70,tone,8)
				k.tube(Vector3(0,2.18,0),Vector3(0,2.23,0),0.56,0.52,HOT,8)
			else:
				k.box(Vector3(0,2.12,0),Vector3(0.90,0.44,0.90),tone)
				k.box(Vector3(0,2.12,0.46),Vector3(0.62,0.22,0.06),CYAN)
				k.tube(Vector3(0,2.34,0),Vector3(0,2.90,0),0.06,0.02,light,5)
		"vault":
			k.box(Vector3(0,0.56,0),Vector3(1.80,1.02,1.20),Color("#7a4a1c"))
			for i in range(3): k.box(Vector3((i-1)*0.70,0.58,0),Vector3(0.22,1.12,1.30),HAZARD)
			k.tube(Vector3(-0.90,1.06,0),Vector3(0.90,1.06,0),0.62,0.62,Color("#93602a"),12)
			for i in range(3): k.tube(Vector3((i-1)*0.70-0.11,1.06,0),Vector3((i-1)*0.70+0.11,1.06,0),0.67,0.67,HAZARD,12)
			k.box(Vector3(0,0.98,0.66),Vector3(0.36,0.42,0.12),glow(Color("#ffe27a")))
		"core":
			k.crystal(Vector3(0,0.2,0),Vector3(0,1.9,0),0.62,glow(Color("#ffd84a")),6)
		"truck":
			k.box(Vector3(0,0.96,-0.52),Vector3(1.16,1.10,2.00),Color("#c04c2e"),Vector3.ZERO,0.06)
			for i in range(5): k.box(Vector3(0.59,0.96,-1.30+i*0.38),Vector3(0.05,0.90,0.12),Color("#8f3521"))
			k.box(Vector3(0,0.82,1.02),Vector3(1.10,1.02,0.84),HAZARD,Vector3.ZERO,-1.0,0.90)
			k.box(Vector3(0,1.08,1.43),Vector3(0.90,0.36,0.08),CYAN)
			k.both(func(_s): k.box(Vector3(0.38,0.52,1.46),Vector3(0.20,0.14,0.06),glow(Color("#fff3c0"))))
			for z in [-1.1,-0.5,1.0]:
				k.both(func(_s): k.tube(Vector3(0.48,0.28,z),Vector3(0.66,0.28,z),0.28,0.28,COAL,10))
		"vent":
			k.tube(Vector3(0,0,0),Vector3(0,0.10,0),0.62,0.58,DARK,12)
			for i in range(5): k.box(Vector3(0,0.12,-0.36+i*0.18),Vector3(0.92-absf(i-2)*0.16,0.06,0.09),STEEL)
		"grid":
			for x in [-1.0,1.0]:
				for z in [-1.0,1.0]:
					k.box(Vector3(x*0.86,0.30,z*0.86),Vector3(0.16,0.60,0.16),Color("#3a2f66"))
					k.box(Vector3(x*0.86,0.62,z*0.86),Vector3(0.12,0.10,0.12),glow(Color("#ff3fd0")))
		"pad":
			k.tube(Vector3(0,0,0),Vector3(0,0.12,0),1.0,0.92,Color("#2f6b52"),14)
			k.box(Vector3(0,0.15,0),Vector3(0.34,0.08,1.20),glow(Color("#9dffca")))
			k.box(Vector3(0,0.15,0),Vector3(1.20,0.08,0.34),glow(Color("#9dffca")))
		"drone":
			k.box(Vector3.ZERO,Vector3(0.9,0.5,0.9),Color("#dfe8ec"))
			k.box(Vector3(0,0,0.46),Vector3(0.42,0.22,0.08),glow(Color("#7dffb0")))
			k.both(func(_s): k.tube(Vector3(0.62,0.12,0),Vector3(0.62,0.20,0),0.44,0.44,DARK,10))
