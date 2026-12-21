extends SceneTree

func _initialize():
	verify.call_deferred()

func verify():
	var game = load("res://main.tscn").instantiate()
	game.args = PackedStringArray(["--touch","--play"])
	root.add_child(game)
	var touch = game.hud.touch
	touch.buttons = {"map":Vector2(812,192), "use":Vector2(735,450)}
	var press = InputEventScreenTouch.new()
	press.index = 1
	press.pressed = true
	press.position = touch.buttons.map
	touch._input(press)
	if game.hud.mode != "map":
		printerr("FAIL Touch opens map")
		quit(1)
		return
	print("PASS Touch opens map")
	game.hud.open("play")
	press.position = touch.buttons.use
	touch._input(press)
	if not Input.is_action_pressed("use"):
		printerr("FAIL Touch holds interaction")
		quit(1)
		return
	press.pressed = false
	touch._input(press)
	if Input.is_action_pressed("use"):
		printerr("FAIL Touch releases interaction")
		quit(1)
		return
	print("PASS Touch holds and releases interaction")
	touch.update_movement(Vector2(50,-49))
	if not Input.is_action_pressed("right") or not Input.is_action_pressed("up"):
		printerr("FAIL Touch diagonal movement")
		quit(1)
		return
	touch.mode_changed()
	if Input.is_action_pressed("right") or Input.is_action_pressed("up"):
		printerr("FAIL Touch clears movement")
		quit(1)
		return
	print("PASS Touch diagonal movement and reset")
	quit()
