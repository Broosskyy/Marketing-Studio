extends Node3D
const Kit=preload("../world/kit.gd")
const U=Vector3.UP
const R=Vector3.RIGHT
const B=Vector3.BACK
const DARK=Color("403340")
const NAVY=Color("70647e")
const GOLD=Color("64867a")
const SUN=Color("dcb582")
const RED=Color("ad6258")
const BLUE=Color("e6c997")
const IVORY=Color("f1dbb9")
var chest
var head
var arms=[]
var legs=[]
var tool
var tail
var tree=AnimationTree.new()
var clock=0.0
var gait=0.0
var recoil=0.0
var swing=0.0
var air=0.0
var reach=0.0
var landing=0.0
var was_grounded=true

func _ready():
	var k=Kit.new()
	k.lathe(Vector3.ZERO,[[.21,-.105,.145,0],[.236,-.02,.16,0],[.17,.16,.128,0],[.235,.413,.151,-.016],[.249,.493,.122,0],[.107,.557,.098,0]],GOLD,16,true)
	k.beam(U*.002,U*.086,.206,DARK,.196,12)
	k.box(Vector3(0,.044,-.19),Vector3(.102,.067,.025),IVORY)
	for d in [-1,1]:
		k.box(Vector3(d*.134,.338,-.144),Vector3(.057,.389,.036),DARK,B*-d*.14)
		k.box(Vector3(d*.137,.395,-.168),Vector3(.065,.067,.02),NAVY)
		k.box(Vector3(d*.213,.044,.03),Vector3(.095,.162,.188),NAVY)
		k.box(Vector3(d*.217,.075,.03),Vector3(.102,.033,.198),DARK)
	k.beam(U*.51,U*.585,.2,RED,.226,16)
	k.beam(U*.58,U*.634,.233,RED,.176,16)
	# Waxed canvas bedroll, leather satchel and brass compass.
	k.sculpt(Vector3(0,.29,.238),Vector3(.191,.21,.128),Color("8f6853"),14,9)
	k.sculpt(Vector3(0,.385,.30),Vector3(.197,.101,.078),Color("bc9371"),14,7)
	k.beam(Vector3(-.233,.47,.252),Vector3(.223,.47,.25),.086,RED,.086,16)
	for side in [-1,1]:
		k.box(Vector3(side*.103,.302,.35),Vector3(.038,.24,.066),DARK)
		k.box(Vector3(side*.103,.286,.389),Vector3(.058,.05,.017),SUN)
		k.beam(Vector3(side*.129,.47,.25),Vector3(side*.164,.47,.25),.091,DARK)
	k.beam(Vector3(.048,.205,.358),Vector3(.048,.205,.388),.071,SUN,.071,20)
	k.beam(Vector3(.048,.205,.388),Vector3(.048,.205,.399),.054,IVORY,.054,20)
	k.box(Vector3(.048,.205,.406),Vector3(.014,.073,.012),RED,B*.47)
	chest=k.place(self,U*.92)
	chest.name="Jacket"
	k=Kit.new()
	var skin = Color("c18870")
	var hair = Color("462c36")
	k.sculpt(Vector3(0,-.013,-.009),Vector3(.138,.176,.136),skin,20,14)
	k.sculpt(Vector3(0,-.087,-.092),Vector3(.097,.093,.069),skin.lightened(.08),18,10)
	k.sculpt(Vector3(0,-.043,-.147),Vector3(.030,.042,.032),skin.lightened(.16),12,8)
	k.sculpt(Vector3(0,.067,.041),Vector3(.163,.138,.143),hair,20,11)
	for j in 6:
		k.sculpt(Vector3(-.114+j*.039,.098-j*.014,-.071),
			Vector3(.043,.061,.092),hair.lightened(.035+.01*j),10,7)
	for side in [-1,1]:
		k.sculpt(Vector3(side*.131,-.057,0),Vector3(.031,.049,.026),skin,12,8)
		k.sculpt(Vector3(side*.060,-.023,-.137),Vector3(.034,.018,.019),IVORY,12,8)
		k.sculpt(Vector3(side*.058,-.023,-.155),Vector3(.013,.014,.006),Color("503544"),12,8)
		k.beam(Vector3(side*.035,.02,-.141),Vector3(side*.089,.024,-.124),.008,hair,.008,5)
	k.beam(Vector3(-.024,-.103,-.147),Vector3(.025,-.103,-.147),.004,Color("824b4d"),.004,5)
	k.sculpt(Vector3(.088,.094,.172),Vector3(.079,.091,.069),hair,15,10)
	k.sculpt(Vector3(.109,.015,.201),Vector3(.064,.102,.056),hair,13,9)
	k.beam(Vector3(.099,.06,.198),Vector3(.099,.074,.198),.069,SUN,.069,10)
	head=k.place(chest,U*.744)
	k=Kit.new()
	for i in 7:
		var z = float(i)*.07
		var width = .138*(1.0-float(i)*.09)
		var left = Vector3(-width*.5-sin(z*4)*.09, -.12*z, z)
		var right = left + R*width
		var next = Vector3(-width*.47-sin((z+.07)*4)*.09, -.12*(z+.07), z+.07)
		var next_right = next+R*(width-.012)
		k.quad(left,next,next_right,right,RED.lightened(i*.019))
		k.quad(left,right,next_right,next,RED.darkened(.11))
	tail=k.place(chest,Vector3(-.13,.558,.095))
	for d in [-1,1]:
		k=Kit.new()
		k.lathe(Vector3.ZERO,[[.092,-.325,.091,0],[.104,-.252,.103,0],[.102,-.075,.114,0],[.087,.031,.089,0],[.046,.078,.054,0]],GOLD,16,true)
		k.beam(-U*.19,-U*.14,.113,IVORY)
		k.beam(-U*.32,-U*.267,.102,RED)
		var upper=k.place(chest,Vector3(.255*d,.462,0))
		k=Kit.new()
		k.beam(U*.035,-U*.26,.094,NAVY,.068)
		k.beam(-U*.145,-U*.204,.089,DARK)
		k.oval(-U*.287,Vector3(.082,.097,.083),DARK)
		k.box(Vector3(d*.084,-.127,0),Vector3(.025,.079,.102),BLUE)
		var fore=k.place(upper,-U*.302)
		arms.append([upper,fore])
		k=Kit.new()
		k.lathe(Vector3.ZERO,[[.089,-.432,.089,0],[.112,-.311,.116,0],[.135,-.096,.15,0],[.098,.041,.096,0]],NAVY,16,true)
		k.box(Vector3(.094*d,-.193,0),Vector3(.077,.17,.19),DARK)
		k.box(Vector3(.098*d,-.148,0),Vector3(.08,.034,.198),GOLD)
		var thigh=k.place(self,Vector3(.122*d,.92,0))
		k=Kit.new()
		k.beam(U*.041,-U*.36,.097,DARK,.071)
		k.sculpt(-B*.075,Vector3(.094,.114,.054),Color("917464"),12,8)
		k.beam(-U*.211,-U*.27,.099,GOLD)
		k.lathe(Vector3.ZERO,[[.102,-.498,.178,-.059],[.112,-.429,.178,-.057],[.098,-.381,.147,-.046],[.086,-.266,.091,0]],DARK,16,true)
		k.lathe(Vector3.ZERO,[[.113,-.511,.185,-.059],[.114,-.469,.184,-.059]],Color("82594c"),16,true)
		k.box(Vector3(0,-.358,.085),Vector3(.096,.048,.03),RED)
		legs.append([thigh,k.place(thigh,-U*.402)])
	equip(false)
	animate()

