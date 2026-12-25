extends SceneTree
# End-to-end check of the online pages against a LOCAL test server: the real game screens are used by
# pressing their buttons, a second player and the admin talk to the server directly.
#   export DESTROY_ADMIN_PASSWORD=any-long-test-password
#   python3 online/server.py --db /tmp/e2e.sqlite3 --create-admin chef
#   python3 online/server.py --db /tmp/e2e.sqlite3 --port 8791 --test-payments &
#   godot --headless --path . --script res://tools/online_e2e.gd -- --online=http://127.0.0.1:8791
# Uses the real user:// save of this machine: back it up first (CI runs on a fresh machine).
const PASSWORD := "e2e-password-123"
var failures := 0
var game: Node
var view: Control
var base := ""

func check(ok: bool, label: String) -> void:
	print(("PASS: " if ok else "FAIL: ") + label)
	if not ok:
		failures += 1
		print("      status: ", view.status.text if view != null else "")

func _initialize() -> void:
	call_deferred("_run")

# Until the game has no request left (or 10 s).
func _idle() -> void:
	var started := Time.get_ticks_msec()
	var quiet := 0
	while quiet < 3:
		await process_frame
		quiet = quiet + 1 if not game.online_client.busy() and game.online_client.queue.is_empty() else 0
		if Time.get_ticks_msec() - started > 10000:
			check(false, "request finished in time")
			return

func _button(text: String) -> Button:
	for node in view.find_children("*", "Button", true, false):
		if node.is_visible_in_tree() and not node.disabled and node.text.begins_with(text):
			return node
	return null

func _press(text: String) -> void:
	var button := _button(text)
	if button == null:
		check(false, "button “%s” is there" % text)
		return
	button.pressed.emit()
	await _idle()

func _until(test: Callable, seconds: float) -> bool:
	var started := Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < seconds * 1000.0:
		if test.call():
			return true
		await process_frame
	return false

func _server_place(id: int) -> Vector2:
	for player in view.arena_data.get("players", []):
		if int(player.id) == id:
			return Vector2(float(player.x), float(player.y))
	return Vector2.ZERO

func _type(key: String, value: String) -> void:
	if not is_instance_valid(view.fields.get(key)):
		check(false, "field “%s” is there" % key)
		return
	view.fields[key].text = value
	view.fields[key].text_changed.emit(value)

func _shows(text: String) -> bool:
	for node in view.find_children("*", "Control", true, false):
		if (node is Label or node is Button) and node.is_visible_in_tree() and node.text.contains(text):
			return true
	return false

func _tab(id: int) -> void:
	view.tabs[id].pressed.emit()
	await _idle()

# The other player and the admin: plain requests outside the game.
func _call(path: String, body: Variant = null, token: String = "") -> Dictionary:
	var request := HTTPRequest.new()
	root.add_child(request)
	request.request(base + path, PackedStringArray(["Content-Type: application/json", "Authorization: Bearer " + token]), HTTPClient.METHOD_GET if body == null else HTTPClient.METHOD_POST, "" if body == null else JSON.stringify(body))
	var result: Array = await request.request_completed
	request.queue_free()
	var parsed: Variant = JSON.parse_string(result[3].get_string_from_utf8())
	var answer: Dictionary = parsed if parsed is Dictionary else {}
	answer.code = result[1]
	return answer

