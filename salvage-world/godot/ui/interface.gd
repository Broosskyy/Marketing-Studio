extends Control
const TITLE=preload("Alegreya-SemiBold.ttf")
const TEXT=preload("barlow-Barlow-SemiBold.ttf")
const INK=Color("2f2536")
const GLASS=Color("35283de9")
const PALE=Color("e8d9cb")
const MINT=Color("b6ceb4")
const GOLD=Color("f1d2a4")
const HOT=Color("de967e")
var game
var hero
var mode="play"
var back="play"
var choices=[]
var selected=0
var areas=[]
var pad=false
var touch
var map_half_extent := 124.0

func setup(parent):
	game=parent
	hero=game.hero
	process_mode=Node.PROCESS_MODE_ALWAYS
	var canvas=CanvasLayer.new()
	parent.add_child(canvas)
	canvas.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if DisplayServer.is_touchscreen_available() or OS.has_feature("mobile") or "--touch" in game.args:
		touch = preload("touch.gd").new()
		add_child(touch)
		touch.setup(self)

func open(screen):
	selected=0
	if screen=="options" or screen=="controls" or screen=="map": back=mode
	mode=screen
	areas.clear()
	match mode:
		"start": choices=["Expedition starten","Einstellungen","Steuerung","Beenden"]
		"pause": choices=["Fortsetzen","Einstellungen","Steuerung","Beenden"]
		"bag": choices=["Zurück"]
		"shop": choices=["Alles verkaufen","Zurück"]
		"options": choices=["Grafik","Empfindlichkeit","Schulterkamera","Kameraseite","Tageslicht","Wetter","Zurück"]
		"map": choices=["Zurück"]
		"controls": choices=["Zurück"]
		_: choices=[]
	if OS.has_feature("web"): choices.erase("Beenden")
	game.get_tree().paused=mode!="play"
	hero.enabled=mode=="play"
	if touch: touch.mode_changed()
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if hero.enabled and not touch else Input.MOUSE_MODE_VISIBLE
	if mode=="start":
		hero.rig.rotation.y=2.55
		hero.cam.position=Vector3(-.79,1.25,2.78)
		hero.cam.rotation=Vector3(-.07,.014,0)
		hero.cam.fov=49
	elif mode=="play":
		if abs(hero.rig.rotation.y-2.55)<.0001: hero.rig.rotation.y=hero.yaw
		hero.camera_step(1)
	queue_redraw()

func _input(e):
	if game.benchmark: return
	if e is InputEventJoypadButton: pad=true
	if e is InputEventKey: pad=false
	if e.is_action_pressed("pause") or (mode!="play" and e.is_action_pressed("ui_cancel")):
		if mode=="play": open("pause")
		elif mode in ["options","controls","map"]: open(back)
		elif mode!="start": open("play")
		return
	if e.is_action_pressed("bag") and mode in ["play","bag"]:
		open("bag" if mode=="play" else "play")
		return
	if e.is_action_pressed("map") and mode in ["play","map"]:
		open("map" if mode=="play" else "play")
		return
	if mode=="play": return
	if e.is_action_pressed("ui_down"): selected=(selected+1)%choices.size()
	if e.is_action_pressed("ui_up"): selected=posmod(selected-1,choices.size())
	if e.is_action_pressed("ui_accept"): choose(1)
	elif mode=="options" and e.is_action_pressed("ui_left"): choose(-1)
	elif mode=="options" and e.is_action_pressed("ui_right"): choose(1)
	elif e is InputEventScreenTouch and e.pressed:
		for i in areas.size():
			if areas[i].has_point(e.position):
				selected=i
				choose(1)
				break
		get_viewport().set_input_as_handled()
	elif e is InputEventMouse:
		for i in areas.size():
			if areas[i].has_point(e.position):
				selected=i
				if e is InputEventMouseButton and e.pressed and e.button_index==1:
					choose(-1 if e.position.x<areas[i].position.x+areas[i].size.x*.5 else 1)
				break
	queue_redraw()

