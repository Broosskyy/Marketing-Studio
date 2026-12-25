extends SceneTree
# Solo co-op over a delayed line: how smooth is the own mech, how smooth are the others?
#   python3 online/server.py --db /tmp/lag.db --port 8790
#   python3 online/dev/slow_line.py 8791 8790 75 20 0
#   godot --headless --path . --script res://tools/arena_lag.gd -- --online=http://127.0.0.1:8791 [place=reactor] [shots=/tmp/pictures]
# With a place the mech walks a round over its belts, snow and vents instead of circles.
const ROUND := [Vector2(300,90),Vector2(660,90),Vector2(740,300),Vector2(660,510),Vector2(300,510),Vector2(220,300)]
var game; var view
func _initialize(): call_deferred("_run")
func _idle():
	var quiet := 0
	while quiet<4:
		await process_frame
		quiet = quiet+1 if not view.client.busy() and view.client.queue.is_empty() else 0
func _pc(list, part): list.sort(); return snappedf(list[int((list.size()-1)*part)],0.01) if not list.is_empty() else -1
func _run():
	Engine.max_fps = 60
	game = load("res://main.tscn").instantiate(); root.add_child(game); await process_frame
	view = game.online_view; game._open_online(); await _idle()
	view.drafts.name = "lag_%d" % (Time.get_ticks_usec()%1000000); view.drafts.password = "lag-password-1"
	view.client.send("/register",{"name":view.drafts.name,"password":view.drafts.password},func(code, answer): view.client.set_session(answer.token,false)); await _idle()
	view._select_page(4); await _idle(); 
	var place := ""; var shots := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("place="): place = arg.trim_prefix("place=")
		if arg.begins_with("shots="): shots = arg.trim_prefix("shots=")
	if place=="": view._solo()
	else: view._ask("/arena/solo",{"map":place},view._got_arena)
	await _idle()
	var f = view.arena_field
	while float(view.arena_data.get("wait",1))>0: await process_frame
	var fixes := []; var along := []; var hist := []; var path := 0.0; var span := 0.0; var own := []; var foes := []; var last := {}; var last_own: Vector2 = f.own_at; var t0 := Time.get_ticks_msec(); var prev := Time.get_ticks_usec(); var tick := -1; var still := 0; var gaps := []; var seen := Time.get_ticks_msec()
	view._arena_hold("dash",false)
	var goal := 0; var pictures := 0
	while Time.get_ticks_msec()-t0<14000 and view.arena_data.get("status","")=="active":
		var a := (Time.get_ticks_msec()-t0)/900.0
		f.stick = Vector2(cos(a),sin(a)) if fmod(a,9.0)<7.0 else Vector2.ZERO
		if place!="":
			if f.own_at.distance_to(ROUND[goal])<30.0: goal = (goal+1)%ROUND.size()
			f.stick = (ROUND[goal]-f.own_at).normalized()
		await process_frame
		if shots!="" and Time.get_ticks_msec()-t0>pictures*1300:
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s_%02d.png" % [shots,place,pictures]); pictures += 1
		var now := Time.get_ticks_usec(); var dt := (now-prev)/1e6; prev = now
		if int(view.arena_data.get("tick",0))!=tick:
			tick = int(view.arena_data.tick); fixes.append(f.own_fix.length()); along.append(f.own_fix.dot(f.steer)); hist.append(f.history.size()); gaps.append(Time.get_ticks_msec()-seen); seen = Time.get_ticks_msec()
		if f.own_player().get("hp",0)>0:
			if f.steer.length()>0.5: path += f.own_at.distance_to(last_own); span += dt
			own.append(f.own_at.distance_to(last_own)/maxf(dt,0.004))
		last_own = f.own_at
		var here := {}
		for e in view.arena_data.get("enemies",[]):
			var k := "e%d" % int(e.id); here[k] = f._place(k,Vector2(e.x,e.y))
			if last.has(k): foes.append((here[k] as Vector2).distance_to(last[k])/maxf(dt,0.004))
		last = here
	print("LAG ping ",view.link.lag_ms," ms, reconnects ",view.link.reconnects,", states every ",_pc(gaps,0.5)," ms (99%: ",_pc(gaps,0.99),")")
	print("LAG correction px: median ",_pc(fixes,0.5)," 95% ",_pc(fixes,0.95)," max ",_pc(fixes,1.0))
	print("LAG along: median ",_pc(along,0.5)," mean ",along.reduce(func(a,b): return a+b)/along.size()," history ",_pc(hist,0.5)," mean speed ",path/span)
	print("LAG own speed px/s (rule 220): median ",_pc(own,0.5)," 99% ",_pc(own,0.99)," max ",_pc(own,1.0))
	print("LAG enemy speed px/s (rule 100-140): median ",_pc(foes,0.5)," 95% ",_pc(foes,0.95)," 99% ",_pc(foes,0.99)," max ",_pc(foes,1.0))
	quit()