func _run() -> void:
	var BuildInfo = load("res://core/build_info.gd")
	base = BuildInfo.online_url()
	if base == "":
		print("FAIL: start with -- --online=http://127.0.0.1:PORT")
		quit(1)
		return
	var stamp := Time.get_ticks_usec() % 100000000
	var admin: String = str((await _call("/admin/api/login", {"name": "chef", "password": OS.get_environment("DESTROY_ADMIN_PASSWORD")})).get("token", ""))
	check(admin != "", "admin signs in (create the admin first, see the head of this file)")
	var now := int(Time.get_unix_time_from_system())
	await _call("/admin/api/config", {"changes": {"shop_enabled": true}}, admin)
	await _call("/admin/api/voucher/create", {"code": "E2E%d" % stamp, "title": "E2E-Gutschein", "coins": 2000, "items": ["beam_gold"], "max_uses": 0}, admin)
	await _call("/admin/api/product/save", {"create": true, "id": "e2e_coins_%d" % stamp, "title_de": "E2E Kiste", "title_en": "E2E crate", "pay": "coins", "price": 1500, "items": ["aura_ember"], "scrap": 40, "per_player": 1, "sort": 1, "active": true}, admin)
	await _call("/admin/api/event/save", {"title_de": "E2E Event", "title_en": "E2E event", "text_de": "Test", "text_en": "Test", "starts": now - 60, "ends": now + 3600, "coin_bonus": 50}, admin)

	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.set_process(false)
	var client = game.online_client
	view = game.online_view
	game.data.language = "en"
	TranslationServer.set_locale("en")
	game._open_online()
	await _idle()
	check(client.base == base and _shows("E2E event"), "address from the start option, live event is shown")

	# Account
	var name := "e2e_%d" % stamp
	_type("name", name)
	_type("password", PASSWORD)
	await _press("CREATE ACCOUNT")
	check(not client.signed_in(), "no account without the tick for age and rules")
	view.drafts.rules = true
	view._refresh()
	_type("password", PASSWORD)
	await _press("CREATE ACCOUNT")
	check(client.signed_in() and view.recovery_code.length() >= 12 and _shows(view.recovery_code), "account created, recovery code is shown once")
	await _press("I SAVED IT")
	check(client.player_name == name and _shows("Inbox"), "signed in, inbox is shown")

	# Voucher, gift, exactly once
	game.data.coins = 1000
	_type("code", "wrong-code")
	await _press("REDEEM")
	check(_shows("Code not found") or view.status.text != "", "a wrong code gets an answer")
	_type("code", "e2e%d" % stamp)
	await _press("REDEEM")
	check(client.unread() == 1 and _shows("E2E-Gutschein"), "voucher lands in the inbox")
	var gift_id := int(view.state.inbox.gifts[0].id)
	await _press("COLLECT")
	check(int(game.data.coins) == 3000 and gift_id in game.data.online.done and game.data.online.pending.is_empty() and client.unread() == 0, "gift is added to the save")
	check(game.Cosmetics.owned(game.data, "beam_gold"), "the look from the code is owned")
	# The answer got lost, the app starts again and asks once more: nothing is added twice.
	game.data.online.pending.append(gift_id)
	game._claim_gift(gift_id)
	await _idle()
	check(int(game.data.coins) == 3000 and game.data.online.pending.is_empty(), "asking for the same gift again adds nothing")

	# Shop: with coins, and as a labelled test purchase
	await _tab(view.SHOP)
	check(_shows("TEST SERVER") and _shows("E2E crate"), "shop lists the admin's offers and says that it is a test")
	await _press("1,500 coins")
	await _tab(view.SHOP)
	check(int(game.data.coins) == 1500 and game.Cosmetics.owned(game.data, "aura_ember") and int(game.data.hero.scrap) >= 40, "offer for coins: paid once, look and scrap arrived")
	await _press("TEST PURCHASE • €3.99")
	check(game.Cosmetics.owned(game.data, "mech_founder") and game.Cosmetics.equip(game.data, "mech_founder"), "test purchase: look can be worn")
	game._send_look()
	await _idle()
	check(str(view.client.sent_look.mech) == "mech_founder", "the worn look is sent to the server")
	check(game.Store.save_state(game.data) and game.Store.load_state().cosmetics.mech == "mech_founder", "purchased look survives save and load")

	# Friends, lobby, duel with a second player
	var other := "e2f_%d" % stamp
	var rival: String = str((await _call("/register", {"name": other, "password": PASSWORD})).get("token", ""))
	var rival_id := int((await _call("/me", null, rival)).player.id)
	await _tab(view.FRIENDS)
	_type("friend", other)
	await _press("ADD")
	check(_shows("Request sent"), "friend request by name")
	var my_id := int((await _call("/friends", null, rival)).friends[0].id)
	await _call("/friends/accept", {"player": my_id}, rival)
	await _tab(view.FRIENDS)
	await _press("MORE")
	await _press("INVITE TO LOBBY")
	check(view.current_page == view.FIGHT and _shows("Lobby • 1/4"), "invite opens a lobby")
	var invite: Dictionary = await _call("/lobby/current", null, rival)
	await _call("/lobby/join", {"id": int(invite.invites[0].id)}, rival)
	await _call("/lobby/ready", {"ready": true}, rival)
	view._poll()
	await _idle()
	check(_shows("Lobby • 2/4") and _shows(other), "the friend appears in the lobby")
	check((await _call("/lobby/current", null, rival)).lobby.members[0].look.get("mech", "") == "mech_founder", "the friend sees the bought skin")
	await _press("READY")
	await _press("DUEL (2)")
	check(view.match_data.get("status", "") == "active" and view.match_data.private and view.hp_bars.size() == 2, "private duel starts")
	for turn in range(60):
		if view.match_data.get("status", "") != "active":
			break
		if view._my_turn():
			await _press("ATTACK")
		else:
			await _call("/match/action", {"id": int(view.match_data.id), "turn": int(view.match_data.turn), "action": "guard"}, rival)
			view._poll()
			await _idle()
	check(view.match_data.get("status", "") == "done" and (_shows("VICTORY!") or _shows("DEFEAT")), "duel is fought to the end")

	# Live arena with a stranger from the search: over the real live connection
	await _press("LIVE ARENA")
	check(_shows("CO-OP") and _shows("PLAY ALONE") and _shows("2 VS 2"), "live arena: modes to choose from")
	for node in view.find_children("*", "Button", true, false):
		if node.is_visible_in_tree() and node.text == "FIND PLAYERS":
			node.pressed.emit()
			break
	await _idle()
	check(_shows("Nobody else is searching") and view._searching(), "search: says honestly that nobody else is there")
	var ally: Node = load("res://core/live_link.gd").new()
	root.add_child(ally)
	ally.start(base, rival)
	var heard := {"arena": {}, "states": 0}
	ally.arrived.connect(func(arena: Dictionary) -> void:
		heard.arena = arena
		heard.states += 1)
	await _call("/arena/search", {"mode": "coop"}, rival)
	var opened: bool = await _until(func(): return view.arena_data.get("status", "") == "active", 14.0)
	check(opened and view.link.usable() and view.arena_box.is_visible_in_tree() and view.arena_data.players.size() == 2, "search: both players meet in one arena, over the live connection")
	check(float(view.arena_data.get("wait", 0)) > 1.0 and await _until(func(): return heard.arena.get("id", -1) == view.arena_data.id, 2.0), "both see the countdown")
	await _until(func(): return float(view.arena_data.get("wait", 1)) <= 0.0, 5.0)
	var before: Vector2 = view.arena_field.own_at
	var states: int = heard.states
	view.arena_field.stick = Vector2(1, 0)
	await create_timer(0.5).timeout
	check(view.arena_field.own_at.x > before.x + 60.0, "the own mech moves")
	check(await _until(func(): return heard.arena.get("players", []).any(func(p): return int(p.id) == my_id and float(p.x) > before.x + 60.0), 1.0), "the other player sees it")
	check(heard.states - states >= 8, "states arrive many times a second")
	view.arena_field.release()
	await create_timer(0.6).timeout
	check(view.arena_field.own_at.distance_to(_server_place(my_id)) < 8.0, "own picture and server agree after standing still")
	check(view.PLACES.has(str(view.arena_data.get("map", ""))) and view.arena_field.plan.get("floor", "") == view.arena_data.map and heard.arena.get("map", "") == view.arena_data.map, "both fight at the same place: " + str(view.arena_data.get("map", "")))
	view._give_sign(2)
	check(await _until(func(): return heard.arena.get("events", []).any(func(e): return e.k == "sign" and int(e.a) == my_id and int(e.w) == 2), 2.0), "a quick sign reaches the other player")
	check(await _until(func(): return view.arena_field.effects.any(func(e): return e.kind == "sign" and int(e.from) == my_id), 2.0), "and shows up over the own mech")
	view._arena_hold("pulse", true)
	check(await _until(func(): return float(view.arena_field.own_player().get("pulse_cd", 0)) > 5.0, 2.0), "the shockwave button works")
	view._arena_hold("pulse", false)
	# The line breaks in the middle of the fight: the game opens it again by itself.
	view.link.socket.close(4999)
	check(await _until(func(): return not view.link.usable(), 3.0) and await _until(func(): return view.link.usable(), 5.0) and view.link.reconnects == 1, "a broken line comes back by itself")
	check(view.arena_data.get("status", "") == "active" and not str(view.arena_data.players[0].get("name", "")).is_empty(), "the fight goes on after that")
	# Play for a while (going round in circles, firing happens by itself), then stand still until it is over.
	await _until(func():
		var angle := Time.get_ticks_msec() / 500.0
		view.arena_field.stick = Vector2(cos(angle), sin(angle))
		return int(view.arena_data.get("remaining", 0)) < 222 or view.arena_data.get("status", "") == "done", 25.0)
	view.arena_field.release()
	check(await _until(func(): return view.arena_data.get("status", "") == "done", 40.0), "the fight ends")
	check(await _until(func(): return _shows("NEXT ROUND"), 5.0) and _shows("You reached wave") and _shows("damage"), "result table")
	await _idle()
	check(_shows("REWARD: TO THE INBOX"), "the first arena of the day brings a reward")
	var purse := int(game.data.coins)
	await _press("REWARD: TO THE INBOX")
	await _press("COLLECT")
	check(int(game.data.coins) == purse + 800, "arena reward arrives in the save")
	await _tab(view.FIGHT)
	check(view.arena_data.is_empty() and _shows("FIND PLAYERS"), "back to the overview")
	check(await _until(func(): return not view.link.wanted, 2.0), "the live connection closes when nothing runs")

	# Lobby by code, without invitation; the lobby stays for the next round
	await _press("LOBBY")
	await _press("OPEN LOBBY")
	var code: String = view.lobby_data.get("code", "")
	check(code.length() == 5 and _shows("Code: " + code), "lobby shows its code")
	await _call("/lobby/code", {"code": code.to_lower()}, rival)
	await _call("/lobby/ready", {"ready": true}, rival)
	view._poll()
	await _idle()
	await _press("READY")
	await _press("CO-OP")
	check(view.arena_box.is_visible_in_tree() and view.arena_data.get("status", "") == "active" and view.arena_field.display_positions.size() >= 2, "live arena opens for both players")
	await _press("LEAVE")
	check(view.arena_data.is_empty() and not view.arena_box.visible and view.fight_tab == "lobby" and _shows("Code: "), "leaving the arena leads back to the lobby")
	# The friend is still in there: neither the next question for the arena nor the lobby pulls the player back.
	view._poll()
	await _idle()
	await create_timer(0.4).timeout
	check(view.arena_data.is_empty() and not view.arena_box.visible and view.fight_tab == "lobby", "an arena that was left stays left while the friend goes on")
	await _press("LEAVE LOBBY")
	await _call("/arena/leave", {}, rival)
	await _call("/lobby/leave", {}, rival)

	# Without the live connection (blocked network) normal requests carry the fight
	await _press("LIVE ARENA")
	view.set_process(false)
	view.link.stop()
	await _press("PLAY ALONE")
	check(view.arena_data.get("status", "") == "active" and view.arena_data.get("source", "") == "solo" and not view.link.wanted, "co-op alone starts, without live connection")
	await create_timer(3.2).timeout
	before = view.arena_field.own_at
	view.arena_field.stick = Vector2(-1, 0)
	await create_timer(1.0).timeout
	view.arena_field.release()
	await create_timer(0.6).timeout
	check(view.arena_field.own_at.x < before.x - 60.0 and view.arena_field.own_at.distance_to(_server_place(my_id)) < 15.0, "steering also works over normal requests")
	await _press("LEAVE")
	view.set_process(true)
	check(view.arena_data.is_empty() and not view.arena_box.visible, "leaving the arena")
	ally.stop()
	ally.queue_free()

	# Guild with week goal, board and world boss
	await _tab(view.GUILD)
	_type("guild_name", "E2E %d" % stamp)
	await _press("FOUND")
	check(_shows("Guild goal this week") and _shows("Members (1)"), "guild founded")
	_type("post", "Hello guild")
	await _press("SEND")
	check(_shows("Hello guild"), "board message")
	client.report_boss(50000)
	client.report_boss(50000)
	await _idle()
	await _tab(view.GUILD)
	await _press("COLLECT")
	check(view.status.text.contains("inbox") and client.unread() == 1, "guild goal reached, reward is in the inbox")
	await _tab(view.HOME)
	var coins_then := int(game.data.coins)
	await _press("COLLECT")
	check(int(game.data.coins) > coins_then or int(game.data.hero.crystals) > 0 or int(game.data.hero.chests) > 0, "guild reward arrives in the save")
	await _tab(view.RANKS)
	check(_shows("World boss") and _shows("Your damage: 100,000 • hits left today: 1"), "world boss shows the own damage")

	# Rankings and the coin event after a real run
	check(client.coin_bonus() == 50, "coin event is active for the signed-in player")
	game._open_eater()
	game.eater_view._pick_mode(0)
	game.eater_view._start()
	var run = game.eater_view.run
	run.running = false
	run.score = 54321
	run.destroyed = 400
	coins_then = int(game.data.coins)
	game._settle_eater()
	# Read at once: on a slow machine the arena goes on a few frames later and clears the line.
	var bonus_line := ""
	for node in game.eater_view.find_children("*", "Label", true, false):
		if node.text.contains("Live event: +"):
			bonus_line = node.text.get_slice("Live event: +", 1).get_slice(" ", 0)
	await _idle()
	game._open_online()
	await _idle()
	await _tab(view.RANKS)
	check(_shows("1. " + name) and _shows("54,321"), "score of the run is in the ranking")
	check(int(bonus_line) > 0 and absi((int(game.data.coins) - coins_then) - int(bonus_line) * 3) <= 2, "event adds half of the coins of the run on top (+%s)" % bonus_line)

	# Report and block
	await _tab(view.FRIENDS)
	await _press("MORE")
	await _press("REPORT")
	await _press("Cheating")
	check((await _call("/admin/api/reports", null, admin)).reports.any(func(r): return int(r.get("target", 0)) == rival_id), "report reaches the dashboard")
	await _press("MORE")
	await _press("BLOCK")
	check(_shows("Blocked") and _button("UNBLOCK") != null, "blocked player is listed and can be unblocked")

	# Support
	await _tab(view.HOME)
	await _press("WRITE TO SUPPORT")
	_type("subject", "Test question")
	_type("message", "Does this arrive?")
	await _press("SEND")
	var tickets: Array = (await _call("/admin/api/tickets", null, admin)).tickets
	await _call("/admin/api/ticket/reply", {"id": int(tickets[0].id), "text": "It does."}, admin)
	view._fetch("/support", "support")
	await _idle()
	check(_shows("Test question") and _shows("It does."), "support question and answer")

	# Cloud save
	var coins_before := 4242
	game.data.coins = coins_before
	game.dirty = true
	await _press("SAVE NOW")
	check(client.cloud_rev == 1 and view.status.text.contains("version 1"), "save uploaded to the cloud")
	game.data.coins = 7
	game.dirty = true
	game._save()
	await _press("LOAD")
	check(int(game.data.coins) == 7 and view.status.text.contains("Tap again"), "loading needs a second tap")
	await _press("LOAD")
	check(int(game.data.coins) == coins_before and FileAccess.file_exists(game.CLOUD_BACKUP), "cloud save restored, device backup kept")
	check(int(game.Store.load_state().coins) == coins_before, "restored progress is on disk")
	client.cloud_rev = 0   # like a second device that does not know the newer save
	await _press("SAVE NOW")
	check(view.status.text.contains("another save") and view.confirm_action == "overwrite", "conflict is reported instead of overwriting")
	await _press("SAVE NOW")
	check(client.cloud_rev == 2, "second tap overwrites on purpose")
	check(not JSON.stringify(game.data).contains(client.token) and not JSON.stringify(await _call("/save", null, client.token)).contains(client.token), "no session in the save or the cloud save")

	# Stay signed in: a new start of the game knows the session
	var again = load("res://core/online_client.gd").new()
	root.add_child(again)
	again.setup(base)
	check(again.token == client.token and again.cloud_rev == 2, "stay signed in after a restart")
	again.free()

	# Sign out takes purchased looks off; sign in with the website code
	game.Cosmetics.equip(game.data, "mech_founder")
	await _press("SIGN OUT")
	check(not client.signed_in() and game.data.cosmetics.mech != "mech_founder", "signed out, purchased look is taken off")
	await _press("SIGN IN WITH THE WEBSITE")
	var login: Dictionary = await _call("/login", {"name": name, "password": PASSWORD})
	var approved: Dictionary = await _call("/auth/device/approve", {"code": view.app_code.get("code", "")}, str(login.get("token", "")))
	view._poll()
	await _idle()
	check(approved.code == 200 and client.signed_in() and client.player_name == name and game.Cosmetics.owned(game.data, "mech_founder"), "website code signs the game in, purchased looks are back")

	# Too old for the server
	client.config.min_code = 999999
	view._refresh()
	check(_shows("Please update the game"), "an outdated app gets a clear hint")
	client.config.min_code = 0
	await _tab(view.HOME)

	# Delete the account
	await _press("DELETE ACCOUNT")
	_type("proof", PASSWORD)
	await _press("DELETE FOR GOOD")
	check(client.signed_in(), "deleting needs a second tap")
	await _press("DELETE FOR GOOD")
	check(not client.signed_in() and view.status.text.contains("deleted"), "account deleted from the game")
	_type("name", name)
	_type("password", PASSWORD)
	await _press("SIGN IN")
	check(not client.signed_in(), "deleted account cannot sign in")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(game.CLOUD_BACKUP))
	game.dirty = false
	game.free()
	print("Online e2e complete: %d failures" % failures)
	quit(0 if failures == 0 else 1)