func choose(step):
	match choices[selected]:
		"Einstellungen": open("options")
		"Steuerung": open("controls")
		"Beenden": get_tree().quit()
		"Alles verkaufen": game.sell()
		"Grafik":
			game.profile=posmod(game.profile+step,4)
			game.world.profile(game.profile)
		"Empfindlichkeit": hero.sensitivity=clampf(hero.sensitivity+.1*step,.3,2.5)
		"Schulterkamera": hero.shoulder=not hero.shoulder
		"Kameraseite": hero.side*=-1
		"Tageslicht":
			game.world.atmosphere_mode = posmod(game.world.atmosphere_mode + step, 3)
			game.world.update_atmosphere()
		"Wetter":
			game.world.weather = not game.world.weather
			game.world.update_atmosphere()
		_: open(back if mode in ["options","controls","map"] else "play")

func _process(_dt):
	if mode=="play": queue_redraw()

func label(pos,text,px,color=Color.WHITE,font=TEXT,align=HORIZONTAL_ALIGNMENT_LEFT,w=-1):
	draw_string(font,pos,text,align,w,px,color)

func panel(x,y,w,h,color,_skew=0):
	draw_rect(Rect2(x,y,maxf(w,0),h),color)

func map_point(point: Vector3, center: Vector2, width: float):
	return center + Vector2(point.x,point.z)*width/(map_half_extent*2.0)

func draw_chart(center: Vector2, width: float, small: bool):
	draw_rect(Rect2(center-Vector2.ONE*width*.5,Vector2.ONE*width),Color("adc0a2"))
	var shore = PackedVector2Array()
	shore.append(map_point(Vector3(-124,0,-124),center,width))
	for z in range(-124,125,4):
		shore.append(map_point(Vector3(-44+sin(z*.12)*4,0,z),center,width))
	shore.append(map_point(Vector3(-124,0,124),center,width))
	draw_colored_polygon(shore,Color("699097"))
	for point in [Vector3(32,0,-76),Vector3(-19,0,-19),Vector3(63,0,32),Vector3(-20,0,79)]:
		var pixel=map_point(point,center,width)
		for j in 3:
			draw_arc(pixel,width*(.095+float(j)*.032),0,TAU,32,Color("657e6c85"),1,true)
	draw_line(map_point(Vector3(0,0,-115),center,width),map_point(Vector3(0,0,96),center,width),Color("f0dac0"),2 if small else 6,true)
	draw_line(map_point(Vector3(0,0,-28),center,width),map_point(Vector3(88,0,-28),center,width),Color("f0dac0"),2 if small else 6,true)
	for landmark in [[game.EXIT,"Depot",MINT],[game.heavy.position,"Reaktorkern",GOLD],[Vector3(0,0,-44),"Viadukt",GOLD],[Vector3(68,0,-28),"Mühlenfeld",GOLD]]:
		var pixel=map_point(landmark[0],center,width)
		draw_circle(pixel,3 if small else 8,INK)
		draw_circle(pixel,1.8 if small else 5,landmark[2])
		if not small: label(pixel+Vector2(12,-7),landmark[1],20,INK)
	var player=map_point(hero.position,center,width)
	var direction=Vector2(-sin(hero.yaw),-cos(hero.yaw))
	draw_circle(player,4 if small else 7,Color("8b3449"))
	draw_line(player,player+direction*(9 if small else 19),Color("8b3449"),2.4,true)
	draw_rect(Rect2(center-Vector2.ONE*width*.5,Vector2.ONE*width),GOLD,false,1)
	if small: label(center+Vector2(-61,82),"M   ·   Karte",17,PALE)


func _draw():
	if mode=="play": draw_hud()
	else: menu()

