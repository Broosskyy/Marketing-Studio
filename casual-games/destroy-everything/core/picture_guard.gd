extends Node
# Android only. When a player leaves and comes back very quickly, the engine can draw once more onto a
# drawing surface that Android has already taken away ("eglSwapBuffers failed: EGL_BAD_SURFACE"). It then
# waits for a new surface and never gets one: black picture, no reaction, until the game is left again.
# (GLSurfaceView of Godot 4.8, mSurfaceIsBad.) This guard notices that nothing is drawn although the
# drawing thread is awake, and hides and shows the view once. Android then hands out a new surface.
#
# The checks run on Android's main thread, because the game itself stands still in that moment. They
# touch nothing but the numbers in here and the view.

const CHECK_MS := 2000
const LONGEST_MS := 16000
const VISIBLE := 0
const INVISIBLE := 4

var runtime: Object
var clock: Object
var active := false
var turn := 0
var seen_frame := -1
var rebuilt := 0
# One question at a time: they would pile up while the drawing thread is busy.
var asked := false
# Grows with every new surface: a slow phone needs time to build one, asking again too early would start it over.
var rest_ms := CHECK_MS

func start() -> void:
	if OS.get_name() != "Android" or not Engine.has_singleton("AndroidRuntime"):
		return
	var looper = JavaClassWrapper.wrap("android.os.Looper")
	var handler = JavaClassWrapper.wrap("android.os.Handler")
	if looper == null or handler == null:
		return
	runtime = Engine.get_singleton("AndroidRuntime")
	clock = handler.Handler(looper.getMainLooper())
	_resume()

func stop() -> void:
	_pause()
	if clock != null:
		clock.removeCallbacksAndMessages(null)
	clock = null

func _ready() -> void:
	start()

func _exit_tree() -> void:
	stop()

func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT]:
		_pause()
	elif what in [NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN]:
		_resume()

func _pause() -> void:
	active = false
	turn += 1

func _resume() -> void:
	if clock == null or active:
		return
	active = true
	turn += 1
	seen_frame = -1
	asked = false
	rest_ms = CHECK_MS
	_later(_look.bind(turn), rest_ms)

func _later(what: Callable, ms: int) -> void:
	if clock != null:
		clock.postDelayed(runtime.createRunnableFromGodotCallable(what), ms)

# True if this check still belongs to the current stay in the game and no frame came since.
func _stands_still(of_turn: int) -> bool:
	return active and of_turn == turn and Engine.get_process_frames() == seen_frame

func _look(of_turn: int) -> void:
	if not active or of_turn != turn:
		return
	if _stands_still(of_turn) and not asked:
		# A long calculation also stops the picture. Only a drawing thread that answers is truly stuck.
		var view = _drawing_view()
		if view != null:
			asked = true
			view.queueEvent(runtime.createRunnableFromGodotCallable(_answer.bind(of_turn)))
	seen_frame = Engine.get_process_frames()
	_later(_look.bind(of_turn), rest_ms)

# On the drawing thread.
func _answer(of_turn: int) -> void:
	asked = false
	if _stands_still(of_turn):
		_later(_rebuild.bind(of_turn), 0)

func _rebuild(of_turn: int) -> void:
	if not _stands_still(of_turn):
		return
	var view = _drawing_view()
	# Not on the screen (the player is leaving again): nothing has to be drawn.
	if view == null or int(view.getWindowVisibility()) != VISIBLE:
		return
	rebuilt += 1
	print("Picture guard: nothing was drawn, new surface requested (%d) at frame %d, surface valid %s, window focus %s" % [rebuilt, seen_frame, view.getHolder().getSurface().isValid(), view.hasWindowFocus()])
	view.setVisibility(INVISIBLE)
	_later(_show.bind(view), 120)
	_give_time()

# Drops the checks that are already on their way and starts over with a longer rest.
func _give_time() -> void:
	turn += 1
	seen_frame = -1
	asked = false
	rest_ms = mini(rest_ms * 2, LONGEST_MS)
	_later(_look.bind(turn), rest_ms)

func _show(view: Object) -> void:
	view.setVisibility(VISIBLE)

func _drawing_view() -> Object:
	var activity = runtime.getActivity()
	return null if activity == null else _find(activity.getWindow().getDecorView(), 0)

func _find(view: Object, depth: int) -> Object:
	if view == null or depth > 12:
		return null
	if String(view.get_java_class().get_java_class_name()).ends_with("GodotGLRenderView"):
		return view
	if not view.has_java_method("getChildCount"):
		return null
	for i in range(int(view.getChildCount())):
		var hit := _find(view.getChildAt(i), depth + 1)
		if hit != null:
			return hit
	return null
