extends Node
# Headless runs record simulation cost. Only displayed frames yield FPS.
var game
var kind
var count
var headless
var warmup=0.0
var duration=0.0
var samples=PackedFloat64Array()
var prev=0
var peak=0
var memory=0
var draws=0
var vram=0
var load_ms=0

func configure(parent,params):
	game=parent
	kind=params[1]
	count=int(params[2])
	var quality=3 if params[3]=="Ultra" else 2
	if kind not in ["bots","physics"] or count not in [10,50,100]:
		get_tree().quit(2)
		return
	headless=DisplayServer.get_name()=="headless"
	game.benchmark=true
	game.profile=quality
	game.world.profile(quality)
	game.hero.set_physics_process(false)
	game.hero.position=Vector3(0,.05,-12)
	game.hero.cam.position=Vector3(0,6.6,9)
	game.hero.cam.rotation=Vector3(-.25,0,0)
	game.hero.cam.fov=62
	game.hud.hide()
	for obj in game.drones+game.cargo: obj.queue_free()
	game.cargo.clear()
	game.drones.clear()
	for i in count:
		var p=Vector3((i%10-4.5)*1.32,.82,-18-floori(i/10)*1.57)
		if kind=="bots": game.spawn_drone(p,i)
		else:
			var body=game.parcel(p)
			body.can_sleep=false
	load_ms=Time.get_ticks_msec()
	prev=Time.get_ticks_usec()

func _process(dt):
	var now=Time.get_ticks_usec()
	var ms=(now-prev)*.001
	prev=now
	warmup+=dt if headless else ms*.001
	if warmup<(1.0 if headless else 5.0): return
	samples.append(ms)
	duration+=dt if headless else ms*.001
	if samples.size()%15==0:
		peak=maxi(peak,Performance.get_monitor(Performance.MEMORY_STATIC))
		draws=maxi(draws,Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		vram=maxi(vram,Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))
		if OS.get_name()=="Linux":
			var status=FileAccess.open("/proc/self/status",FileAccess.READ)
			while status and not status.eof_reached():
				var line=status.get_line()
				if line.begins_with("VmRSS:"): memory=maxi(memory,line.get_slice(":",1).to_int()*1024)
	if duration<(5.0 if headless else 30.0): return
	set_process(false)
	var total=0.0
	for v in samples: total+=v
	var ordered=samples.duplicate()
	ordered.sort()
	var slow=0.0
	var n=ceili(.01*samples.size())
	for i in n: slow+=ordered[-1-i]
	var result={
		"engine":Engine.get_version_info().string,"platform":OS.get_name(),"cpu":OS.get_processor_name(),
		"renderer":"headless" if headless else RenderingServer.get_video_adapter_name(),
		"scenario":kind,"count":count,"quality":["Low","Medium","High","Ultra"][game.profile],
		"resolution":null if headless else str(get_window().size),"seconds":duration,
		"frames":samples.size(),"mean_ms":total/samples.size(),"p99_ms":ordered[ceili(.99*samples.size())-1],
		"avg_fps":null if headless else 1000*samples.size()/total,
		"low_fps":null if headless else 1000*n/slow,
		"startup_ms":load_ms,"peak_static_bytes":peak,"peak_rss_bytes":memory if memory else null,
		"peak_video_bytes":vram if vram else null,"max_draws":draws if not headless else null
	}
	var out=OS.get_environment("SALVAGE_RESULTS")
	if out.is_empty(): out="user://"
	var path=out.path_join("%s-%s-%s-%d.json"%[OS.get_name(),result.quality,kind,count])
	var file=FileAccess.open(path,FileAccess.WRITE)
	if not file:
		push_error("Cannot write "+path)
		get_tree().quit(3)
		return
	print("RESULT ",JSON.stringify(result))
	result["intervals_ms"]=Array(samples)
	file.store_string(JSON.stringify(result,"  ")+"\n")
	file.close()
	get_tree().quit()