func menu():
	areas.clear()
	var start=mode=="start"
	if mode=="map":
		panel(0,0,size.x,size.y,Color("302738ef"))
		var map_center = Vector2(size.x*.5,size.y*.5)
		label(Vector2(map_center.x-330,82),"Gezeitenmark",54,GOLD,TITLE,1,660)
		draw_chart(map_center,620,false)
		areas.append(Rect2(map_center.x-90,size.y-64,180,49))
		panel(map_center.x-90,size.y-64,180,49,GOLD)
		label(Vector2(map_center.x-90,size.y-32),"Zurück",24,INK,TEXT,1,180)
		return
	var wide=mode in ["controls","bag","shop"]
	var x=94.0
	var w=586.0 if wide else 454.0
	var y=size.y*.5-(315 if mode=="options" else 252)
	if not start: panel(0,0,size.x,size.y,Color("3027386e"))
	panel(56,58,w+76,size.y-116,Color("35283def"))
	draw_rect(Rect2(67,69,w+54,size.y-138),Color("b78b75"),false,1)
	label(Vector2(x,y-17),"Gezeitenmark",27,MINT,TITLE)
	if start:
		label(Vector2(x,y+72),"Salvage",105,GOLD,TITLE)
		label(Vector2(x,y+162),"World",116,GOLD,TITLE)
		draw_line(Vector2(x,y+188),Vector2(x+w,y+188),Color("ab836e"),1)
		label(Vector2(x,y+223),"Bergen. Heimkehren. Wiederaufbauen.",24,PALE)
		y+=265
	else:
		var titles={"pause":"PAUSE","controls":"STEUERUNG","options":"EINSTELLUNGEN","bag":"RUCKSACK","shop":"HANDEL"}
		label(Vector2(x,y+47),titles[mode],70,Color.WHITE,TITLE)
		y+=92
		if mode in ["bag","shop"]:
			var shop=mode=="shop"
			var items=game.stash if shop else game.bag
			var total=0
			for i in items: total+=game.catalog.prices[i]
			label(Vector2(x,y),("Lager   ·   %d CR Guthaben"%game.credits) if shop else ("Fracht   ·   %d / 12"%items.size()),24,MINT)
			label(Vector2(x,y),str(total)+" CR",24,GOLD,TEXT,2,w)
			y+=47
			if not items: label(Vector2(x,y),"Noch keine gesicherten Funde" if shop else "Keine Funde im Rucksack",22,PALE)
			var j=0
			for index in game.catalog.items.size():
				var count=items.count(index)
				if count:
					label(Vector2(x+297*(j%2),y+34*floori(j/2)),"%d × %s"%( [count,game.catalog.items[index]] ),21)
					j+=1
			y+=212
			if not shop:
				label(Vector2(x,y-10),"Gesichert im Depot     %d"%game.stash.size(),21,MINT)
				y+=38
		elif mode=="controls":
			var rows=[["Laufen / Sprint","WASD · Shift","LS · L3"],["Springen / Hindernis","Leertaste","A"],["Ausweichen / Rutschen","Alt · Strg","B · RB"],["Zielen / Feuern","RMT · LMT","LT · RT"],["Waffe / Zielbindung","Q · F","Y · R3"],["Impuls / Reparatur","1 · 2","LB · ←"],["Nehmen / Absetzen","E · G","X · →"],["Schulter / Seite","V · C","↑ · ↓"],["Zoom / Inventar","Rad · Tab","R3 + RS · View"]]
			for line in rows:
				for i in 3: label(Vector2(x+[0,259,432][i],y),line[i],21,[PALE,GOLD,MINT][i])
				y+=38
			y+=20
	for i in choices.size():
		var active=selected==i
		var b=y+i*(56 if mode=="options" else 62)
		areas.append(Rect2(x,b,w,49))
		panel(x,b,w,48,GOLD if active else Color("59465a"),8)
		label(Vector2(x+23,b+36),choices[i],23,INK if active else Color.WHITE)
		var value="›" if active else ""
		if mode=="options" and i<6:
			value="‹  "+[game.world.profile_names()[game.profile],"%.1f"%hero.sensitivity,"An" if hero.shoulder else "Aus","Rechts" if hero.side>0 else "Links",["Morgen","Tageslauf","Nacht"][game.world.atmosphere_mode],"Nebel" if game.world.weather else "Klar"][i]+"  ›"
		label(Vector2(x,b+36),value,23,INK if active else MINT,TEXT,2,w-18)
	

