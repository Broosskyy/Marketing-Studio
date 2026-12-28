extends RefCounted
# Fighters, guns and cars of the block city, built from simple solids. No figure of another game is copied.
const Kit := preload("res://ui/mesh_kit.gd")
const DARK := Color("#535b65")
const STEEL := Color("#7b8590")
const SUIT := Color("#626d7a")
const RUBBER := Color("#15171a")
const TRIM := Color("#d9a441")
const PAINTS := ["#3f7fd0","#c4422f","#5b8a5e","#b98640","#7a5f9c","#b9bdc2","#4b918c","#9c5670"]
const Progress := preload("res://core/progress.gd")
const CAR_PAINTS := ["#a92b26","#e0e2e4","#274a80","#d7a12a","#2c2f33","#4d7f5a"]
static var store := {}

static func _keep(key: String, draw: Callable) -> Mesh:
	if not store.has(key):
		var kit := Kit.new()
		draw.call(kit)
		store[key] = kit.mesh()
	return store[key]

# Size of a fighter: 1.78 m. Joints: hips 0.92, knee 0.48, shoulder 1.40, elbow 1.12.
static func part(name: String, paint: int, seen: bool) -> Mesh:
	# From 8 on: the looks of the player.
	var tone := Color(PAINTS[paint]) if paint<PAINTS.size() else Color(Progress.LOOKS[paint-PAINTS.size()].paint)
	var light := Color(Color("#5ee6ff") if seen else Color("#ff5a3c"),0.0)
	return _keep("%s%d%s" % [name,paint,seen],_draw_part.bind(name,tone,light))

