extends Control
const TITLE=preload("barlowcondensed-BarlowCondensed-ExtraBoldItalic.ttf")
const TEXT=preload("barlow-Barlow-SemiBold.ttf")
const INK=Color("0c1e30")
const GLASS=Color("0b1c2edb")
const PALE=Color("d9edf2")
const MINT=Color("5af4cb")
const GOLD=Color("ffcc4c")
const HOT=Color("ff6145")
var game
var hero
var mode="play"
var back="play"
var choices=[]
var selected=0
var areas=[]
var pad=false

func setup(parent):
	game=parent
	hero=game.hero
	process_mode=Node.PROCESS_MODE_ALWAYS
	var canvas=CanvasLayer.new()
	parent.add_child(canvas)
	canvas.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func open(screen):
	selected=0
	if screen=="options" or screen=="controls": back=mode
	mode=screen
	areas.clear()
	match mode:
		"start": choices=["Expedition starten","Einstellungen","Steuerung","Beenden"]
		"pause": choices=["Fortsetzen","Einstellungen","Steuerung","Beenden"]
		"bag": choices=["Zurück"]
		"shop": choices=["Alles verkaufen","Zurück"]
		"options": choices=["Grafik","Empfindlichkeit","Schulterkamera","Kameraseite","Zurück"]
		"controls": choices=["Zurück"]
		_: choices=[]
	game.get_tree().paused=mode!="play"
	hero.enabled=mode=="play"
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if hero.enabled else Input.MOUSE_MODE_VISIBLE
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
		elif mode in ["options","controls"]: open(back)
		elif mode!="start": open("play")
		return
	if e.is_action_pressed("bag") and mode in ["play","bag"]:
		open("bag" if mode=="play" else "play")
		return
	if mode=="play": return
	if e.is_action_pressed("ui_down"): selected=(selected+1)%choices.size()
	if e.is_action_pressed("ui_up"): selected=posmod(selected-1,choices.size())
	if e.is_action_pressed("ui_accept"): choose(1)
	elif mode=="options" and e.is_action_pressed("ui_left"): choose(-1)
	elif mode=="options" and e.is_action_pressed("ui_right"): choose(1)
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
		_: open(back if mode in ["options","controls"] else "play")

func _process(_dt):
	if mode=="play": queue_redraw()

func label(pos,text,px,color=Color.WHITE,font=TEXT,align=HORIZONTAL_ALIGNMENT_LEFT,w=-1):
	draw_string(font,pos,text,align,w,px,color)

func panel(x,y,w,h,color,skew=0):
	draw_colored_polygon(PackedVector2Array([Vector2(x+skew,y),Vector2(x+w+skew,y),Vector2(x+w,y+h),Vector2(x,y+h)]),color)

func _draw():
	if mode=="play": draw_hud()
	else: menu()

func menu():
	areas.clear()
	var start=mode=="start"
	var wide=mode in ["controls","bag","shop"]
	var x=94.0
	var w=586.0 if wide else 454.0
	var y=size.y*.5-252
	if not start: panel(0,0,size.x,size.y,Color("07152688"))
	panel(-128,0,w+304,size.y,Color("091e30ef"),114)
	panel(w+178,0,6,size.y,GOLD,114)
	panel(x,y-38,42,7,MINT,3)
	label(Vector2(x+58,y-28),"K Ü S T E N S E K T O R     /     0 7",17,MINT)
	if start:
		label(Vector2(x-3,y+68),"SALVAGE",126,Color.WHITE,TITLE)
		label(Vector2(x-3,y+179),"WORLD",148,GOLD,TITLE)
		label(Vector2(x+4,y+222),"Explore.    Salvage.    Rebuild.",25,PALE)
		y+=272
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
		var b=y+i*65
		areas.append(Rect2(x,b,w,55))
		panel(x,b,w,54,GOLD if active else Color("20394c"),8)
		label(Vector2(x+23,b+36),choices[i],23,INK if active else Color.WHITE)
		var value="›" if active else ""
		if mode=="options" and i<4:
			value="‹  "+[["Low","Medium","High","Ultra"][game.profile],"%.1f"%hero.sensitivity,"An" if hero.shoulder else "Aus","Rechts" if hero.side>0 else "Links"][i]+"  ›"
		label(Vector2(x,b+36),value,23,INK if active else MINT,TEXT,2,w-18)
	label(Vector2(x,size.y-35),"DELTA   /   FELDTEST     +     GODOT  4.8",16,Color("83a6b5"))

func draw_hud():
	var x=size.x*.5
	var y=size.y*.5
	var h=size.y
	var w=size.x
	if game.hurt>0: draw_rect(Rect2(0,0,w,h),Color(1,.18,.07,game.hurt*.46))
	var safe=game.safe()
	panel(38,32,260,59,GLASS,9)
	panel(38,32,6,59,MINT if safe else GOLD,9)
	var place="HAFEN  07" if safe else ("PUMPWERK" if hero.position.x>20 else ("ALTSTADT" if hero.position.z< -36 else "KÜSTENWEG"))
	label(Vector2(62,70),place,32,Color.WHITE,TITLE)
	panel(38,94,100,30,MINT if safe else GOLD,4)
	label(Vector2(52,116),"SICHER" if safe else "RISIKO",18,INK)
	var core=hero.carrying!=null
	var obj=game.EXIT if core else game.heavy.position
	panel(w-343,32,298,80,GLASS,12)
	label(Vector2(w-315,64),"KERN SICHERN" if core else "REAKTORKERN BERGEN",24,GOLD,TITLE)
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
	label(Vector2(w-378,h-80),"LAST" if core else ("BRECHER" if game.blade else "KARABINER"),29,Color.WHITE,TITLE)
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
