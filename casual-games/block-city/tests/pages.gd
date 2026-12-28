extends SceneTree
# Every page in both languages on differently shaped screens: the page lies on the screen, no button text is cut off.
# xvfb-run -a -s "-screen 0 1400x1000x24" godot --path . --rendering-driver opengl3 --script res://tests/pages.gd
const Progress = preload("res://core/progress.gd")
const SIZES := [Vector2i(844,390),Vector2i(640,360),Vector2i(1170,540),Vector2i(1280,800),Vector2i(1024,768),Vector2i(360,640),Vector2i(412,915)]
var bad := 0
var good := 0

func _init() -> void: go.call_deferred()

func go() -> void:
	var app = load("res://main.tscn").instantiate()
	root.add_child(app)
	var v = app.view
	v.touch = true
	v.fight.start(3)
	app.data.coins = 123456789
	app.data.xp = 123456
	for key in ["kills","broken","games","wins","team_wins","duel_wins"]: app.data.city[key] = 88888
	for area in SIZES:
		root.size = area
		for i in 3: await process_frame
		for german in [false,true]:
			v.german = german
			for helped in [true,false]:
				app.data.helped = helped
				for title in v.Page:
					if title in ["LOADING","FIGHT"] or (not helped and title!="HELP"): continue
					v.reward_lines.assign(["+12.345 Münzen  •  +300 EP","Tagesaufgabe geschafft: Zerstöre 250 Blöcke","LEVEL 40!  +8.000 Münzen"])
					for look in (Progress.LOOKS.size() if title=="FIGURE" else 1):
						v._show_page(v.Page[title])
						v.look_seen = look
						if title=="FIGURE": v._show_page(v.Page.FIGURE)
						for i in 2: await process_frame
						_look(v,"%dx%d %s %s" % [area.x,area.y,"de" if german else "en",title])
	print("Pages complete: %d failures (%d fine)" % [bad,good])
	quit(1 if bad else 0)

func _look(v, name: String) -> void:
	var area := Rect2(Vector2.ZERO,v.size).grow(0.5)
	var wrong := ""
	if not area.encloses(Rect2(v.sheet.position,v.sheet.size)): wrong = "page %s outside of %s" % [Rect2(v.sheet.position,v.sheet.size),v.size]
	for one in v.column.find_children("*","Button",true,false):
		if one is OptionButton: continue
		if one.size.x+0.5<one.get_minimum_size().x or one.size.y<44: wrong = "button "+one.text
		var wide: float = one.get_theme_font("font").get_string_size(one.text,HORIZONTAL_ALIGNMENT_LEFT,-1,one.get_theme_font_size("font_size")).x
		if wide>one.size.x-6: wrong = "text of button "+one.text
	if wrong!="":
		bad += 1
		print("FAIL: ",name,": ",wrong)
	else: good += 1