static func _draw_part(k: Kit, name: String, tone: Color, light: Color) -> void:
	match name:
		"body":
			# Hips, belly and chest; origin at the hips. Dark suit, painted armour plates on it.
			k.box(Vector3(0,0.02,0),Vector3(0.28,0.16,0.19),SUIT,Vector3.ZERO,0.03)
			k.box(Vector3(0,0.09,0),Vector3(0.31,0.05,0.22),Color("#6a5638"),Vector3.ZERO,0.0)
			k.box(Vector3(0,0.09,-0.115),Vector3(0.07,0.05,0.02),STEEL)
			for i in 3: k.box(Vector3(0,0.145+i*0.045,0),Vector3(0.235+i*0.02,0.038,0.165+i*0.01),SUIT.lightened(0.06*i),Vector3.ZERO,0.0)
			k.box(Vector3(0,0.375,0),Vector3(0.37,0.27,0.22),SUIT,Vector3.ZERO,0.04,1.10)
			for s in [-1.0,1.0]:
				k.box(Vector3(0.088*s,0.405,-0.115),Vector3(0.165,0.18,0.06),tone,Vector3(0.10,-0.16*s,0),0.022,1.08)
				k.box(Vector3(0.075*s,0.275,-0.105),Vector3(0.115,0.06,0.05),tone.darkened(0.25),Vector3.ZERO,0.0)
				k.box(Vector3(0.088*s,0.500,-0.128),Vector3(0.150,0.018,0.035),TRIM,Vector3(0.10,-0.16*s,0),0.0)
				k.box(Vector3(0.165*s,0.36,0.0),Vector3(0.060,0.20,0.19),tone.darkened(0.30),Vector3(0,0,-0.12*s),0.016)
				k.box(Vector3(0.155*s,0.495,0.0),Vector3(0.12,0.05,0.21),tone.darkened(0.15),Vector3(0,0,-0.24*s),0.016)
				# Holsters and pouches on the belt, jets on the back.
				k.box(Vector3(0.155*s,0.01,-0.02),Vector3(0.05,0.13,0.11),Color("#6a5638"),Vector3(0,0,0.10*s),0.0)
				k.tube(Vector3(0.105*s,0.46,0.205),Vector3(0.105*s,0.25,0.205),0.058,0.058,tone.darkened(0.10),12)
				k.ball(Vector3(0.105*s,0.46,0.205),Vector3(0.116,0.09,0.116),tone.darkened(0.10))
				k.tube(Vector3(0.105*s,0.25,0.205),Vector3(0.105*s,0.185,0.205),0.040,0.056,STEEL,12)
				k.tube(Vector3(0.105*s,0.186,0.205),Vector3(0.105*s,0.180,0.205),0.045,0.045,light,10)
			k.box(Vector3(0,0.37,0.155),Vector3(0.25,0.24,0.10),SUIT.lightened(0.10),Vector3.ZERO,0.022)
			k.box(Vector3(0,0.42,0.212),Vector3(0.055,0.11,0.02),light,Vector3.ZERO,0.0)
			k.ball(Vector3(0,0.36,-0.142),Vector3(0.05,0.05,0.025),light)
			k.tube(Vector3(0,0.49,0),Vector3(0,0.60,0),0.066,0.055,SUIT,10)
		"head":
			# Origin at the neck. Helmet with a wide visor, a crest and ear pieces.
			k.ball(Vector3(0,0.145,0.012),Vector3(0.235,0.265,0.265),tone,Vector3.ZERO,16,10)
			k.box(Vector3(0,0.045,-0.045),Vector3(0.155,0.10,0.17),SUIT,Vector3.ZERO,0.03)
			k.box(Vector3(0,0.055,-0.118),Vector3(0.10,0.065,0.05),STEEL,Vector3.ZERO,0.0)
			k.box(Vector3(0,0.150,-0.098),Vector3(0.205,0.082,0.085),RUBBER,Vector3.ZERO,0.026)
			k.box(Vector3(0,0.152,-0.128),Vector3(0.165,0.040,0.040),light,Vector3.ZERO,0.0)
			k.box(Vector3(0,0.265,0.02),Vector3(0.055,0.035,0.20),tone.darkened(0.35),Vector3.ZERO,0.0)
			k.box(Vector3(0,0.12,0.135),Vector3(0.12,0.10,0.04),tone.darkened(0.35),Vector3.ZERO,0.0)
			for s in [-1.0,1.0]:
				k.tube(Vector3(0.108*s,0.14,0.02),Vector3(0.135*s,0.14,0.02),0.052,0.042,STEEL,12)
				k.tube(Vector3(0.134*s,0.14,0.02),Vector3(0.139*s,0.14,0.02),0.024,0.024,light,8)
			k.tube(Vector3(0.125,0.17,0.05),Vector3(0.135,0.36,0.08),0.0,0.004,STEEL,6)
		"arm":
			k.ball(Vector3(0,-0.01,0),Vector3(0.135,0.135,0.135),SUIT,Vector3.ZERO,10,6)
			# Shoulder: a round cap with a rim, one plate under it.
			k.ball(Vector3(0,0.012,0),Vector3(0.205,0.170,0.225),tone,Vector3.ZERO,12,7)
			k.tube(Vector3(0,-0.030,0),Vector3(0,-0.048,0),0.104,0.100,TRIM,14)
			k.box(Vector3(0,-0.075,0),Vector3(0.135,0.060,0.150),tone.darkened(0.28),Vector3.ZERO,0.022,1.10)
			k.tube(Vector3(0,-0.05,0),Vector3(0,-0.27,0),0.060,0.048,SUIT,10)
			k.box(Vector3(0,-0.16,0),Vector3(0.105,0.10,0.11),tone.darkened(0.10),Vector3.ZERO,0.022)
		"hand":
			# Forearm; the hand sits at -0.31.
			k.ball(Vector3.ZERO,Vector3(0.092,0.092,0.092),STEEL)
			k.tube(Vector3(0,-0.02,0),Vector3(0,-0.25,0),0.040,0.036,SUIT,8)
			k.box(Vector3(0,-0.135,0),Vector3(0.112,0.18,0.122),tone,Vector3.ZERO,0.028,0.84)
			k.box(Vector3(0,-0.13,-0.062),Vector3(0.040,0.13,0.018),TRIM,Vector3.ZERO,0.0)
			k.box(Vector3(0,-0.225,0),Vector3(0.080,0.020,0.088),light,Vector3.ZERO,0.0)
			k.box(Vector3(0,-0.285,-0.004),Vector3(0.078,0.080,0.088),SUIT,Vector3.ZERO,0.024)
			for i in 3: k.box(Vector3(0,-0.315,-0.030+i*0.028),Vector3(0.070,0.045,0.024),RUBBER,Vector3.ZERO,0.0)
		"thigh":
			k.ball(Vector3.ZERO,Vector3(0.150,0.150,0.165),SUIT)
			k.tube(Vector3(0,-0.02,0),Vector3(0,-0.42,0),0.098,0.066,SUIT,12)
			k.box(Vector3(0,-0.17,-0.040),Vector3(0.158,0.25,0.130),tone,Vector3.ZERO,0.034,1.14)
			k.box(Vector3(0,-0.17,-0.108),Vector3(0.030,0.19,0.014),TRIM,Vector3.ZERO,0.0)
			k.box(Vector3(0,-0.315,0.0),Vector3(0.156,0.028,0.160),Color("#6a5638"),Vector3.ZERO,0.0)
		"shin":
			# Lower leg; the sole lies at -0.48.
			k.box(Vector3(0,0.005,-0.052),Vector3(0.132,0.135,0.088),tone.darkened(0.22),Vector3.ZERO,0.026)
			k.tube(Vector3(0,0,0),Vector3(0,-0.38,0),0.066,0.054,SUIT,10)
			k.box(Vector3(0,-0.205,-0.004),Vector3(0.140,0.29,0.160),tone,Vector3.ZERO,0.036,1.16)
			k.box(Vector3(0,-0.350,-0.004),Vector3(0.150,0.024,0.170),TRIM,Vector3.ZERO,0.0)
			k.box(Vector3(0,-0.20,-0.092),Vector3(0.036,0.18,0.012),light,Vector3.ZERO,0.0)
			k.box(Vector3(0,-0.405,-0.035),Vector3(0.140,0.095,0.265),SUIT,Vector3.ZERO,0.030)
			k.box(Vector3(0,-0.463,-0.038),Vector3(0.152,0.034,0.290),RUBBER,Vector3.ZERO,0.0)

