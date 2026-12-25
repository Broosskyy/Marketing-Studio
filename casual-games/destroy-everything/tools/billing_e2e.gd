extends SceneTree
# Buys in the real game: shop page -> stand-in for the Google Play plugin -> the real server -> stand-in for Google.
#   python3 online/dev/google_server.py --db /tmp/billing.sqlite3 --port 8792 &
#   godot --headless --path . --script res://tools/billing_e2e.gd -- --online=http://127.0.0.1:8792
# Uses the real user:// save of this machine: back it up first (CI runs on a fresh machine).
var failures := 0
var game: Node
var view: Control
var google: Object

func check(ok: bool, label: String) -> void:
	print(("PASS: " if ok else "FAIL: ")+label)
	if not ok:
		failures += 1
		print("      status: ",view.status.text," | state: ",game.billing.state," | calls: ",google.calls)

func _initialize() -> void:
	call_deferred("_run")

func _idle() -> void:
	var quiet := 0
	var started := Time.get_ticks_msec()
	while quiet<4 and Time.get_ticks_msec()-started<10000:
		await process_frame
		quiet = quiet+1 if not game.online_client.busy() and game.online_client.queue.is_empty() else 0

func _button(text: String) -> Button:
	for node in view.find_children("*","Button",true,false):
		if node.is_visible_in_tree() and node.text.begins_with(text):
			return node
	return null

func _press(text: String) -> void:
	var button := _button(text)
	if button==null or button.disabled:
		check(false,"button “%s” can be pressed" % text)
		return
	button.pressed.emit()
	await _idle()

func _join(name: String) -> void:
	game.online_client.send("/register",{"name":name,"password":"e2e-password-123"},func(_code: int, answer: Dictionary) -> void:
		game.online_client.set_session(str(answer.get("token","")),false))
	await _idle()
	view.tabs[view.SHOP].pressed.emit()
	await _idle()

func _run() -> void:
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.set_process(false)
	game.data.language = "de"
	TranslationServer.set_locale("de")
	view = game.online_view
	google = load("res://tests/fake_billing.gd").new()
	# The start happened without the plugin (as on a computer); now the same with it.
	var plain: Node = game.billing
	check(not plain.available() and plain.offer_state("skin_neon")=="app","no plugin, no purchases")
	game.billing = game.Billing.new()
	game.add_child(game.billing)
	game.billing.setup(game.online_client,google)
	view.billing = game.billing
	view.shop_page.singles_open = true
	game._open_online()
	await _idle()
	var stamp := Time.get_ticks_usec()%100000000
	check(google.calls==["init"],"nothing is asked before somebody signs in")
	await _join("pay_%d" % stamp)
	check(_button("KAUFEN • 2,19 €")!=null,"Google's own price is on the button")
	check(_button("GERADE NICHT VERFÜGBAR")!=null and _button("GERADE NICHT VERFÜGBAR").disabled,"offers Google does not know cannot be bought")

	google.next = 1
	await _press("KAUFEN • 2,19 €")
	check(view.status.text.contains("abgebrochen") and not game.Cosmetics.owned(game.data,"mech_neon") and _button("KAUFEN • 2,19 €")!=null,"cancelled: nothing changes, can be tried again")
	google.next = 0
	google.state = 2
	await _press("KAUFEN • 2,19 €")
	check(_button("ZAHLUNG AUSSTEHEND")!=null and not game.Cosmetics.owned(game.data,"mech_neon"),"pending payment unlocks nothing")
	google.bought[0].purchase_state = 1
	game.billing.look()
	await _idle()
	check(game.Cosmetics.owned(game.data,"mech_neon") and _button("ANZIEHEN")!=null and game.billing.receipts.is_empty(),"paid later: the look arrives by itself")
	check(view.status.text.contains("Kleiderschrank"),"and says so")
	google.bought[0].is_acknowledged = true

	# Our server is away while Google takes the money.
	google.state = 1
	google.known["skin_magma"] = "1,99 €"
	view.tabs[view.SHOP].pressed.emit()
	await _idle()
	var address: String = game.online_client.base
	google.setObfuscatedAccountId(str(view.state.shop.account_tag))
	game.online_client.base = "http://127.0.0.1:1"
	google.purchase("skin_magma","buy","",false)
	await _idle()
	check(not game.Cosmetics.owned(game.data,"mech_magma") and view.status.text.contains("Zahlung ist da") and not game.billing.retry.is_stopped(),"server away after paying: says so and tries again")
	game.online_client.base = address
	game.billing.retry.timeout.emit()
	await _idle()
	check(game.Cosmetics.owned(game.data,"mech_magma") and game.billing.receipts.is_empty(),"then the look arrives, also without an order")

	# Start of the app with a receipt nobody handed in, and the restore button.
	google.known["skin_chrome"] = "1,99 €"
	google.bought.append(google.receipt("skin_chrome"))
	var again: Node = game.Billing.new()
	game.add_child(again)
	again.setup(game.online_client,google)
	await _idle()
	check(game.Cosmetics.owned(game.data,"mech_chrome"),"a receipt left over from last time is handed in at the start")
	again.queue_free()
	view.tabs[view.SHOP].pressed.emit()
	await _idle()
	await _press("KÄUFE WIEDERHERSTELLEN")
	check(view.status.text.contains("wiederhergestellt: 3") and game.online_client.signed_in(),"restore asks for everything: "+view.status.text)

	# The same Google account in another game account gets nothing.
	game.online_client.sign_out()
	await _join("oth_%d" % stamp)
	check(not game.Cosmetics.owned(game.data,"mech_neon"),"another game account owns nothing")
	await _press("KÄUFE WIEDERHERSTELLEN")
	check(not game.Cosmetics.owned(game.data,"mech_neon") and view.status.text.contains("anderen Spielkonto"),"and cannot use the receipts: "+view.status.text)

	google.broken = 3
	google.calls.clear()
	var missing: Node = game.Billing.new()
	game.add_child(missing)
	missing.setup(game.online_client,google)
	await _idle()
	check(missing.offer_state("skin_neon")=="unreachable" and google.calls==["init","connect"],"phone without Google Play: clear answer, no loop")
	game.dirty = false
	game.free()
	print("Billing e2e complete: %d failures" % failures)
	quit(0 if failures==0 else 1)
