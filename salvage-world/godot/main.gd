extends Node3D
@onready var hero=$Scout
func _ready():
	hero.enabled=true
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	if "--capture" in OS.get_cmdline_user_args():
		for i in 6: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("SALVAGE_SHOT"))
		get_tree().quit()

func _process(_dt):
	if Input.is_action_just_pressed("pause"): get_tree().quit()
