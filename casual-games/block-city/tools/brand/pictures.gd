# Raw pictures for tools/brand/render.js, drawn by the game itself. Run under a display:
# xvfb-run -a godot --path . --rendering-driver opengl3 --script res://tools/brand/pictures.gd -- FOLDER
extends SceneTree
const Stage := preload("res://ui/figure_stage.gd")
const Progress := preload("res://core/progress.gd")

func _init() -> void: go.call_deferred()

func keep(view: SubViewport, path: String) -> void:
	for i in 3: await process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png(path)
	print("saved ",path)

func go() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	await figures(folder)
	await city(folder+"/city_wide.png",Vector2i(1920,1080))
	quit()

func figures(folder: String) -> void:
	var stage := Stage.new()
	root.add_child(stage)
	stage.dress(8,Color("#d8432c"))
	stage.set_process(false)
	stage.transparent_bg = true
	stage.root.get_child(0).hide()
	stage.size = Vector2i(1400,1400)
	stage.msaa_3d = Viewport.MSAA_8X
	var p: Dictionary = stage.parts
	# Head, shoulders and one fist towards the viewer.
	stage.root.rotation = Vector3(0,-0.42,0.10)
	p.arm_r.rotation = Vector3(1.62,0.10,0.05)
	p.hand_r.rotation = Vector3(0.12,0,0)
	p.arm_l.rotation = Vector3(-0.75,0,-0.62)
	p.hand_l.rotation = Vector3(1.5,0,0)
	p.head.rotation = Vector3(-0.05,0.30,0)
	stage.eye.fov = 46
	stage.eye.position = Vector3(0.10,1.42,-1.95)
	stage.eye.look_at(Vector3(0.04,1.47,0))
	await keep(stage,folder+"/hero_close.png")
	# The whole figure, flying.
	stage.root.rotation = Vector3(-0.45,-0.75,0.15)
	p.arm_r.rotation = Vector3(2.35,0,0.15)
	p.hand_r.rotation = Vector3(0.10,0,0)
	p.arm_l.rotation = Vector3(-0.6,0,-0.35)
	p.hand_l.rotation = Vector3(0.7,0,0)
	p.thigh_l.rotation = Vector3(-0.35,0,-0.05)
	p.shin_l.rotation = Vector3(-0.5,0,0)
	p.thigh_r.rotation = Vector3(0.75,0,0.05)
	p.shin_r.rotation = Vector3(-1.35,0,0)
	p.head.rotation = Vector3(0.35,0.35,0)
	stage.eye.fov = 34
	stage.eye.position = Vector3(0,0.95,-4.0)
	stage.eye.look_at(Vector3(0,1.05,0))
	await keep(stage,folder+"/hero_fly.png")
	# Ready to fight, once in every colour of the game (website).
	stage.root.rotation = Vector3(0,-0.45,0)
	stage.root.position.y = 0.0
	p.arm_r.rotation = Vector3(0.75,0,0.12)
	p.hand_r.rotation = Vector3(1.25,0,0)
	p.arm_l.rotation = Vector3(0.45,0,-0.18)
	p.hand_l.rotation = Vector3(1.35,0,0)
	p.thigh_l.rotation = Vector3(0.38,0,-0.10)
	p.shin_l.rotation = Vector3(-0.30,0,0)
	p.thigh_r.rotation = Vector3(-0.22,0,0.10)
	p.shin_r.rotation = Vector3(-0.18,0,0)
	p.head.rotation = Vector3(-0.05,0.25,0)
	stage.eye.fov = 32
	stage.eye.position = Vector3(0,1.05,-4.2)
	stage.eye.look_at(Vector3(0,1.0,0))
	for i in Progress.LOOKS.size():
		stage.dress(8+i,Color(Progress.LOOKS[i].scarf))
		await keep(stage,folder+"/look_%s.png" % Progress.LOOKS[i].key)
	stage.queue_free()

# The start picture: high above the street, a beam and an explosion.
func city(path: String, extent: Vector2i) -> void:
	seed(3)
	var fight = load("res://core/city_fight.gd").new()
	fight.start(21)
	var view = load("res://ui/city_3d.gd").new()
	view.own_paint = 8
	root.add_child(view)
	view.size = extent
	view.show_fight(fight)
	while view.blocks.done_part()<1.0:
		view.blocks.work(50,4)
		await process_frame
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	view.detail_wait = 1e9
	var turn := 0.35
	var me = fight.me
	me.pos = Vector3(70,16,70)
	me.flying = true
	me.power = 0
	fight.want.yaw = turn
	fight.want.pitch = -0.18
	me.yaw = turn
	me.pitch = -0.18
	var way: Vector3 = fight.way_of(turn,-0.18)
	var side: Vector3 = fight.right_of(turn)
	for i in range(1,8):
		var man = fight.men[i]
		man.pos = me.pos+way*(14+i*4)+side*(i%3-1)*6
		man.pos.y = fight.world.floor_below(man.pos+Vector3(0,3,0))
		man.yaw = turn+PI
		man.on_ground = true
	for i in 20:
		view.update_picture(0.02,-1)
		await process_frame
	view.take({"kind":"boom","p":me.pos+way*30+side*5.5,"r":3.6,"what":4})
	me.beam = 1.0
	me.beam_end = me.pos+way*30+side*5.5
	for i in 5:
		view.update_picture(0.04,-1)
		await process_frame
	view.eye.rotation.y -= 0.42       # the figure stands in the left half, the page covers the right one
	view.eye.rotation.x -= 0.05
	await keep(view,path)
