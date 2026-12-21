extends Node3D
const Kit=preload("world/kit.gd")
const Drone=preload("actors/drone.gd")
const catalog=preload("world/salvage.tres")
const U=Vector3.UP
const R=Vector3.RIGHT
const B=Vector3.BACK
const EXIT=Vector3(-2,0,6)
const SHOP=Vector3(4.5,0,12)
const CORE=Vector3(1,.65,-33)
const MINT=Color("9cceb7")
const AMBER=Color("cda376")
const INK=Color("503c48")
@onready var hero=$Scout
@onready var world=$World
var drones=[]
var cargo=[]
var drops={}
var stash=[]
var bag=[]
var credits=0
var runs=0
var blade=false
var pulse=0.0
var repair=0.0
var shot=0.0
var extract=0.0
var hurt=0.0
var hit=0.0
var alert=""
var alert_time=0.0
var nearby=null
var prompt=""
var heavy
var benchmark=false
var profile=2
var args=OS.get_cmdline_user_args()
var hud
var clock=0.0
var sounds
var ring

func _ready():
	world.navigation()
	world.pollen()
	sounds=preload("world/sound.gd").new()
	add_child(sounds)
	if OS.has_feature("web") or OS.has_feature("mobile"): profile=1
	world.profile(profile)
	stations()
	expedition()
	hud=preload("ui/interface.gd").new()
	hud.setup(self)
	hud.open("play" if "--play" in args or "--bench" in args else "start")
	if args.size()>=4 and args[0]=="--bench":
		var runner=preload("benchmark.gd").new()
		add_child(runner)
		runner.configure(self,args)

func stations():
	var k=Kit.new()
	k.beam(U*.016,U*.054,1.76,INK,1.76,36)
	k.beam(U*.055,U*.06,1.56,MINT,1.56,36)
	k.beam(U*.061,U*.065,1.48,INK,1.48,36)
	for i in 3:
		for d in [-1,1]:
			k.box(Vector3(.23*d,.07,i*.37-.35),Vector3(.58,.01,.129),MINT,U*d*-.53)
	ring=k.place(self,EXIT)
	k=Kit.new()
	k.box(U*.6,Vector3(.62,1.2,1.25),INK)
	k.box(U*1.38,Vector3(.34,.62,.94),AMBER)
	k.box(U*1.38-R*.175,Vector3(.04,.44,.74),INK)
	for i in 3: k.box(U*(1.28+i*.1)-R*.2,Vector3(.015,.05,.54-i*.09),MINT)
	k.place(self,SHOP)
	world.wall(SHOP+U*.81,Vector3(.62,1.62,1.25))

func expedition():
	for obj in drones+cargo+drops.keys(): obj.queue_free()
	drones.clear()
	cargo.clear()
	drops.clear()
	for i in 26:
		var p=Vector3(1.48*(i%2*2-1),.05,-4-i*3.93)
		if i==7: p=Vector3(-4,.05,-31)
		if i>=19: p=Vector3(13+(i-19)*11,.05,-28)
		drop(p,i%10)
	for p in [Vector3(-11,0,-43),Vector3(12,0,-43),Vector3(40,0,-38),Vector3(-9,0,-75)]:
		drop(p,4)
	heavy=parcel(CORE)
	for i in 12:
		var pos=Vector3(1.8*(i%2*2-1),.15,-20-i*8)
		if i>7: pos=Vector3(14*(i-7),.15,-28)
		spawn_drone(pos,i)

func spawn_drone(pos,i):
	var bot=Drone.new()
	bot.create(self,pos,i%2==1,i)
	drones.append(bot)

func parcel(pos):
	var box=RigidBody3D.new()
	box.mass=12
	box.collision_layer=4
	box.collision_mask=15
	box.continuous_cd=true
	var shape=CollisionShape3D.new()
	shape.shape=BoxShape3D.new()
	shape.shape.size=Vector3(.86,.78,.76)
	box.add_child(shape)
	var k=Kit.new()
	k.box(Vector3.ZERO,Vector3(.81,.72,.69),INK)
	for d in [-1,1]:
		k.box(R*d*.33,Vector3(.138,.78,.76),AMBER)
		k.box(B*d*.35,Vector3(.436,.37,.025),Color("2e6177"))
		for j in 3: k.box(Vector3(0,j*.085-.085,d*.37),Vector3(.295,.043,.01),MINT)
	k.place(box)
	add_child(box)
	box.position=pos
	cargo.append(box)
	return box

