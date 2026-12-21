extends Node3D
const Kit=preload("../world/kit.gd")
const U=Vector3.UP
const R=Vector3.RIGHT
const B=Vector3.BACK
const DARK=Color("142235")
const NAVY=Color("31475b")
const GOLD=Color("ffb01f")
const SUN=Color("ffdc60")
const RED=Color("e73a22")
const BLUE=Color("26dcd5")
const IVORY=Color("fff0cb")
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

func _ready():
	var k=Kit.new()
	k.lathe(Vector3.ZERO,[[.21,-.105,.145,0],[.236,-.02,.16,0],[.17,.16,.128,0],[.235,.413,.151,-.016],[.249,.493,.122,0],[.107,.557,.098,0]],GOLD)
	k.beam(U*.002,U*.086,.206,DARK,.196,12)
	k.box(Vector3(0,.044,-.19),Vector3(.102,.067,.025),IVORY)
	for d in [-1,1]:
		k.box(Vector3(d*.134,.338,-.144),Vector3(.057,.389,.036),DARK,B*-d*.14)
		k.box(Vector3(d*.137,.395,-.168),Vector3(.065,.067,.02),NAVY)
		k.box(Vector3(d*.213,.044,.03),Vector3(.095,.162,.188),NAVY)
		k.box(Vector3(d*.217,.075,.03),Vector3(.102,.033,.198),DARK)
	k.beam(U*.51,U*.585,.2,RED,.226,16)
	k.beam(U*.58,U*.634,.233,RED,.176,16)
	# Roll top pack, webbing, hard shell, triangular rescue insignia, radio
	k.lathe(B*.185,[[.132,.081,.094,0],[.19,.144,.146,0],[.19,.411,.146,0],[.15,.502,.123,0]],DARK,10)
	k.box(Vector3(0,.269,.32),Vector3(.302,.295,.042),Color("18777c"))
	k.box(Vector3(0,.326,.35),Vector3(.283,.11,.025),NAVY)
	for d in [-1,1]:
		k.box(Vector3(.124*d,.29,.368),Vector3(.027,.32,.022),DARK)
		k.box(Vector3(.124*d,.256,.387),Vector3(.039,.042,.014),IVORY)
		k.beam(Vector3(.184*d,.15,.198),Vector3(.184*d,.34,.198),.05,NAVY)
		k.beam(Vector3(.184*d,.28,.198),Vector3(.184*d,.32,.198),.052,BLUE)
		k.box(Vector3(d*.033,.295,.378),Vector3(.026,.119,.012),IVORY,B*d*.61)
	k.box(Vector3(0,.235,.378),Vector3(.129,.023,.013),IVORY)
	k.beam(Vector3(-.2,.46,.256),Vector3(.2,.46,.256),.074,RED,.074,12)
	for d in [-1,1]: k.beam(Vector3(.114*d,.46,.256),Vector3(.144*d,.46,.256),.078,DARK)
	k.beam(Vector3(.18,.31,.217),Vector3(.22,.766,.244),.01,DARK,.006)
	chest=k.place(self,U*.92)
	chest.name="Jacket"
	k=Kit.new()
	k.lathe(Vector3.ZERO,[[.137,-.187,.153,.008],[.209,-.118,.218,.019],[.237,.043,.249,.017],[.211,.149,.209,.029],[.14,.216,.151,.02],[.052,.233,.056,.02]],GOLD,16)
	k.oval(Vector3(0,-.006,-.131),Vector3(.222,.172,.158),DARK,16)
	k.oval(Vector3(0,.022,-.164),Vector3(.209,.112,.147),NAVY,16)
	k.oval(Vector3(0,.021,-.207),Vector3(.178,.068,.117),Color("0a2634"),14)
	for d in [-1,1]:
		k.oval(Vector3(d*.074,.02,-.31),Vector3(.018,.034,.011),BLUE,8)
		k.beam(R*.196*d,R*.247*d,.097,DARK)
		k.beam(R*.249*d,R*.262*d,.07,IVORY)
		k.beam(R*.263*d,R*.268*d,.038,RED)
	k.oval(Vector3(0,.123,-.193),Vector3(.236,.027,.154),SUN)
	k.box(Vector3(0,.043,.263),Vector3(.14,.038,.018),IVORY)
	head=k.place(chest,U*.789)
	k=Kit.new()
	k.box(Vector3(-.042,0,.191),Vector3(.128,.032,.43),RED,U*-.18)
	k.box(Vector3(-.079,0,.327),Vector3(.132,.037,.039),IVORY,U*-.18)
	tail=k.place(chest,Vector3(-.161,.558,.095))
	for d in [-1,1]:
		k=Kit.new()
		k.lathe(Vector3.ZERO,[[.092,-.325,.091,0],[.104,-.252,.103,0],[.102,-.075,.114,0],[.087,.031,.089,0],[.046,.078,.054,0]],GOLD)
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
		k.lathe(Vector3.ZERO,[[.089,-.432,.089,0],[.112,-.311,.116,0],[.135,-.096,.15,0],[.098,.041,.096,0]],NAVY)
		k.box(Vector3(.094*d,-.193,0),Vector3(.077,.17,.19),DARK)
		k.box(Vector3(.098*d,-.148,0),Vector3(.08,.034,.198),GOLD)
		var thigh=k.place(self,Vector3(.122*d,.92,0))
		k=Kit.new()
		k.beam(U*.041,-U*.36,.097,DARK,.071)
		k.oval(-B*.075,Vector3(.094,.114,.054),Color("456072"))
		k.beam(-U*.211,-U*.27,.099,GOLD)
		k.lathe(Vector3.ZERO,[[.102,-.498,.178,-.059],[.112,-.429,.178,-.057],[.098,-.381,.147,-.046],[.086,-.266,.091,0]],DARK)
		k.lathe(Vector3.ZERO,[[.113,-.511,.185,-.059],[.114,-.469,.184,-.059]],Color("905035"))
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
	air=lerpf(air,0 if ground else 1,amount)
	var stride=clampf(speed*.192,0,1)*(1-air)
	tree.set("parameters/blend_position",stride)
	recoil=maxf(0,recoil-dt*4)
	swing=maxf(0,swing-dt*2.7)
	var chop=sin(swing*PI)
	chest.rotation=Vector3(-speed*.028-.5*crouch,sin(gait)*stride*.11-chop*.74,0)
	head.rotation.x=.018*sin(clock*2)+speed*.018+pitch*.45
	tail.rotation=Vector3(.88-speed*.097+.12*sin(clock*7),-.48+.22*sin(clock*4),0)
	position.y=-crouch*.39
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
		a[0].rotation.x=lerpf(a[0].rotation.x,angle+(chop*1.96+recoil*.35 if i else 0),amount)
		a[0].rotation.z=d*(.133+air*.27)
		a[1].rotation.x=lerpf(a[1].rotation.x,.84 if raised else .4+.45*stride,amount)
	tool.visible=not hauling
	tool.rotation.x=pitch-a_angle() if aim else .08
func a_angle():
	return arms[1][0].rotation.x+arms[1][1].rotation.x
