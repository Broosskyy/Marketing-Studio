extends Node3D
const Kit=preload("kit.gd")
const U=Vector3.UP
const R=Vector3.RIGHT
const B=Vector3.BACK
const INK=Color("213344")
const CREAM=Color("fff1c8")
const PAINT=Color("f45a32")
const AQUA=Color("37dcc2")
const METAL=Color("3a6175")
const GOLD=Color("ffb733")
var rng=RandomNumberGenerator.new()
var sun=DirectionalLight3D.new()
var env=Environment.new()
var grass=[]

var wind=ShaderMaterial.new()
var solids=[]
var sectors={}
var blades=[]
var time=0.0

func _ready():
	rng.seed=401
	wind.shader=preload("foliage.gdshader")
	atmosphere()
	terrain()
	build()
	grow()

func _process(dt):
	time+=dt
	for rotor in blades: rotor.rotation.z=time*0.52

func atmosphere():
	var sky=ProceduralSkyMaterial.new()
	sky.sky_top_color=Color("187cca")
	sky.sky_horizon_color=Color("abe2ee")
	sky.ground_horizon_color=Color("d4ecd9")
	sky.sky_curve=0.21
	env.sky=Sky.new()
	env.sky.sky_material=sky
	env.background_mode=Environment.BG_SKY
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("94b9ed")
	env.ambient_light_energy=0.69
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_white=4
	env.fog_enabled=true
	env.fog_light_color=Color("a7dbef")
	env.fog_density=.0031
	env.fog_sky_affect=.07
	env.adjustment_enabled=true
	env.adjustment_saturation=1.19
	var w=WorldEnvironment.new()
	w.environment=env
	add_child(w)
	sun.rotation_degrees=Vector3(-49,24,0)
	sun.light_color=Color("ffe1b3")
	sun.light_energy=2.45
	sun.shadow_enabled=true
	sun.shadow_bias=.072
	sun.shadow_normal_bias=1.5
	add_child(sun)
	var distant=Kit.new()
	for i in 58:
		var p=B.rotated(U,i*2.4)*rng.randf_range(155,290)
		var h=rng.randf_range(16,54)
		distant.lathe(p,[[67,-15,47,0],[39,h*.52,29,4],[12,h,12,12]],Color("517888"),7)
		if i%2==0:
			for j in 6:
				distant.oval(p+Vector3(j*10,43+rng.randf_range(0,14),0),Vector3(23,11,15),Color("fffdf0"),7)
	distant.place(self).cast_shadow=0

func height(x,z):
	var hills=smoothstep(18,46,abs(x))*smoothstep(20,40,abs(z+27) if x>0 else 80.0)
	var base=hills*(4+3*sin(.082*x+.05*z)+3*cos(z*.14))
	if x>0: base*=smoothstep(12,35,abs(z+28))
	return base-14*smoothstep(36,65,-x+sin(z*.12)*4)