func drop(pos,index):
	var k=Kit.new()
	k.beam(U*.02,U*.31,.239,INK,.23,6+index%4)
	k.beam(U*.25,U*.313,.246,AMBER,.246)
	k.beam(U*.321,U*.415,.17,MINT,.125)
	var token=k.place(self,pos)
	drops[token]=index

func message(text):
	alert=text
	alert_time=2.4

func safe():
	return hero.position.distance_to(Vector3(0,0,12))<12

func _physics_process(dt):
	if not hero.enabled: return
	clock+=dt
	sounds.walk(dt,hero)
	for bot in drones:
		bot.tick(dt)
		if bot.is_queued_for_deletion(): return
	if benchmark:
		for i in cargo.size():
			var body=cargo[i]
			var anchor=Vector3((i%10-4.5)*1.32,1.14,-18-floori(i/10)*1.57)
			var spring=(anchor-body.position)*92-body.linear_velocity*14
			body.apply_central_force(spring+Vector3(64*cos(3*clock+i),118+62*sin(clock*3+i),54*sin(i-3*clock)))
		return
	if hero.position.y< -1.6:
		defeat()
		return
	hurt=maxf(0,hurt-dt)
	hit=maxf(0,hit-dt)
	pulse=maxf(0,pulse-dt)
	repair=maxf(0,repair-dt)
	shot=maxf(0,shot-dt)
	alert_time=maxf(0,alert_time-dt)
	if safe(): hero.health=minf(100,hero.health+dt*7)
	if hero.carrying:
		var box=hero.carrying
		var goal=hero.position+U*1.04-hero.rig.basis.z*.87
		box.linear_velocity=((goal-box.position)*14).limit_length(10)
		box.angular_velocity=-box.rotation*6
		if hero.position.distance_to(box.position)>2.58 or Input.is_action_just_pressed("throw"): release()
	if Input.is_action_just_pressed("focus") or (Input.is_action_just_released("stick_press") and not hero.zoom_gesture):
		if is_instance_valid(hero.target): hero.target=null
		else:
			var best=27.0
			for enemy in drones:
				var dist=hero.position.distance_to(enemy.position)
				if dist<best and hero.ray(hero.position+U,enemy.position+U).is_empty():
					best=dist
					hero.target=enemy
	if not hero.carrying: combat()
	interactions(dt)

func release():
	if hero.carrying:
		hero.carrying.remove_collision_exception_with(hero)
		hero.carrying.gravity_scale=1
		hero.carrying=null

func interactions(dt):
	prompt=""
	nearby=null
	var dist=2.25
	for obj in drops.keys()+cargo:
		if obj==hero.carrying: continue
		var d=hero.position.distance_to(obj.position)
		if (d<dist or (obj==heavy and d<2.25)) and hero.ray(hero.position+U,obj.position+U*.32).is_empty():
			dist=d
			nearby=obj
	var at_exit=hero.position.distance_to(EXIT)<1.9
	var at_shop=hero.position.distance_to(SHOP)<2
	if at_exit and (bag or hero.carrying):
		prompt="E halten   /   Beute sichern"
		if Input.is_action_pressed("use"):
			extract+=dt
			if extract>=1.6: finish()
			return
	elif at_shop and not hero.carrying:
		prompt="E   /   Handelsstation"
		if Input.is_action_just_pressed("use") and hud: hud.open("shop")
	elif nearby and not hero.carrying:
		prompt="E   /   "+(catalog.items[drops[nearby]] if nearby in drops else "Reaktorkern tragen")
		if Input.is_action_just_pressed("use"): take(nearby)
	elif hero.carrying: prompt="G   /   Kern absetzen"
	extract=0

