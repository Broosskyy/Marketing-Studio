extends SceneTree
var failed=false
var game
var player

func _initialize():
	run.call_deferred()

func check(ok,msg):
	print("PASS " if ok else "FAIL ",msg)
	if not ok: failed=true

func ticks(n):
	for i in n: await physics_frame

func press(action,n=2):
	Input.action_press(action)
	await ticks(n)
	Input.action_release(action)
	await ticks(2)

func run():
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	player=game.hero
	check(paused and game.hud.mode=="start","Menu pauses simulation")
	game.hud.choose(1)
	await ticks(15)
	check(game.safe() and game.drones.size()==12,"Safe settlement and population")
	var nav=player.get_world_3d().navigation_map
	var path=NavigationServer3D.map_get_path(nav,Vector3(0,0,-10),Vector3(40,0,-30),true)
	check(path.size()>=2,"Connected road navigation")
	var item=game.drops.keys()[0]
	player.position=item.position
	await press("use")
	check(game.bag.size()==1,"Pick up")
	player.position=game.EXIT
	await press("use",45)
	check(game.stash.is_empty() and game.extract==0,"Interrupted extraction")
	await press("use",103)
	check(game.stash.size()==1 and game.runs==1 and game.bag.is_empty(),"Secured item and restarted")
	await ticks(10)
	player.position=game.drops.keys()[1].position
	await press("use")
	game.defeat()
	await ticks(6)
	check(game.stash.size()==1 and game.bag.is_empty() and game.safe(),"Loss preserves stash")
	player.position=game.SHOP-Vector3.RIGHT
	await press("use")
	check(game.hud.mode=="shop","Merchant")
	game.hud.choose(1)
	check(game.credits==14 and game.stash.is_empty(),"Sale")
	game.hud.open("play")
	player.position=game.CORE+Vector3.BACK*1.1
	await ticks(8)
	await press("use")
	check(player.carrying==game.heavy,"Carry rigid core")
	player.rig.rotation.y=PI
	Input.action_press("down")
	await ticks(56)
	Input.action_release("down")
	check(game.heavy.position.z> -30 and player.carrying==game.heavy,"Physical transport")
	await press("throw")
	check(player.carrying==null and game.heavy.gravity_scale==1,"Release")
	player.position=game.EXIT
	player.velocity=Vector3.ZERO
	game.heavy.position=game.EXIT+Vector3.UP*.48+Vector3.BACK
	await ticks(8)
	await press("use")
	await press("use",110)
	check(10 in game.stash,"Core extraction")
	player.position=Vector3(0,.1,-18.5)
	await ticks(12)
	await press("focus")
	check(is_instance_valid(player.target),"Target lock")
	var count=game.drones.size()
	await press("pulse")
	check(game.pulse>7 and game.drones[0].hp==37,"EMP damage")
	player.health=31
	await press("repair")
	check(player.health==76,"Repair")
	await press("weapon")
	player.position=game.drones[0].position+Vector3.BACK*1.35
	player.rig.rotation.y=0
	game.attack()
	await ticks(4)
	check(game.drones.size()==count-1,"Melee kill")
	await press("weapon")
	player.position=Vector3(0,.05,-23)
	var bot=game.drones[0]
	player.target=bot
	await ticks(60)
	game.attack()
	check(bot.hp<45,"Ranged hit")
	for i in 4: game.world.profile(i)
	check(game.world.env.ssr_enabled,"Ultra reflections")
	quit(1 if failed else 0)