func terrain():
	var land=Kit.new()
	for x in range(-126,126,2):
		for z in range(-126,126,2):
			var color=Color("73ac54").lerp(Color("aec549"),.48+.22*sin(x*.61+z*.15)+.22*cos(z*.29)+rng.randf_range(-.08,.08))
			if x< -45: color=Color("edc98d")
			land.quad(Vector3(x,height(x,z),z),Vector3(x,height(x,z+2),z+2),Vector3(x+2,height(x+2,z+2),z+2),Vector3(x+2,height(x+2,z),z),color)
	var ground=land.place(self)
	ground.create_trimesh_collision()
	for i in [-1,1]:
		wall(Vector3(i*125,6,0),Vector3(1,38,252))
		wall(Vector3(0,6,i*125),Vector3(252,38,1))
	var water=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(490,490)
	plane.subdivide_width=150
	plane.subdivide_depth=150
	var surf=ShaderMaterial.new()
	surf.shader=preload("water.gdshader")
	plane.material=surf
	water.mesh=plane
	water.position.y=-1.85
	add_child(water)
	var road=Kit.new()
	for i in range(-124,116,4):
		var village=i>=-4 and i<32
		var col=Color("daaa74") if village else Color("697480")
		road.box(Vector3(0,-.045,i+2),Vector3(6,.12,4),col.lightened(rng.randf_range(0,.06)))
		if not village:
			for side in [-1,1]:
				road.box(Vector3(.13*side,.019,i+2),Vector3(.07,.006,2.4),GOLD)
				road.box(Vector3(2.75*side,.019,i+2),Vector3(.09,.006,3.98),CREAM)
		for j in 29:
			var p=Vector3(rng.randf_range(-3.1,3.1),.023,i+rng.randf()*4)
			var r=rng.randf_range(.04,.31)
			road.box(p,Vector3(r,.004,r*.45),col.darkened(rng.randf_range(-.15,.16)),U*rng.randf())
	road.box(Vector3(46,-.07,-28),Vector3(100,.16,7),Color("978a70"))
	road.place(self).cast_shadow=0

func wall(p,s,angle:=0.0):
	var shape=CollisionShape3D.new()
	var slab=BoxShape3D.new()
	slab.size=s
	shape.shape=slab
	var cell=(p/14).floor()
	if not sectors.has(cell):
		sectors[cell]=StaticBody3D.new()
		add_child(sectors[cell])
	sectors[cell].add_child(shape)
	solids.append(shape)
	shape.position=p
	shape.rotation.y=angle
	if s.y>1.9 and minf(s.x,s.z)>.1:
		var occ=OccluderInstance3D.new()
		var occluder=BoxOccluder3D.new()
		occluder.size=s*.95
		occ.occluder=occluder
		add_child(occ)
		occ.transform=shape.transform

func tree(tone):
	var wood=Kit.new()
	var crown=Kit.new()
	var far=Kit.new()
	var fork=Vector3(.28,2.8,0)
	wood.beam(Vector3(0,-.35,0),fork,.38,Color("684649"),.22)
	for i in 7:
		var tip=fork+Vector3(1.7,1.3,0).rotated(U,i*2.4)*rng.randf_range(.7,1.55)
		if i==6: tip=Vector3(0,6,0)
		wood.beam(fork-U*.53,tip,.18,Color("81534a"),.065,6)
		crown.oval(tip,Vector3(1.85,1.38,1.76),tone.lightened(rng.randf_range(0,.16)),8)
		far.oval(tip,Vector3(2.26,1.74,2.12),tone.lightened(.12),6)
		for j in 3:
			crown.oval(tip+Vector3(1.34,.48,0).rotated(U,j*1.6+i),Vector3(1.06,.87,1.12),tone.lightened(rng.randf_range(.06,.27)),6)
	return [wood.mesh(),crown.mesh(wind,true),far.mesh(wind)]

func scatter(m,items,limit=0):
	if items.is_empty(): return null
	var inst=MultiMeshInstance3D.new()
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.mesh=m
	mm.instance_count=items.size()
	for i in items.size(): mm.set_instance_transform(i,items[i])
	inst.multimesh=mm
	add_child(inst)
	if limit:
		inst.visibility_range_end=limit
		inst.cast_shadow=0
		grass.append(inst)
	return inst