func take(obj):
	hero.rig.reach=.42
	sounds.play_fx("chime")
	if obj in drops:
		if bag.size()>=12:
			message("Rucksack voll")
			return
		bag.append(drops[obj])
		message("+  "+catalog.items[drops[obj]])
		drops.erase(obj)
		obj.queue_free()
	else:
		hero.carrying=obj
		obj.gravity_scale=0
		obj.add_collision_exception_with(hero)

func finish():
	sounds.play_fx("chime")
	stash.append_array(bag)
	if hero.carrying: stash.append(10)
	runs+=1
	reset_run()
	message("Bergung gesichert   /   Verkauf am Handelsterminal")

func defeat():
	reset_run()
	message("Signal verloren   /   Ungesicherte Beute verloren")

func reset_run():
	release()
	bag.clear()
	hero.target=null
	hero.position=Vector3(0,.1,12)
	hero.velocity=Vector3.ZERO
	hero.health=100
	hero.stamina=100
	hero.mantling=0
	hero.dodge=0
	hero.slide=0
	extract=0
	expedition()

func sell():
	for index in stash: credits+=catalog.prices[index]
	stash.clear()

func combat():
	if Input.is_action_just_pressed("weapon"):
		blade=not blade
		hero.rig.equip(blade)
	if Input.is_action_just_pressed("pulse") and pulse<=0:
		sounds.play_fx("arc")
		pulse=8
		blast(hero.position+U*.33)
		for bot in drones.duplicate():
			if hero.position.distance_to(bot.position)<8:
				bot.stun=2.7
				bot.damage(28)
	if Input.is_action_just_pressed("repair") and repair<=0 and hero.health<100:
		repair=15
		hero.health=minf(100,hero.health+45)
		message("+45   /   Reparatur")
	var fire=Input.is_action_pressed("fire") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or Input.get_joy_axis(0,JOY_AXIS_TRIGGER_RIGHT)>.3
	if fire and shot<=0: attack()

func attack():
	shot=.49 if blade else .173
	if blade:
		sounds.play_fx("arc")
		hero.rig.swing=1
		for bot in drones.duplicate():
			var delta=bot.position-hero.position
			if delta.length()<2.78 and delta.normalized().dot(-hero.rig.basis.z)>-.12 and hero.ray(hero.position+U,bot.position+U).is_empty():
				bot.damage(42)
				hit=.18
	else:
		sounds.play_fx("shot")
		hero.rig.recoil=1
		hero.shooting=.44
		var cam=hero.cam
		var start=cam.global_position
		var goal=start-cam.basis.z*90
		var impact=hero.ray(start,goal,13)
		if impact: goal=impact.position
		var muzzle=hero.position+U*1.37+hero.rig.basis.x*.29
		var direct=hero.ray(muzzle,goal+(goal-muzzle).normalized()*.1,13)
		if direct:
			goal=direct.position
			if direct.collider in drones:
				direct.collider.damage(24)
				hit=.13
		trace(muzzle,goal,MINT)

func hostile_attack(enemy):
	if benchmark or safe(): return
	if enemy.ranged: trace(enemy.position+U,hero.position+U,Color.ORANGE_RED)
	if hero.dodge<=0:
		hero.health-=9 if enemy.ranged else 13
		hurt=.32
		sounds.play_fx("hit")
		if hero.health<=0: defeat()

func scrap(bot):
	drones.erase(bot)
	drop(bot.position,3)
	hit=.25

func trace(a,b,col):
	var k=Kit.new()
	k.beam(a,b,.021,col,.014,5)
	var fx=k.place(self)
	get_tree().create_timer(.083,false).timeout.connect(fx.queue_free)

func blast(p):
	var k=Kit.new()
	for i in 48:
		k.beam(R.rotated(U,TAU*i/48),R.rotated(U,TAU*(i+1)/48),.016,MINT,.016,4)
	var fx=k.place(self,p)
	var tween=create_tween()
	tween.tween_property(fx,"scale",Vector3.ONE*8,.34)
	tween.tween_callback(fx.queue_free)