func equip(blade):
	if tool: tool.queue_free()
	var k=Kit.new()
	if blade:
		k.beam(B*.19,-B*.67,.028,DARK)
		k.box(Vector3(0,.059,-.586),Vector3(.066,.283,.18),RED,R*.23)
		k.box(Vector3(0,.21,-.557),Vector3(.074,.05,.255),IVORY,R*.23)
	else:
		k.box(Vector3(0,.121,-.126),Vector3(.101,.126,.42),NAVY)
		k.box(Vector3(0,.145,-.191),Vector3(.105,.066,.296),IVORY)
		k.beam(Vector3(0,.12,-.295),Vector3(0,.12,-.539),.044,DARK)
		k.beam(Vector3(0,.12,-.456),Vector3(0,.12,-.524),.06,RED)
		k.box(Vector3(0,.185,-.07),Vector3(.073,.056,.111),DARK)
		k.box(Vector3(0,.19,-.011),Vector3(.056,.026,.008),BLUE)
		k.box(Vector3(0,.028,-.161),Vector3(.067,.151,.096),GOLD)
	tool=k.place(arms[1][1],-U*.294)

func animate():
	var player=AnimationPlayer.new()
	add_child(player)
	var library=AnimationLibrary.new()
	var blend=AnimationNodeBlendSpace1D.new()
	for i in 2:
		var clip=Animation.new()
		clip.length=2.4 if i==0 else .6
		clip.loop_mode=Animation.LOOP_LINEAR
		var track=clip.add_track(Animation.TYPE_POSITION_3D)
		clip.track_set_path(track,"Jacket")
		for j in 9: clip.position_track_insert_key(track,j*clip.length/8,U*(.92+sin(j*PI/4*(1+i))*(.012+i*.024)))
		var key=["Idle","Stride"][i]
		library.add_animation(key,clip)
		var node=AnimationNodeAnimation.new()
		node.animation=key
		blend.add_blend_point(node,i,-1,key)
	player.add_animation_library("",library)
	add_child(tree)
	tree.anim_player=tree.get_path_to(player)
	tree.tree_root=blend
	tree.active=true

