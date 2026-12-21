extends SceneTree
var game
func _initialize():
	capture.call_deferred()

func photo(title):
	for i in 3: await RenderingServer.frame_post_draw
	var out=OS.get_environment("SALVAGE_SHOTS")
	if out.is_empty(): out="user://"
	print(title," ",root.get_texture().get_image().save_png(out.path_join(title+".png")))

func capture():
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await photo("menu")
	game.hud.open("play")
	await photo("outpost")
	var hero=game.hero
	for shot in [["metro",Vector3(0,.1,-38),-.21,.015],["coast",Vector3(-37,game.world.height(-37,13)+.1,13),1.85,-.16],["pumps",Vector3(23,.05,-28),-1.52,-.027]]:
		hero.position=shot[1]
		hero.yaw=shot[2]
		hero.rig.rotation.y=shot[2]
		hero.pitch=shot[3]
		hero.camera_step(1)
		await photo(shot[0])
	quit()
