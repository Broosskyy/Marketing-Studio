extends SceneTree
# Performance probe: plays World Eater through the real, rendered view (bot steering, like
# tools/ui_soak.gd) and reports frame times, script cost, draw calls and when the automatic
# light-effects fallback (fx_lite) switched on. Needs a window, not --headless:
#   xvfb-run godot --path . --rendering-driver opengl3 --resolution 390x844 --script res://tools/perf_probe.gd -- [seconds] [modes] [reduced]
# seconds: play time per mode (default 30); modes: comma list of mode-picker entries (default 0,1,2,3,4,5); reduced: 1 = low effects.
# Software rendering (llvmpipe) is slower than a phone GPU: read the numbers as a worst case and
# compare runs with each other. The script cost ("logic ms") is the part that also costs on phones.
const Bot = preload("res://tools/balance_bot.gd")
var game
var bot
var regions: Array = [0,1,2,3,4,5]
var seconds := 30.0
var reduced := false
var region_i := 0
var state := "boot"
var wait := 0
var clock := 0.0
var frame_ms: Array[float] = []
var logic_ms: Array[float] = []
var draw_ms: Array[float] = []
var render_cpu_ms: Array[float] = []
var render_gpu_ms: Array[float] = []
var last_draw_us := 0
var hooked := false
var max_draw := 0
var max_nodes := 0
var max_actors := 0
var lite_time := 0.0
var lines: Array[String] = []
var rng := RandomNumberGenerator.new()

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()>0: seconds = maxf(5.0,float(args[0]))
	if args.size()>1 and args[1]!="":
		regions = Array(args[1].split(",")).map(func(s): return int(s))
	if args.size()>2: reduced = args[2]=="1"
	rng.seed = 41
	bot = Bot.new()
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	game.sound_enabled = false
	game.data = game.Store.defaults()
	game.data.coins = 50000
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)

# Time the view's own work: the simulation + view update and the map drawing (_draw_field).
func _hook(v) -> void:
	v.set_process(false)
	if hooked: return
	hooked = true
	v.field.draw.disconnect(v._draw_field)
	v.field.draw.connect(func():
		var t := Time.get_ticks_usec()
		v._draw_field()
		last_draw_us = Time.get_ticks_usec()-t)

func _percentile(values: Array[float], q: float) -> float:
	if values.is_empty(): return 0.0
	var sorted := values.duplicate()
	sorted.sort()
	return sorted[clampi(int(q*(sorted.size()-1)),0,sorted.size()-1)]

func _mean(values: Array[float]) -> float:
	var total := 0.0
	for value in values: total += value
	return total/maxf(1.0,values.size())

func _process(delta: float) -> bool:
	var v = game.eater_view
	match state:
		"boot":
			wait += 1
			if wait<30: return false
			state = "start"
		"start":
			if region_i>=regions.size():
				_report()
				return true
			for w in game.find_children("*","AcceptDialog",true,false):
				if w.visible: w.hide()
			game._open_eater()
			v.reduced = reduced
			v.region_picker.select(regions[region_i])
			v._start()
			_hook(v)
			frame_ms.clear(); logic_ms.clear(); draw_ms.clear(); render_cpu_ms.clear(); render_gpu_ms.clear()
			max_draw = 0; max_nodes = 0; max_actors = 0; lite_time = 0.0; clock = 0.0; wait = 0
			state = "play"
		"play":
			wait += 1
			if wait>3:
				frame_ms.append(delta*1000.0)
				draw_ms.append(last_draw_us/1000.0)
				render_cpu_ms.append(RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid())+RenderingServer.get_frame_setup_time_cpu())
				render_gpu_ms.append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()))
				max_draw = maxi(max_draw,int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
				max_nodes = maxi(max_nodes,int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)))
				max_actors = maxi(max_actors,v.run.actors.size()+v.run.shots.size())
				if v.fx_lite: lite_time += delta
			clock += delta
			if v.choice_box.visible:
				var open: Array = []
				for i in range(3):
					if v.choice_buttons[i].visible: open.append(i)
				if not open.is_empty(): v._choose(open[rng.randi_range(0,open.size()-1)])
			elif v.run.running:
				v.pointer = 0
				v.stick = bot._bot_dir(v.run)
				if v.run.pulse_cd<=0: v.run.pulse()
				if v.run.energy>=100: v.run.activate_overdrive()
			var t0 := Time.get_ticks_usec()
			v._process(delta)
			if wait>3: logic_ms.append((Time.get_ticks_usec()-t0)/1000.0)
			if clock>=seconds or (not v.run.running and not v.choice_box.visible and wait>3):
				var fps := 1000.0/maxf(0.001,_mean(frame_ms))
				lines.append("mode %2d  %5d frames  %5.1f fps  frame ms avg %5.1f p95 %5.1f max %6.1f  logic ms avg %4.1f p95 %4.1f  map draw ms avg %4.1f p95 %4.1f  render cpu ms %4.1f gpu ms %4.1f  draw calls max %4d  nodes max %5d  objects max %3d  light fx %4.1f s" % [regions[region_i], frame_ms.size(), fps, _mean(frame_ms), _percentile(frame_ms,0.95), _percentile(frame_ms,1.0), _mean(logic_ms), _percentile(logic_ms,0.95), _mean(draw_ms), _percentile(draw_ms,0.95), _mean(render_cpu_ms), _mean(render_gpu_ms), max_draw, max_nodes, max_actors, lite_time])
				v.run.running = false
				v.hide()
				region_i += 1
				state = "start"
	return false

func _report() -> void:
	print("PERF %s · %s · %.0f s per mode · %s" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_size(), seconds, "reduced effects" if reduced else "full effects"])
	for line in lines: print(line)
