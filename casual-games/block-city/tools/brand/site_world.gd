# The city, the figure and the cars of the game as data for the website (site/block-city/world.js):
# godot --headless --path . --script res://tools/brand/site_world.gd -- FILE
extends SceneTree
const Stage := preload("res://ui/figure_stage.gd")
const Models := preload("res://ui/city_models.gd")
const Progress := preload("res://core/progress.gd")
const World := preload("res://core/block_world.gd")
const CITY := 21
var models := {}

func _init() -> void: go.call_deferred()

func go() -> void:
	var world := World.new()
	world.build(CITY)
	var packed := PackedByteArray()
	var i := 0
	while i<world.cells.size():
		var n := 1
		while n<255 and i+n<world.cells.size() and world.cells[i+n]==world.cells[i]: n += 1
		packed.append(n)
		packed.append(world.cells[i])
		i += n
	var stage := Stage.new()
	root.add_child(stage)
	stage.set_process(false)
	await process_frame
	var p: Dictionary = stage.parts
	fight_pose(p)
	for look in [["blue",0],["red",1]]:
		stage.dress(8+look[1],Color(Progress.LOOKS[look[1]].scarf))
		keep("fight_"+look[0],p.hips)
	fly_pose(p)
	stage.dress(8,Color("#d8432c"))
	keep("fly",p.hips)
	for tone in 4:
		var car := MeshInstance3D.new()
		car.mesh = Models.car(tone,false)
		root.add_child(car)
		keep("car%d" % tone,car)
	var cars: Array = []
	for spot in world.parking: cars.append([snappedf(spot[0].x,0.01),spot[0].y,snappedf(spot[0].z,0.01),snappedf(spot[1],0.001)])
	var file := FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	file.store_string("// Written by block-city/tools/brand/site_world.gd, do not edit.\nconst WORLD=%s;\n" % JSON.stringify({"w":World.W,"h":World.H,"d":World.D,"cells":Marshalls.raw_to_base64(packed),"cars":cars,"models":models}))
	file.close()
	quit()

func keep(name: String, top: Node3D) -> void:
	var spots := PackedByteArray()
	var looks := PackedByteArray()
	var corners := PackedByteArray()
	var count := 0
	for node in [top]+top.find_children("*","MeshInstance3D",true,false):
		if not node is MeshInstance3D or node.mesh==null: continue
		var where: Transform3D = node.global_transform
		for s in node.mesh.get_surface_count():
			var a: Array = node.mesh.surface_get_arrays(s)
			var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var ways: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
			var tones: PackedColorArray = a[Mesh.ARRAY_COLOR]
			var order = a[Mesh.ARRAY_INDEX]
			for i in points.size():
				var at := where*points[i]
				var way := (where.basis*ways[i]).normalized()
				for v in [at.x,at.y,at.z]:
					spots.resize(spots.size()+2)
					spots.encode_s16(spots.size()-2,roundi(v*4000.0))
				looks.append_array(PackedByteArray([roundi(way.x*127+127),roundi(way.y*127+127),roundi(way.z*127+127),tones[i].r8,tones[i].g8,tones[i].b8]))
			for i in (points.size() if order==null else order.size()):
				corners.resize(corners.size()+2)
				corners.encode_u16(corners.size()-2,count+(i if order==null else order[i]))
			count += points.size()
	print(name,": ",count," points, ",corners.size()/6," triangles")
	models[name] = {"spots":Marshalls.raw_to_base64(spots),"looks":Marshalls.raw_to_base64(looks),"corners":Marshalls.raw_to_base64(corners)}

func fly_pose(p: Dictionary) -> void:
	p.arm_r.rotation = Vector3(2.35,0,0.15)
	p.hand_r.rotation = Vector3(0.10,0,0)
	p.arm_l.rotation = Vector3(-0.6,0,-0.35)
	p.hand_l.rotation = Vector3(0.7,0,0)
	p.thigh_l.rotation = Vector3(-0.35,0,-0.05)
	p.shin_l.rotation = Vector3(-0.5,0,0)
	p.thigh_r.rotation = Vector3(0.75,0,0.05)
	p.shin_r.rotation = Vector3(-1.35,0,0)
	p.head.rotation = Vector3(0.35,0,0)

func fight_pose(p: Dictionary) -> void:
	p.arm_r.rotation = Vector3(0.75,0,0.12)
	p.hand_r.rotation = Vector3(1.25,0,0)
	p.arm_l.rotation = Vector3(0.45,0,-0.18)
	p.hand_l.rotation = Vector3(1.35,0,0)
	p.thigh_l.rotation = Vector3(0.38,0,-0.10)
	p.shin_l.rotation = Vector3(-0.30,0,0)
	p.thigh_r.rotation = Vector3(-0.22,0,0.10)
	p.shin_r.rotation = Vector3(-0.18,0,0)