func grow():
	var trees=[]
	var groups=[[],[],[]]
	for color in [Color("228358"),Color("7cb332"),Color("ee7436")]: trees.append(tree(color))
	var rock=Kit.new()
	rock.lathe(Vector3.ZERO,[[.8,-.4,.74,0],[.96,.29,.85,0],[.57,.82,.59,.12],[.26,.9,.29,.16]],Color("6d7886"),7)
	var rocks=[]
	for i in 694:
		var x=rng.randf_range(-52,121)
		var z=rng.randf_range(-121,121)
		if i<8:
			x=[-5,6,-6,7,5,-11,15,-9][i]
			z=[5,-4,-12,16,-22,14,-11,-33][i]
		elif abs(x)<5 or (x>0 and abs(z+28)<15) or (abs(x)<19 and (z< -32 or (z>0 and z<29))): continue
		var p=Vector3(x,height(x,z),z)
		if p.y< -1.9: continue
		var size=rng.randf_range(.66,1.56)
		var t=Transform3D(Basis(U,i*2.39).scaled(Vector3.ONE*size),p)
		if i%4==3 and i>8:
			rocks.append(t)
			wall(p+U*size*.24,Vector3(1.22,1,1.22)*size,i*2.39)
		else:
			groups[i%3 if i%7==2 else i%2].append(t)
			wall(p+U*size*1.6,Vector3(.46,3.45,.46)*size)
	for i in 3:
		scatter(trees[i][0],groups[i])
		var chunks={}
		for t in groups[i]:
			var cell=(t.origin/32).floor()
			if not cell in chunks: chunks[cell]=[]
			chunks[cell].append(t)
		for group in chunks.values():
			var near=scatter(trees[i][1],group)
			near.visibility_range_end=49
			var far=scatter(trees[i][2],group)
			far.visibility_range_begin=49
			far.visibility_range_end=185
			far.cast_shadow=0
	scatter(rock.mesh(),rocks)
	var tuft=Kit.new()
	for i in 10:
		var p=Vector3(rng.randf_range(-.54,.54),0,rng.randf_range(-.5,.5))
		var a=R.rotated(U,i*2.4)
		var b=p+U*rng.randf_range(.14,.46)+a.cross(U)*.14
		tuft.tri(p-a*.055,p+a*.055,b,Color("82bc35").lerp(Color("dbe84f"),rng.randf()))
	var flower=Kit.new()
	for i in 6:
		var p=Vector3(.27,.0,.0).rotated(U,i*2.4)
		var b=p+U*rng.randf_range(.24,.57)
		flower.beam(p,b,.012,Color("598832"),.007,3)
		flower.beam(b,b+U*.082,.025,CREAM if i%2 else GOLD,.084,5)
	var bush=Kit.new()
	for i in 5: bush.oval(Vector3(.62,.31,.0).rotated(U,i*2.4),Vector3(.55,rng.randf_range(.42,.88),.56),Color("369447").lightened(rng.randf()*.25),6)
	var meshes=[tuft.mesh(wind),flower.mesh(wind),bush.mesh(wind)]
	for xx in range(-60,120,20):
		for zz in range(-120,120,20):
			var data=[[],[],[]]
			for i in 316:
				var x=xx+rng.randf()*20
				var z=zz+rng.randf()*20
				if Vector2(x+2,z-6).length()<1.8: continue
				if abs(x)<rng.randf_range(2.72,3.18) or (x>2 and abs(z+28)<3.42): continue
				if abs(x)>6 and abs(x)<15 and ((z>6 and z<22) or z< -35): continue
				var index=2 if i%70==0 else (1 if i%15==0 else 0)
				var p=Vector3(x,height(x,z)-.028,z)
				if p.y> -1: data[index].append(Transform3D(Basis(U,i).scaled(Vector3.ONE*rng.randf_range(.54,1.25)),p))
			for j in 3: scatter(meshes[j],data[j],[43,39,86][j])

func sign3d(text,p,angle,scale_px=.015):
	var label=Label3D.new()
	label.text=text
	label.font=preload("res://ui/barlowcondensed-BarlowCondensed-ExtraBoldItalic.ttf")
	label.font_size=90
	label.outline_size=0
	label.modulate=CREAM
	label.pixel_size=scale_px
	add_child(label)
	label.position=p
	label.rotation.y=angle

