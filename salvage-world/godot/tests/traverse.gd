extends SceneTree
var failed=false
func check(ok,msg):
	print("PASS " if ok else "FAIL ",msg)
	if not ok: failed=true

func ticks(n):
	for i in n: await physics_frame

func _initialize():
	send.call_deferred()

func send():
	var scene=load("res://main.tscn").instantiate()
	root.add_child(scene)
	var hero=scene.get_node("Scout")
	scene.hud.open("play")
	await ticks(20)
	check(hero.is_on_floor(),"Spawn on road")
	Input.action_press("up")
	await ticks(60)
	check(hero.position.z<7.5,"Camera relative walk")
	Input.action_press("sprint")
	await ticks(32)
	check(hero.velocity.length()>8,"Sprint")
	Input.action_press("jump")
	await ticks(13)
	check(hero.position.y>1,"Jump")
	Input.action_release("jump")
	Input.action_release("sprint")
	Input.action_release("up")
	await ticks(60)
	check(hero.is_on_floor(),"Land")
	hero.position=Vector3(2,.03,-5.7)
	await ticks(6)
	Input.action_press("up")
	Input.action_press("jump")
	await ticks(10)
	check(hero.mantling>0,"Mantle detected")
	Input.action_release("jump")
	Input.action_release("up")
	await ticks(21)
	print("Vault ",hero.position)
	check(hero.position.y>.9,"Mantle completed")
	hero.position=Vector3(-10,.04,12)
	hero.yaw=-PI/2
	hero.zoom=10
	await ticks(36)
	check(hero.position.distance_to(hero.cam.global_position)<5,"Depot camera collision")
	quit(1 if failed else 0)
