extends CharacterBody3D
const Kit=preload("../world/kit.gd")
const U=Vector3.UP
const B=Vector3.BACK
const R=Vector3.RIGHT
const BLACK=Color("202234")
const SHELL=Color("8d6a64")
const LIGHT=Color("dcac85")
var ranged=false
var hp=65
var home
var brain=0.0
var cooldown=1.1
var flash=.0
var chasing=false
var sight=false
var visual
var route=Vector3.ZERO
var game
var serial=0
var elapsed=.0
var stun=0.0

func create(parent,pos,gun,index):
	serial=index
	game=parent
	ranged=gun
	home=pos
	collision_layer=8
	collision_mask=1|2|8|4
	var collider=CollisionShape3D.new()
	var shape=CapsuleShape3D.new()
	shape.radius=.51
	shape.height=1.29
	collider.shape=shape
	add_child(collider)
	collider.position.y=.66
	var k=Kit.new()
	k.oval(Vector3.ZERO,Vector3(.53,.43,.58),BLACK)
	k.beam(B*.11,-B*.54,.5,SHELL,.39,10)
	k.beam(-B*.55,-B*.62,.34,BLACK)
	k.beam(-B*.62,-B*.65,.22,LIGHT)
	k.beam(-B*.65,-B*.66,.13,Color("ffdc86"))
	for d in [-1,1]:
		var p=R*.54*d
		k.oval(p,Vector3(.21,.32,.49),LIGHT if gun else Color("a87563"))
		if gun:
			k.beam(p-U*.3,p-U*.12,.152,BLACK,.18)
			k.beam(p-U*.42,p-U*.31,.11,LIGHT,.15)
			k.beam(p+U*.17,p+U*.65+R*d*.17,.063,BLACK,.021)
		else:
			k.beam(p,p+R*.29*d-U*.22,.104,BLACK)
			k.beam(p+R*.29*d-U*.22,p+R*.22*d-B*.64-U*.45,.129,SHELL,.017)
			k.beam(p-U*.26,p-U*.59,.186,BLACK)
			k.beam(p-U*.51,p-U*.59,.191,LIGHT)
	visual=k.place(self)
	parent.add_child(self)
	position=pos
	brain=index%11*.018
	if gun: hp=45

func damage(amount):
	hp-=amount
	flash=.12
	chasing=true
	if hp<=0:
		game.scrap(self)
		queue_free()

func tick(dt):
	elapsed+=dt
	flash=maxf(0,flash-dt)
	stun=maxf(0,stun-dt)
	cooldown-=dt
	visual.position.y=1.14+.16*sin(elapsed*3+serial) if ranged else .67+.053*sin(elapsed*10)
	visual.rotation.z=flash*3+sin(elapsed*4)*.058
	visual.scale=Vector3.ONE*(1+flash)
	var hero=game.hero
	var dist=hero.position.distance_to(position)
	if dist>52 and not game.benchmark: return
	brain-=dt
	if brain<=0:
		brain=.22
		chasing=(dist<(28 if chasing else 18) and not game.safe()) or game.benchmark
		var goal=hero.position if chasing else home+R*sin(elapsed*.47+serial)*2.5
		sight=chasing and hero.ray(position+U,hero.position+U,1).is_empty()
		var nav=get_world_3d().navigation_map
		route=goal
		if not sight and NavigationServer3D.map_get_iteration_id(nav)>0:
			var path=NavigationServer3D.map_get_path(nav,position,goal,true)
			if path.size()>1: route=path[1]
	var way=route-position
	way.y=0
	var attacking=sight and dist<(12 if ranged else 1.83)
	if attacking: way=hero.position-position
	if way.length()>.12: rotation.y=lerp_angle(rotation.y,atan2(-way.x,-way.z),minf(1,dt*9))
	if attacking and cooldown<=0 and stun<=0 and hero.ray(position+U,hero.position+U).is_empty():
		cooldown=2.2 if ranged else 1.28
		game.hostile_attack(self)
	var speed=(2.65 if ranged else 3.92) if chasing else 1.05
	velocity=way.normalized()*(0 if attacking or stun>0 or way.length()<.23 else speed)+U*(velocity.y-22*dt)
	move_and_slide()