func structure(p,angle,floors,accent,title):
	var k=Kit.new()
	var frame=Transform3D(Basis(U,angle),p)
	var parts=[[Vector3(0,1.7,-3.9),Vector3(10,3.4,.28)],[Vector3(0,3.52,0),Vector3(10.6,.29,8.5)]]
	for side in [-1,1]:
		parts.append([Vector3(4.9*side,1.7,0),Vector3(.23,3.4,8)])
		parts.append([Vector3(3.13*side,1.7,3.9),Vector3(3.74,3.4,.28)])
		k.box(Vector3(3.18*side,1.86,4.08),Vector3(2.98,1.7,.11),INK)
		for j in 3:
			k.box(Vector3(side*(2.25+j*.94),1.86,4.15),Vector3(.86,1.5,.04),METAL)
			k.box(Vector3(side*(2.25+j*.94),2.51,4.18),Vector3(.85,.08,.04),AQUA)
		for z in [-4,4]:
			k.box(Vector3(5*side,1.76,z),Vector3(.35,3.72,.38),INK)
		k.box(Vector3(side*1.25,1.5,4.06),Vector3(.16,3,.18),accent)
		for j in 4: k.box(Vector3(side*3.1,.22+.13*j,4.08),Vector3(3.61,.08,.08),accent)
		for j in 12: k.box(Vector3(side*5.05,1.62,j*.65-3.6),Vector3(.11,3.2,.11),accent)
	for pair in parts:
		k.box(pair[0],pair[1],CREAM)
		wall(frame*pair[0],pair[1],angle)
	k.box(Vector3(0,3.15,4.03),Vector3(10,.56,.26),INK)
	k.box(Vector3(0,3.55,0),Vector3(10.94,.27,8.9),accent)
	k.box(Vector3(0,3.07,5),Vector3(5,.13,2.4),accent,Vector3(.13,0,0))
	for i in 9: k.box(Vector3(-2.01+i*.5,3.14,5),Vector3(.23,.045,2.38),CREAM,Vector3(.13,0,0))
	k.box(Vector3(0,4.02,4.36),Vector3(4.8,1.02,.16),INK)
	sign3d(title,frame*Vector3(0,4.04,4.47),angle,.009)
	if floors:
		var h=floors*3.2
		wall(frame*Vector3(0,3.7+h/2,0),Vector3(9,h,7),angle)
		k.box(Vector3(0,3.7+h/2,0),Vector3(9,h,7),METAL)
		for floor_index in floors:
			var y=4+3.2*floor_index
			k.box(Vector3(0,y,0),Vector3(9.6,.61,7.6),CREAM)
			for side in [-1,1]:
				for i in 5:
					var window=[INK,Color("38627a"),Color("558399"),Color("223e54")][rng.randi()%4]
					k.box(Vector3((i-2)*1.7,y+1.6,side*3.55),Vector3(1.47,2,.19),window)
					k.box(Vector3(side*4.52,y+1.6,(i-2)*1.35),Vector3(.18,2,1.1),window)
				if rng.randf()<.64:
					for j in 7:
						var length=rng.randf_range(.41,2.73)
						k.box(Vector3(side*(2+.28*j),y-length*.5,3.82),Vector3(.32,length,.33),Color("43924b").lightened(rng.randf()*.18))
		k.box(Vector3(0,3.85+h,0),Vector3(9.6,.48,7.6),accent)
		k.box(Vector3(-2,4.9+h,0),Vector3(4,2,5),INK)
		k.box(Vector3(3.93,3.8+h/2,3.81),Vector3(.6,h,.6),accent)
	else:
		for i in 4:
			k.box(Vector3(-3+i*2,4.27,-1),Vector3(1.89,.14,3.3),METAL,Vector3(.31,0,0))
			for j in 6: k.box(Vector3(-3.8+i*2+.32*j,4.35,-1),Vector3(.026,.05,3.31),CREAM,Vector3(.31,0,0))
		k.beam(Vector3(-4,3.6,2),Vector3(-4,7,2),.06,INK)
		k.box(Vector3(-4,6.1,2),Vector3(1.9,.09,.08),INK)
	k.place(self,p).rotation.y=angle