# Origin at the grip, the muzzle points to -z.
static func gun(kind: int) -> Mesh:
	return _keep("gun%d" % kind,_draw_gun.bind(kind))

static func _draw_gun(k: Kit, kind: int) -> void:
	match kind:
		1:
			k.box(Vector3(0,0.055,-0.07),Vector3(0.036,0.05,0.23),Color("#3b424c"))
			k.box(Vector3(0,-0.02,0.01),Vector3(0.034,0.13,0.05),DARK,Vector3(0.2,0,0))
			k.tube(Vector3(0,0.06,-0.18),Vector3(0,0.06,-0.21),0.012,0.012,RUBBER)
		2:
			k.box(Vector3(0,0.05,-0.06),Vector3(0.05,0.085,0.34),Color("#4a5562"))
			k.box(Vector3(0,0.045,-0.34),Vector3(0.045,0.055,0.24),Color("#2d333b"))
			k.tube(Vector3(0,0.05,-0.44),Vector3(0,0.05,-0.62),0.014,0.014,STEEL)
			k.box(Vector3(0,-0.075,-0.13),Vector3(0.034,0.17,0.07),Color("#b7862c"),Vector3(-0.18,0,0))
			k.box(Vector3(0,-0.035,0.02),Vector3(0.034,0.11,0.045),DARK,Vector3(0.25,0,0))
			k.box(Vector3(0,0.03,0.20),Vector3(0.04,0.10,0.20),Color("#2d333b"))
			k.box(Vector3(0,0.12,-0.08),Vector3(0.03,0.045,0.12),DARK)
			k.ball(Vector3(0,0.12,-0.145),Vector3(0.02,0.02,0.01),Color(0.3,0.9,1.0,0.0))
		3:
			k.box(Vector3(0,0.05,-0.03),Vector3(0.055,0.09,0.28),Color("#5a3b28"))
			k.tube(Vector3(0,0.075,-0.14),Vector3(0,0.075,-0.66),0.019,0.019,STEEL)
			k.tube(Vector3(0,0.035,-0.14),Vector3(0,0.035,-0.58),0.016,0.016,DARK)
			k.box(Vector3(0,0.03,-0.36),Vector3(0.055,0.055,0.16),Color("#7a5236"))
			k.box(Vector3(0,0.0,0.20),Vector3(0.045,0.11,0.24),Color("#7a5236"),Vector3(0.15,0,0))
		4:
			k.tube(Vector3(0,0.12,0.42),Vector3(0,0.12,-0.62),0.075,0.075,Color("#4d5b3c"),12)
			k.tube(Vector3(0,0.12,-0.62),Vector3(0,0.12,-0.72),0.075,0.10,DARK,12)
			k.tube(Vector3(0,0.12,0.42),Vector3(0,0.12,0.52),0.075,0.095,DARK,12)
			k.box(Vector3(0,0.0,0.02),Vector3(0.036,0.14,0.05),DARK)
			k.box(Vector3(-0.09,0.17,-0.12),Vector3(0.05,0.07,0.14),Color("#2d333b"))
			k.tube(Vector3(0,0.12,-0.66),Vector3(0,0.12,-0.80),0.05,0.0,Color("#c2402f"),10)