func update(dt,speed,ground,crouch,aim,pitch,hauling):
	var amount=1-exp(-14*dt)
	clock+=dt
	gait+=dt*(4.6+speed*1.25)
	if ground and not was_grounded: landing=.24
	was_grounded=ground
	landing=maxf(0,landing-dt)
	reach=maxf(0,reach-dt)
	air=lerpf(air,0 if ground else 1,amount)
	var stride=clampf(speed*.192,0,1)*(1-air)
	tree.set("parameters/blend_position",stride)
	recoil=maxf(0,recoil-dt*4)
	swing=maxf(0,swing-dt*2.7)
	var chop=sin(swing*PI)
	chest.rotation=Vector3(-speed*.028-.5*crouch,sin(gait)*stride*.11-chop*.74,0)
	head.rotation.x=.018*sin(clock*2)+speed*.018+pitch*.45
	tail.rotation=Vector3(.88-speed*.097+.12*sin(clock*7),-.48+.22*sin(clock*4),0)
	position.y=-crouch*.39-sin(PI*landing/.24)*.115-sin(PI*reach/.42)*.12
	for i in 2:
		var d=i*2-1
		var step=sin(gait)*stride*d
		var flex=maxf(0,cos(gait)*d)*stride
		var a=arms[i]
		var l=legs[i]
		l[0].rotation=Vector3(step*.72+.24*stride+air*(.56+.43*d)+crouch*1.24,0,.052*d)
		l[1].rotation.x=-.06-.94*flex-air*.76-crouch*1.42
		var raised=aim or hauling
		var angle=.75+pitch if raised else -.49*step-.113
		a[0].rotation.x=lerpf(a[0].rotation.x,angle+sin(PI*reach/.42)*.82+(chop*1.96+recoil*.35 if i else 0),amount)
		a[0].rotation.z=d*(.133+air*.27)
		a[1].rotation.x=lerpf(a[1].rotation.x,.84 if raised else .4+.45*stride,amount)
	tool.visible=not hauling
	tool.rotation.x=pitch-a_angle() if aim else .08
func a_angle():
	return arms[1][0].rotation.x+arms[1][1].rotation.x