func build():
	structure(Vector3(-10,0,12),PI/2,0,Color("118986"),"01   /   DEPOT")
	structure(Vector3(10,0,12),-PI/2,0,PAINT,"02   /   TRADE")
	structure(Vector3(-3,0,-118),0,13,PAINT,"NORD")
	structure(Vector3(21,0,-109),0,11,AQUA,"EAST")
	for i in 5:
		for d in [-1,1]:
			structure(Vector3((12+(i%2)*4)*d,0,-43-16*i),-d*PI/2,2+(i*3+int(d)+1)%7,PAINT if i%2 else AQUA,"METRO   /   0"+str(i+1))
	for i in 3:
		structure(Vector3(40+i*18,0,-38),0,1,GOLD,"PUMP   /   0"+str(i+1))
	var k=Kit.new()
	for i in 5:
		var base=Vector3(34+10*i,0,-15)
		var high=8+i%3*3
		k.beam(base,base+U*high,3.4,CREAM,3.4,24)
		wall(base+U*high*.5,Vector3(6,high,6))
		k.beam(base+U*high,base+U*(high+1),3.4,METAL,1.85,24)
		for h in [1,high-1,high-2]: k.beam(base+U*h,base+U*(h+.4),3.48,PAINT,3.48,24)
		k.beam(base+U*high,base+U*19,.47,INK)
		k.beam(base+U*19,base+U*21,.56,PAINT)
		k.beam(base+U*5,base+U*5-R*10,.46,GOLD)
	for p in [Vector3(-24,0,-30),Vector3(26,0,-53),Vector3(-33,0,22),Vector3(43,0,44)]:
		var tip=p+Vector3(0,22,0)
		k.beam(p,tip,.78,CREAM,.35,12)
		wall(p+U*11,Vector3(1.1,22,1.1))
		k.beam(p+U*3,p+U*5,.78,PAINT)
		k.beam(tip-B,tip+B,.78,INK,.65)
		var rotor=Kit.new()
		for j in 3:
			var dir=U.rotated(B,j*TAU/3)
			rotor.beam(Vector3.ZERO,dir*8,.52,CREAM,.16,5)
			rotor.beam(dir*7,dir*8,.22,PAINT,.16,5)
		rotor.oval(B*.19,Vector3(.76,.76,.56),PAINT)
		blades.append(rotor.place(self,tip+B*1.25))
	# Switchyard gate, suspended lights and pennants
	for z in [2,19]:
		for side in [-1,1]:
			var foot=Vector3(3.75*side,0,z)
			k.beam(foot,foot+U*6.6,.17,INK,.135)
			wall(foot+U*3,Vector3(.34,6.4,.34))
			k.beam(foot,foot+U*1.3,.28,GOLD)
			k.beam(foot+U*5.85,foot+U*6.45,.18,PAINT)
			k.oval(foot+U*6.65,Vector3(.21,.21,.21),CREAM)
		for i in 20:
			var x=i*.375-3.75
			var start=Vector3(x,4.57+.102*x*x,z)
			var end=Vector3(x+.375,4.57+.102*(x+.375)**2,z)
			k.beam(start,end,.023,INK,.023,4)
			var tip=(start+end)*.5+Vector3(.083,-.52,.11)
			var color=[PAINT,GOLD,CREAM,AQUA][i%4]
			k.tri(start,end,tip,color)
			k.tri(end,start,tip,color)
			if i%2==0: k.oval(start+U*.14,Vector3(.08,.11,.08),CREAM,5)
	for side in [-1,1]:
		for i in 7:
			var p=Vector3(side*3.68,0,-7-12*i)
			k.beam(p,p+U*4.65,.073,INK)
			k.beam(p+U*4.65,p+U*5.13-R*side,.083,INK)
			k.box(p+U*5.13-R*side,Vector3(.85,.12,.32),METAL)
			k.box(p+U*5.04-R*side,Vector3(.7,.06,.26),CREAM)
			k.box(p+U*3.3+R*side*.48,Vector3(.93,2.36,.055),PAINT if i%2 else METAL)
			sign3d("0"+str(i+1),p+U*3.84+R*side*.48+B*.04,0,.007)
			wall(p+U*2.35,Vector3(.16,4.7,.16))
	for p in [Vector3(2,0,-7),Vector3(-2,0,-17),Vector3(-4,0,8),Vector3(4,0,5),Vector3(2,0,-29),Vector3(7,0,-31),Vector3(-5,0,15)]:
		k.box(p+U*.48,Vector3(1.7,.92,1.05),METAL)
		k.box(p+U*.89,Vector3(1.76,.17,1.1),GOLD)
		for d in [-1,1]: k.box(p+U*.48+R*d*.59,Vector3(.109,.97,1.13),INK)
		wall(p+U*.49,Vector3(1.75,.98,1.09))
	k.place(self)

