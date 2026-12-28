extends SubViewport
# The player's figure on a small stage: one light, slow turn, a street stone under it.
const Models = preload("res://ui/city_models.gd")
const Kit = preload("res://ui/mesh_kit.gd")
const JOINTS := [["body","hips",Vector3.ZERO],["head","body",Vector3(0,0.57,0)],
	["arm_l","body",Vector3(-0.275,0.47,0)],["hand_l","arm_l",Vector3(0,-0.28,0)],["arm_r","body",Vector3(0.275,0.47,0)],["hand_r","arm_r",Vector3(0,-0.28,0)],
	["thigh_l","hips",Vector3(-0.10,-0.02,0)],["shin_l","thigh_l",Vector3(0,-0.43,0)],["thigh_r","hips",Vector3(0.10,-0.02,0)],["shin_r","thigh_r",Vector3(0,-0.43,0)]]
var eye := Camera3D.new()
var root := Node3D.new()
var parts := {}
var scarf := MeshInstance3D.new()
var clock := 0.0

func _init() -> void:
	own_world_3d = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	size = Vector2i(900,640)

func _ready() -> void:
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#1b2b48")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#8fa8d0")
	air.ambient_light_energy = 1.1
	var world := WorldEnvironment.new()
	world.environment = air
	add_child(world)
	for lamp in [[Vector3(-34,205,0),Color("#fff0d8"),2.2],[Vector3(-10,120,0),Color("#6fb6ff"),1.6]]:
		var light := DirectionalLight3D.new()
		light.rotation_degrees = lamp[0]
		light.light_color = lamp[1]
		light.light_energy = lamp[2]
		add_child(light)
	add_child(eye)
	eye.fov = 34
	add_child(root)
	var kit := Kit.new()
	kit.tube(Vector3(0,-0.10,0),Vector3(0,0,0),0.95,0.88,Color("#3a4a66"),28)
	kit.tube(Vector3(0,-0.012,0),Vector3(0,0.004,0),0.80,0.80,Color("#e6bc69"),28)
	kit.tube(Vector3(0,-0.012,0),Vector3(0,0.010,0),0.76,0.76,Color("#26344e"),28)
	root.add_child(_mesh(kit.mesh()))
	var hips := Node3D.new()
	hips.position.y = 0.92
	root.add_child(hips)
	parts["hips"] = hips
	for joint in JOINTS:
		var node := _mesh(null)
		node.position = joint[2]
		parts[joint[1]].add_child(node)
		parts[joint[0]] = node
	parts.body.add_child(scarf)
	parts.arm_l.rotation = Vector3(0.15,0,-0.22)
	parts.arm_r.rotation = Vector3(0.15,0,0.22)
	parts.hand_l.rotation.x = 0.55
	parts.hand_r.rotation.x = 0.55
	parts.thigh_l.rotation.z = -0.10
	parts.thigh_r.rotation.z = 0.10
	parts.shin_l.rotation.z = 0.06
	parts.shin_r.rotation.z = -0.06

func _mesh(mesh: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = Kit.matte()
	return node

func dress(paint: int, cloth: Color) -> void:
	for joint in JOINTS: parts[joint[0]].mesh = Models.part(joint[0].get_slice("_",0),paint,true)
	var kit := Kit.new()
	kit.tube(Vector3(0,0.505,0),Vector3(0,0.60,0),0.125,0.100,cloth,14)
	for s in [-1.0,1.0]: kit.box(Vector3(0.07*s,0.33,0.275),Vector3(0.095,0.50,0.018),cloth.darkened(0.08),Vector3(-0.10,0,0.07*s),0.0)
	scarf.mesh = kit.mesh()
	scarf.material_override = Kit.matte()

# free: width that no page covers. The figure stands in the middle of it.
func fit(area: Vector2, free: float, wide: bool) -> void:
	var shape := area*minf(1.0,1300.0/maxf(1.0,maxf(area.x,area.y)))
	size = Vector2i(shape.max(Vector2(64,64)))
	var far := 4.1 if wide else 6.4
	var across := tan(deg_to_rad(eye.fov*0.5))*far*area.x/maxf(1.0,area.y)
	eye.position = Vector3(across*(free/maxf(1.0,area.x)-1.0),1.05 if wide else 0.10,-far)
	eye.rotation = Vector3(0,PI,0)

func _process(delta: float) -> void:
	clock += delta
	root.rotation.y = -0.35+sin(clock*0.55)*0.75
	parts.body.scale = Vector3.ONE*(1.0+0.006*sin(clock*2.2))
	parts.head.rotation.y = sin(clock*0.8)*0.25
