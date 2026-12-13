extends SceneTree

var failures := 0

func check(condition: bool, label: String) -> void:
	if condition:
		print("PASS: " + label)
	else:
		push_error("FAIL: " + label)
		failures += 1

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.set_process(false)
	game.sound_enabled = false
	game.data = game.Store.defaults()
	game._new_board()
	game._refresh()
	check(game.remaining == 20 and game.icons.size() == 14, "initial board and artwork")
	check(game._weapon_tier() == 0, "starting weapon")
	game.data.coins = 100000
	game.data.power = 2
	var cost: int = game._power_cost()
	game._upgrade_power()
	check(game.data.power == 3 and game._weapon_tier() == 1 and game.data.coins == 100000 - cost, "weapon unlock and purchase cost")
	game.data.power = 20
	game.data.broken = 24
	var coins: int = game.data.coins
	game._hit(0, false)
	check(game.data.broken >= 25 and game.data.coins >= coins + 125, "earned milestone bonus")
	check(game.charge == 1, "manual charge")
	game.charge = 12
	game._mega_blast()
	check(game.charge == 0 and game.data.stage == 2, "mega blast clears board")
	check(game.remaining == 20 and game.hp[0] > 0, "next board reset")
	var old_hp: int = game.hp[0]
	game._hit(0, true)
	check(game.charge == 0 and game.hp[0] < old_hp, "automatic attack does not charge blast")
	game.data.coins = 0
	var old_power: int = game.data.power
	game._upgrade_power()
	check(game.data.power == old_power, "unaffordable upgrade rejected")
	game._toggle_effects(false)
	check(not game.fx.enabled and not game.data.effects, "effects setting")
	check(game.fx.particles.size() <= 240 and game.fx.rings.size() <= 8, "bounded effects")
	game.dirty = false
	game.free()
	print("Gameplay checks complete: %d failures" % failures)
	quit(0 if failures == 0 else 1)
