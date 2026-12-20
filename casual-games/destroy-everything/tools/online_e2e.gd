extends SceneTree
# End-to-end check of account + cloud save against a LOCAL test server.
#   python3 online/server.py --db /tmp/e2e.sqlite3 --port 8791 &
#   godot --headless --path . --script res://tools/online_e2e.gd -- --online=http://127.0.0.1:8791
# Uses the real user:// save of this machine: back it up first (CI runs on a fresh machine).
var failures := 0

func check(ok: bool, label: String) -> void:
	print(("PASS: " if ok else "FAIL: ") + label)
	if not ok:
		failures += 1

func _initialize() -> void:
	call_deferred("_run")

func _wait(view) -> void:
	for i in range(400):
		await process_frame
		if view.active_path.is_empty() and i > 1:
			return
	check(false, "request finished in time")

func _run() -> void:
	var BuildInfo = load("res://core/build_info.gd")
	if BuildInfo.online_url() == "":
		print("FAIL: start with -- --online=http://127.0.0.1:PORT")
		quit(1)
		return
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.set_process(false)
	var view = game.online_view
	view.open("en")
	check(view.endpoint.text == BuildInfo.online_url(), "server address taken from the start option")
	var name := "e2e_%d" % (Time.get_ticks_usec() % 100000000)
	view.username.text = name
	view.password.text = "e2e-password-123"
	view._auth("/register")
	await _wait(view)
	await _wait(view)   # /me
	await _wait(view)   # /config
	check(not view.token.is_empty(), "register signs in")
	var coins_before := 4242
	game.data.coins = coins_before
	game.dirty = true
	view._cloud_upload()
	await _wait(view)
	check(view.cloud_rev == 1 and view.status.text.contains("rev 1"), "save uploaded to the cloud")
	game.data.coins = 7
	game.dirty = true
	game._save()
	view._cloud_download()
	check(view.active_path.is_empty() and view.status.text.contains("Tap again"), "loading needs a second tap")
	view._cloud_download()
	await _wait(view)
	check(int(game.data.coins) == coins_before and FileAccess.file_exists(game.CLOUD_BACKUP), "cloud save restored, device backup kept")
	var reread: Dictionary = game.Store.load_state()
	check(int(reread.coins) == coins_before, "restored progress is on disk")
	# A second device with an older revision must not overwrite silently.
	view.cloud_rev = 0
	view._cloud_upload()
	await _wait(view)
	check(view.status.text.contains("newer save") and view.confirm_action == "overwrite", "conflict is reported instead of overwriting")
	view._cloud_upload()
	await _wait(view)
	check(view.cloud_rev == 2, "second tap overwrites on purpose")
	view.password.text = "e2e-password-123"
	view._delete_account()
	view._delete_account()
	await _wait(view)
	check(view.token.is_empty() and view.status.text.contains("deleted"), "account deleted from the game")
	view.username.text = name
	view.password.text = "e2e-password-123"
	view._auth("/login")
	await _wait(view)
	check(view.token.is_empty(), "deleted account cannot sign in")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(game.CLOUD_BACKUP))
	game.dirty = false
	game.free()
	print("Online e2e complete: %d failures" % failures)
	quit(0 if failures == 0 else 1)