func navigation():
	# Bake only the connected, level routes where sentries spawn and patrol.
	var region=NavigationRegion3D.new()
	var nav=NavigationMesh.new()
	nav.agent_radius=.5
	nav.agent_height=1.75
	nav.agent_max_climb=.25
	var source=NavigationMeshSourceGeometryData3D.new()
	var pad=BoxMesh.new()
	pad.size=Vector3(39,.2,148)
	source.add_faces(pad.get_faces(),Transform3D(Basis.IDENTITY,Vector3(0,-.1,-47)))
	pad=BoxMesh.new()
	pad.size=Vector3(80,.2,25)
	source.add_faces(pad.get_faces(),Transform3D(Basis.IDENTITY,Vector3(59,-.1,-28)))
	for shape in solids:
		var p=shape.position
		if abs(p.x)>20 and (p.x<0 or abs(p.z+28)>14): continue
		var slab=BoxMesh.new()
		slab.size=shape.shape.size
		source.add_faces(slab.get_faces(),shape.transform)
	NavigationServer3D.bake_from_source_geometry_data(nav,source)
	region.navigation_mesh=nav
	add_child(region)

func profile(level):
	sun.shadow_enabled=level>0
	sun.directional_shadow_max_distance=[28,42,73,112][level]
	env.ssao_enabled=level>=2
	env.ssao_radius=1.35
	env.ssao_intensity=3.0
	env.ssr_enabled=level==3
	env.glow_enabled=level>=2
	env.glow_intensity=.38
	get_viewport().msaa_3d=[0,0,1,2][level]
	get_viewport().mesh_lod_threshold=[4.,2.,1.,.75][level]
	for inst in grass:
		if not inst.has_meta("range"): inst.set_meta("range",inst.visibility_range_end)
		inst.visibility_range_end=inst.get_meta("range")*[.48,.76,1.,1.35][level]
		inst.multimesh.visible_instance_count=int(inst.multimesh.instance_count*[.38,.68,.9,1.][level])

func pollen():
	var particles=GPUParticles3D.new()
	particles.amount=216
	particles.lifetime=6.0
	particles.preprocess=2.0
	particles.visibility_aabb=AABB(Vector3(-16,-4,-27),Vector3(32,18,54))
	var settings=ParticleProcessMaterial.new()
	settings.emission_shape=ParticleProcessMaterial.EMISSION_SHAPE_BOX
	settings.emission_box_extents=Vector3(10,4,22)
	settings.direction=Vector3(1,.16,.3)
	settings.gravity=Vector3(.1,-.04,.02)
	settings.initial_velocity_min=.24
	settings.initial_velocity_max=.62
	particles.process_material=settings
	var sprite=QuadMesh.new()
	sprite.size=Vector2(.025,.025)
	var material=StandardMaterial3D.new()
	material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	material.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED
	material.albedo_color=GOLD
	sprite.material=material
	particles.draw_pass_1=sprite
	add_child(particles)
	particles.position=Vector3(0,3,-2)
