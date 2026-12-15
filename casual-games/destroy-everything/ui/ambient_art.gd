extends Control

# Low-cost world ambient: 18 deterministic drifting lights, throttled to 20 Hz.
var enabled := true:
	set(value):
		enabled = value
		set_process(value)
		queue_redraw()
var world := 0
var elapsed := 0.0
var tick := 0.0
const TINTS = [Color("#ffc96d"), Color("#82d8ff"), Color("#a7ffcf"), Color("#c2d9ff"), Color("#c4a0ff"), Color("#e6faff"),Color("#ff9a54"),Color("#63dfda")]

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process(enabled)

func _process(delta: float) -> void:
	elapsed = fmod(elapsed + delta, 4096.0)
	tick += delta
	if tick >= 0.05:
		tick = 0.0
		queue_redraw()

func _draw() -> void:
	if not enabled or size.x < 1 or size.y < 1:
		return
	var tint: Color = TINTS[clampi(world, 0, TINTS.size() - 1)]
	for i in range(18):
		var x := fposmod(float(i * 137) / 19.0 + sin(elapsed * 0.28 + i) * 0.035, 1.0) * size.x
		var y := fposmod(float(i * 89) / 17.0 - elapsed * (0.012 + float(i % 3) * 0.003), 1.0) * size.y
		var alpha := 0.13 + 0.10 * sin(elapsed * 0.8 + i)
		draw_circle(Vector2(x,y), 2.0 + float(i % 3), Color(tint, alpha))
		draw_circle(Vector2(x,y), 1.2, Color(tint, alpha + 0.2))
