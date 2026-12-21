extends SceneTree
func _initialize():
	run.call_deferred()
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	game.hud.open("play")
	var player=game.hero
	for i in 12: await physics_frame
	# Walk from spawn, clear threats with lock and the actual rifle, then carry
	# the core the full distance, without moving any objects via teleport.
	for i in 1250:
		await physics_frame
		var goal=game.heavy.position-player.position
		goal.y=0
		if goal.length()<1.28: break
		if not is_instance_valid(player.target):
			Input.action_release("focus")
			if i%10==0: Input.action_press("focus")
			player.yaw=0
			Input.action_press("up")
		else:
			Input.action_release("up")
			if game.shot<=0: game.attack()
	Input.action_release("up")
	Input.action_release("focus")
	Input.action_press("use")
	for i in 3: await physics_frame
	Input.action_release("use")
	player.target=null
	player.yaw=0
	Input.action_press("down")
	for i in 850:
		await physics_frame
		if player.position.z>5.3 or not player.carrying: break
	Input.action_release("down")
	if player.position.z>4 and player.carrying:
		Input.action_press("right" if player.position.x< -2 else "left")
		for i in 50:
			await physics_frame
			if player.position.distance_to(game.EXIT)<1.2: break
		Input.action_release("left")
		Input.action_release("right")
		Input.action_press("use")
		for i in 112: await physics_frame
	print("PASS Full core run" if 10 in game.stash else "FAIL Full core run")
	quit(0 if 10 in game.stash else 1)
