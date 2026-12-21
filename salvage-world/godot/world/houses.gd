extends RefCounted

const Kit = preload("kit.gd")
const U = Vector3.UP
const STONE = Color("a99b97")
const TIMBER = Color("523d3e")
const PLASTER = Color("f5e1b5")
const SHADE = Color("544957")
const GLASS = Color("8ba69f")
const LINEN = Color("ede0bf")

var world
var pigment := ShaderMaterial.new()

func _init(parent):
	world = parent
	pigment.shader = preload("pigment.gdshader")

func cottage(position: Vector3, yaw: float, style: int, title: String):
	var kit = Kit.new()
	var frame = Transform3D(Basis(U, yaw), position)
	var width = [9.4,8.0,10.2][style]
	var height = [3.18,4.4,3.8][style]
	var roof = [Color("ad5347"), Color("685a79"), Color("966947")][style]
	var depth = 6.9
	var half = width * .5
	var front = depth * .5
	var wall_parts = [
		[Vector3(0,height*.5,-front), Vector3(width,height,.32)],
		[Vector3(0,height-.15,front), Vector3(width,.42,.34)],
	]
	kit.box(Vector3(0,.035,0), Vector3(width,.08,depth), SHADE.lightened(.23))
	for side in [-1,1]:
		var pier_width = half - 1.06
		wall_parts.append([Vector3(side*(half+1.06)*.5,height*.5,front), Vector3(pier_width,height,.35)])
		wall_parts.append([Vector3(side*half,height*.5,0), Vector3(.35,height,depth)])
		var timber_line = side*(half-.13)
		for edge in [-1,1]:
			kit.box(Vector3(timber_line,height*.5,front*edge),Vector3(.32,height+.18,.42),TIMBER)
		kit.box(Vector3(side*1.12,1.52,front+.18),Vector3(.24,3.04,.24),TIMBER)
		arch_window(kit, Vector3(side*(half+1.15)*.5,1.58,front+.21))
		for row in 3:
			for tile in range(7):
				var z = -.47 + tile * 1.08 - front
				var brick = STONE.lightened(world.rng.randf_range(-.12,.13))
				kit.box(Vector3(side*(half+.07),.16+row*.32,z+float(row%2)*.23),Vector3(.29,.29,.97),brick)
		kit.box(Vector3(side*1.66,.47,-2.14), Vector3(1.25,.84,.62),TIMBER)
		kit.box(Vector3(side*1.66,.94,-2.14), Vector3(1.38,.14,.76),STONE)
		for j in 3:
			kit.sculpt(Vector3(side*1.66+j*.29-.28,1.11,-2.15),Vector3(.13,.22,.14),roof,8,5)
	for part in wall_parts:
		kit.box(part[0],part[1],PLASTER)
		world.wall(frame*part[0],part[1],yaw)
	var peak = height + 2.25 + float(style)*.24
	for end in [-1,1]:
		var z = end*front
		kit.tri(Vector3(-half,height,z), Vector3(half,height,z), Vector3(0,peak,z), PLASTER)
		kit.tri(Vector3(half,height,z), Vector3(-half,height,z), Vector3(0,peak,z), PLASTER)
		kit.box(Vector3(0,height+.74,z+end*.13),Vector3(.23,1.55,.18),TIMBER)
	for side in [-1,1]:
		# Swept eaves, overlapping shingles and visible rafters.
		for row in 9:
			var a = float(row)/9.
			var b = float(row+1)/9.
			var x0 = (half+.63)*a
			var x1 = (half+.63)*b
			var y0 = lerpf(peak,height-.24,pow(a,.79))
			var y1 = lerpf(peak,height-.24,pow(b,.79))
			for col in 13:
				var z = -front-.69 + col*.652
				var hue = roof.lightened(world.rng.randf_range(-.12,.15))
				var low = Vector3(x0*side,y0,z)
				var high = Vector3(x1*side,y1,z)
				if side>0:
					kit.quad(low,low+Vector3.BACK*.645,high+Vector3.BACK*.645,high,hue)
				else:
					kit.quad(low,high,high+Vector3.BACK*.645,low+Vector3.BACK*.645,hue)
				kit.beam(high,high+Vector3.BACK*.642,.031,hue.darkened(.23),.031,4)
			for z in [-front-.73,front+.73]:
				kit.beam(Vector3(x0*side,y0-.04,z),Vector3(x1*side,y1-.04,z),.106,TIMBER,.106,4)
		kit.beam(Vector3(side*.98,height-.26,front+.19),Vector3(side*1.98,height-.26,front+.19),.08,TIMBER)
		lantern(kit,Vector3(side*1.64,height-.73,front+.44))
	kit.beam(Vector3(0,peak+.05,-front-.74),Vector3(0,peak+.05,front+.74),.15,roof.darkened(.32),.15,10)
	kit.box(Vector3(-half*.61,height+1.68,-1.47),Vector3(.76,2.52,.68),STONE)
	kit.box(Vector3(-half*.61,height+2.94,-1.47),Vector3(.93,.22,.83),TIMBER)
	if not title.is_empty():
		kit.box(Vector3(0,height-.35,front+.36),Vector3(2.68,.51,.14),TIMBER)
		world.sign3d(title,frame*Vector3(0,height-.34,front+.44),yaw,.0038)
	kit.place(world,position,pigment).rotation.y = yaw

func arch_window(kit, position: Vector3):
	kit.box(position,Vector3(.98,1.18,.13),TIMBER)
	kit.box(position + Vector3.BACK*.079,Vector3(.75,.95,.04),GLASS)
	kit.beam(position+U*.52,position+U*.53,.49,TIMBER,.49,18)
	kit.beam(position+U*.52+Vector3.BACK*.02,position+U*.53+Vector3.BACK*.02,.38,GLASS,.38,18)
	# Fanlight and divided panels.
	for offset in [-.27,0.0,.27]:
		kit.box(position + Vector3(offset,0,.112),Vector3(.052,1.02,.08),TIMBER)
	for offset in [-.24,.19]:
		kit.box(position + Vector3(0,offset,.12),Vector3(.86,.06,.12),TIMBER)
	kit.box(position + Vector3(0,-.59,.18),Vector3(1.20,.14,.33),STONE)

func lantern(kit, position: Vector3):
	kit.sculpt(position,Vector3(.16,.24,.14),Color("ffcc75"),10,6)
	kit.beam(position-U*.27,position-U*.19,.16,TIMBER)
	kit.beam(position+U*.17,position+U*.29,.20,TIMBER,.08)
	for i in 4:
		var offset = Vector3.RIGHT.rotated(U,(i+.5)*TAU/4)*.17
		kit.beam(position+offset-U*.18,position+offset+U*.17,.018,TIMBER)