func draw_hud():
	var x=size.x*.5
	var y=size.y*.5
	var h=size.y
	var w=size.x
	if game.hurt>0: draw_rect(Rect2(0,0,w,h),Color(1,.18,.07,game.hurt*.46))
	var safe=game.safe()
	panel(38,32,260,59,GLASS)
	if not touch: draw_chart(Vector2(106,202),122,true)
	panel(38,32,6,59,MINT if safe else GOLD,9)
	var place="GEZEITENMARK" if safe else ("MÜHLENFELD" if hero.position.x>20 else ("VIADUKT" if hero.position.z< -36 else "KÜSTENWEG"))
	label(Vector2(62,70),place,32,Color.WHITE,TITLE)
	panel(38,94,100,30,MINT if safe else GOLD,4)
	label(Vector2(52,116),"SICHER" if safe else "RISIKO",18,INK)
	var core=hero.carrying!=null
	var obj=game.EXIT if core else game.heavy.position
	panel(w-343,32,298,80,GLASS,12)
	label(Vector2(w-315,64),"Kern sichern" if core else "Reaktorkern bergen",23,GOLD,TITLE)
	label(Vector2(w-315,93),"Extraktion  ·  %d m"%hero.position.distance_to(game.EXIT),19,PALE)
	label(Vector2(w-134,64),"%d m"%hero.position.distance_to(obj),20,Color.WHITE,TEXT,2,75)
	var direction=hero.cam.to_local(obj+Vector3.UP)
	if direction.z>0 or not hero.cam.is_position_in_frustum(obj+Vector3.UP):
		var right=direction.x>=0
		var point=Vector2(w-45 if right else 45,y)
		draw_circle(point,21,GLASS)
		var d=1 if right else -1
		draw_polyline(PackedVector2Array([point+Vector2(-5*d,-9),point+Vector2(6*d,0),point+Vector2(-5*d,9)]),GOLD,4,true)
	for entry in [[obj,GOLD],[game.EXIT,MINT],[game.SHOP,Color.WHITE]]:
		var p=entry[0]+Vector3.UP*1.52
		if hero.cam.is_position_behind(p) or hero.position.distance_to(p)<2.4: continue
		var pt=hero.cam.unproject_position(p)
		if entry[0]==game.EXIT and core: continue
		if entry[0]==game.SHOP and not safe: continue
		draw_circle(pt,13,GLASS)
		draw_polyline(PackedVector2Array([pt+Vector2.UP*8,pt+Vector2.RIGHT*7,pt+Vector2.DOWN*8,pt+Vector2.LEFT*7,pt+Vector2.UP*8]),entry[1],3,true)
	for bot in game.drones:
		var p=bot.position+Vector3.UP*2
		if not bot.chasing or hero.cam.is_position_behind(p) or not hero.ray(hero.position+Vector3.UP,p).is_empty(): continue
		var t=hero.cam.unproject_position(p)
		panel(t.x-27,t.y,54,6,INK)
		panel(t.x-27,t.y,54*bot.hp/(45.0 if bot.ranged else 65.0),6,HOT)
		if bot==hero.target: draw_circle(t-Vector2(0,10),5,GOLD)
	if not core:
		for i in 4:
			var dir=Vector2.UP.rotated(PI*.5*i+(.78 if game.hit>0 else 0))
			var center=Vector2(x,y)
			draw_line(center+dir*6,center+dir*14,INK,4)
			draw_line(center+dir*6,center+dir*14,HOT if game.hit>0 else Color.WHITE,2)
	panel(37,h-119,326,82,GLASS,12)
	label(Vector2(62,h-82),"+",34,MINT,TITLE)
	for i in 2:
		var val=hero.health if i==0 else hero.stamina
		var b=h-98+24*i
		panel(93,b,185,13,INK,3)
		if val>0: panel(93,b,val*1.85,13,MINT if i==0 else GOLD,3)
		label(Vector2(292,b+13),str(ceili(val)),18)
	panel(48,h-165,175,38,GLASS,6)
	label(Vector2(61,h-139),("VIEW" if pad else "TAB")+"    /    %d von 12"%game.bag.size(),20,PALE)
	panel(w-408,h-119,360,82,GLASS,12)
	label(Vector2(w-378,h-80),"Last" if core else ("Brecher" if game.blade else "Karabiner"),25,Color.WHITE,TITLE)
	label(Vector2(w-377,h-54),"Y   WECHSEL" if pad else "Q   WECHSEL",16,PALE)
	for i in 2:
		var cd=[game.pulse,game.repair][i]
		var left=w-219+i*84
		label(Vector2(left,h-81),("%.0f s"%ceil(cd) if cd>0 else (["LB","←"] if pad else ["1","2"])[i]),24,GOLD if cd>0 else MINT,TITLE)
		label(Vector2(left,h-54),["Impuls","Heilen"][i],17)
	if game.prompt:
		panel(x-186,h-182,372,48,GLASS,8)
		var msg=game.prompt.replace("E ","X ").replace("G ","→ ") if pad else game.prompt
		label(Vector2(x-186,h-150),msg,22,Color.WHITE,TEXT,1,372)
		if game.extract>0: panel(x-186,h-136,372*game.extract/1.6,4,MINT)
	if game.alert_time>0:
		panel(x-255,116,510,43,GLASS,7)
		label(Vector2(x-255,145),game.alert,20,MINT,TEXT,1,510)