# 1.9 x 1.5 x 4.3 m, nose to -z, origin on the road.
static func car(tone_number: int, wreck: bool) -> Mesh:
	return _keep("car%d%s" % [tone_number,wreck],func(k: Kit) -> void:
		var tone := Color("#2a2826") if wreck else Color(CAR_PAINTS[tone_number])
		var pane := Color("#0c0d0e") if wreck else Color("#18222c")
		k.box(Vector3(0,0.56,0),Vector3(1.80,0.44,4.2),tone,Vector3.ZERO,0.10)
		k.box(Vector3(0,0.80,-1.38),Vector3(1.64,0.12,1.35),tone.lightened(0.05),Vector3(0.05,0,0),0.05)
		k.box(Vector3(0,0.80,1.62),Vector3(1.64,0.14,0.90),tone.lightened(0.05),Vector3.ZERO,0.05)
		k.box(Vector3(0,1.06,0.22),Vector3(1.58,0.56,2.15),pane,Vector3.ZERO,0.05,0.80)
		k.box(Vector3(0,1.345,0.22),Vector3(1.28,0.06,1.62),tone,Vector3.ZERO,0.025)
		for z in [-0.72,0.25,1.14]:
			k.both(func(_s: float) -> void: k.box(Vector3(0.71,1.06,z),Vector3(0.07,0.58,0.10),tone,Vector3(0,0,0.27)))
		k.box(Vector3(0,0.40,-2.10),Vector3(1.74,0.22,0.16),DARK)
		k.box(Vector3(0,0.40,2.10),Vector3(1.74,0.22,0.16),DARK)
		k.box(Vector3(0,0.62,-2.10),Vector3(0.80,0.14,0.06),RUBBER)
		k.box(Vector3(0,0.46,-2.19),Vector3(0.42,0.10,0.02),Color("#d8dade"))
		k.both(func(_s: float) -> void:
			k.box(Vector3(0.66,0.64,-2.09),Vector3(0.36,0.13,0.07),Color("#3a3a3a") if wreck else Color(1.0,0.97,0.86,0.25))
			k.box(Vector3(0.68,0.66,2.09),Vector3(0.32,0.13,0.07),Color("#2a1512") if wreck else Color(0.95,0.10,0.08,0.45))
			k.box(Vector3(0.99,0.95,-0.62),Vector3(0.16,0.12,0.09),tone)
			for z in [-1.32,1.32]:
				k.tube(Vector3(0.68,0.34,z),Vector3(0.93,0.34,z),0.35,0.35,RUBBER,16)
				k.tube(Vector3(0.90,0.34,z),Vector3(0.945,0.34,z),0.22,0.19,STEEL,10)
				k.tube(Vector3(0.94,0.34,z),Vector3(0.96,0.34,z),0.07,0.06,DARK,8)))

static func chest() -> Mesh:
	return _keep("chest",func(k: Kit) -> void:
		k.box(Vector3(0,0.24,0),Vector3(0.90,0.46,0.56),Color("#3a4a3a"))
		k.box(Vector3(0,0.52,0),Vector3(0.94,0.14,0.60),Color("#4c614a"))
		k.box(Vector3(0,0.42,-0.29),Vector3(0.16,0.16,0.05),Color(1.0,0.80,0.30,0.1))
		k.both(func(_s: float) -> void: k.box(Vector3(0.33,0.30,0),Vector3(0.07,0.60,0.62),STEEL)))

static func pack() -> Mesh:
	return _keep("pack",func(k: Kit) -> void:
		k.box(Vector3(0,0.16,0),Vector3(0.40,0.26,0.26),Color("#5a5138"))
		k.box(Vector3(0,0.17,0),Vector3(0.42,0.06,0.28),Color(1.0,0.80,0.30,0.2)))

static func rocket() -> Mesh:
	return _keep("rocket",func(k: Kit) -> void:
		k.tube(Vector3(0,0,0.25),Vector3(0,0,-0.18),0.06,0.06,Color("#4d5b3c"),10)
		k.tube(Vector3(0,0,-0.18),Vector3(0,0,-0.36),0.06,0.0,Color("#c2402f"),10)
		k.box(Vector3(0,0,0.20),Vector3(0.24,0.015,0.12),DARK)
		k.box(Vector3(0,0,0.20),Vector3(0.015,0.24,0.12),DARK))
