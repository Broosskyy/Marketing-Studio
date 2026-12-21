extends Node3D
const Kit=preload("kit.gd")
const U=Vector3.UP
const R=Vector3.RIGHT
const B=Vector3.BACK
const INK=Color("4c3541")
const CREAM=Color("fff1c8")
const PAINT=Color("ad6250")
const AQUA=Color("89c2a8")
const METAL=Color("785a59")
const GOLD=Color("d9a763")
var rng=RandomNumberGenerator.new()
var sun=DirectionalLight3D.new()
var env=Environment.new()
var grass=[]

var pigment = ShaderMaterial.new()
var landscape_sky: ProceduralSkyMaterial
var atmosphere_mode := 0
var weather := false
var wind=ShaderMaterial.new()
var software_browser := false
var portable := OS.has_feature("web") or OS.has_feature("mobile")
var solids=[]
var sectors={}
var blades=[]
var time=0.0
var previous_atmosphere_step := -1

func _ready():
	rng.seed=401
	if OS.has_feature("web"):
		software_browser = bool(JavaScriptBridge.eval("Boolean(window.salvageSoftwareGpu)"))
	pigment.shader = preload("pigment.gdshader")
	wind.shader=preload("foliage.gdshader")
	atmosphere()
	terrain()
	build()
	grow()

func _process(dt):
	time+=dt
	for rotor in blades: rotor.rotation.z=time*(.78 if weather else .38)
	if atmosphere_mode==1 and floori(time*2.0)!=previous_atmosphere_step:
		previous_atmosphere_step=floori(time*2.0)
		update_atmosphere()

func atmosphere():
	var sky=ProceduralSkyMaterial.new()
	landscape_sky = sky
	sky.sky_top_color=Color("587eb0")
	sky.sky_horizon_color=Color("f4d7bb")
	sky.ground_horizon_color=Color("b9b8ad")
	sky.sky_curve=0.21
	env.sky=Sky.new()
	env.sky.sky_material=sky
	env.background_mode=Environment.BG_SKY
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("beb5db")
	env.ambient_light_energy=0.69
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_white=4
	env.fog_enabled=true
	env.fog_light_color=Color("d3c4d2")
	env.fog_density=.0031
	env.fog_sky_affect=.07
	env.adjustment_enabled=true
	env.adjustment_saturation=1.19
	var w=WorldEnvironment.new()
	w.environment=env
	add_child(w)
	sun.rotation_degrees=Vector3(-49,24,0)
	sun.light_color=Color("ffdfa9")
	sun.light_energy=1.67
	sun.shadow_enabled=true
	sun.shadow_bias=.072
	sun.shadow_normal_bias=1.5
	add_child(sun)
	var distant = Kit.new()
	for i in 16:
		var p = B.rotated(U,i*TAU/16)*rng.randf_range(169,285)
		var h = rng.randf_range(29,78)
		var color = Color("706795").lerp(Color("8799a6"),rng.randf())
		distant.sculpt(p-10*U,Vector3(73,h,45),color,23,14,.14)
		distant.sculpt(p-16*U+R*31,Vector3(55,h*.66,40),color.lightened(.11),20,11,.17)
	distant.place(self).cast_shadow=0

func height(x,z):
	var hills=smoothstep(18,46,abs(x))*smoothstep(20,40,abs(z+27) if x>0 else 80.0)
	var base=hills*(4+3*sin(.082*x+.05*z)+3*cos(z*.14))
	if x>0: base*=smoothstep(12,35,abs(z+28))
	return base-14*smoothstep(36,65,-x+sin(z*.12)*4)

func terrain():
	var land=Kit.new()
	for x in range(-126,126,3):
		for z in range(-126,126,3):
			var color=Color("719595").lerp(Color("a6b27a"),.48+.22*sin(x*.61+z*.15)+.22*cos(z*.29)+rng.randf_range(-.08,.08))
			if x< -45: color=Color("e1c4a4")
			land.quad(Vector3(x,height(x,z),z),Vector3(x,height(x,z+3),z+3),Vector3(x+3,height(x+3,z+3),z+3),Vector3(x+3,height(x+3,z),z),color)
	var ground=land.place(self,Vector3.ZERO,pigment)
	ground.create_trimesh_collision()
	for i in [-1,1]:
		wall(Vector3(i*125,6,0),Vector3(1,38,252))
		wall(Vector3(0,6,i*125),Vector3(252,38,1))
	var water=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(490,490)
	plane.subdivide_width=44
	plane.subdivide_depth=44
	var surf=ShaderMaterial.new()
	surf.shader=preload("water.gdshader")
	plane.material=surf
	water.mesh=plane
	water.position.y=-1.85
	add_child(water)
	var path = Kit.new()
	for z in range(-116,102,2):
		var center = .72*sin(z*.134)
		var width = 2.25 + .45*cos(z*.31)
		var next_center = .72*sin((z+2)*.134)
		var next_width = 2.25 + .45*cos((z+2)*.31)
		path.quad(Vector3(center-width,.022,z),Vector3(next_center-next_width,.022,z+2),
			Vector3(next_center+next_width,.022,z+2),Vector3(center+width,.022,z),Color("c6ae97"))
		for j in 7:
			var p = Vector3(center+rng.randf_range(-width,width),.035,z+rng.randf()*2)
			path.sculpt(p,Vector3(rng.randf_range(.07,.22),.039,.12),Color("a8978c"),7,3,.18)
	path.box(Vector3(46,-.08,-28),Vector3(100,.22,4.7),Color("c6ae97"))
	path.place(self,Vector3.ZERO,pigment).cast_shadow=0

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

func tree(tone: Color, willow: bool):
	var wood = Kit.new()
	var leaves = Kit.new()
	var far = Kit.new()
	var trunk_color = Color("6c5151")
	var root = Vector3(0,-.28,0)
	var fork = Vector3(.35,2.8,-.25)
	wood.beam(root,fork,.47,trunk_color,.22,11)
	wood.beam(fork,Vector3(.07,5.99,.24),.22,trunk_color,.05,9)
	for i in 5:
		var dir = R.rotated(U,i*2.4)
		wood.beam(root+dir*.92+U*.19,root+U*.92,.17,trunk_color,.24,7)
		var elbow = fork + dir*1.28 + U*(.9+i*.23)
		var tip = elbow + dir*1.12 + U*(.83 if willow else 1.76)
		wood.beam(fork-U*(i%3)*.32,elbow,.187,trunk_color,.091,8)
		wood.beam(elbow,tip,.091,trunk_color,.022,7)
		var canopy = Vector3(1.64,.82,1.36) if willow else Vector3(1.03,1.5,1.03)
		for crown in [leaves,far]:
			crown.sculpt(tip,canopy,tone.lightened(i*.034),11 if crown==leaves else 7,7 if crown==leaves else 5,.16)
		for j in 4:
			var leaf_point = tip + R.rotated(U,i+j*2.4)*rng.randf_range(.64,1.36)
			var leaf_size = Vector3(.49,1.03,.47) if willow else Vector3(.73,.41,.62)
			leaves.sculpt(leaf_point-U*(.54 if willow else .1),leaf_size,tone.lightened(.075+j*.035),8,5,.24)
	return [wood.mesh(pigment),leaves.mesh(wind),far.mesh(wind)]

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
	for color in [Color("457950"),Color("65986c"),Color("ad5a79")]: trees.append(tree(color,trees.size()!=1))
	var rock=Kit.new()
	rock.lathe(Vector3.ZERO,[[.8,-.4,.74,0],[.96,.29,.85,0],[.57,.82,.59,.12],[.26,.9,.29,.16]],Color("6d7886"),7)
	var rocks=[]
	for i in (190 if software_browser else (260 if portable else 380)):
		var x=rng.randf_range(-52,121)
		var z=rng.randf_range(-121,121)
		if i<8:
			x=[-5,6,-6,7,5,-11,15,-9][i]
			z=[4,-4,-12,3,-22,2,-11,-33][i]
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
			near.visibility_range_end=24 if software_browser else (31 if portable else 38)
			near.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if portable else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			var far=scatter(trees[i][2],group)
			far.visibility_range_begin=near.visibility_range_end
			far.visibility_range_end=125 if portable else 185
			far.cast_shadow=0
	scatter(rock.mesh(),rocks)
	var tuft=Kit.new()
	for i in 10:
		var p=Vector3(rng.randf_range(-.54,.54),0,rng.randf_range(-.5,.5))
		var a=R.rotated(U,i*2.4)
		var b=p+U*rng.randf_range(.14,.46)+a.cross(U)*.14
		tuft.tri(p-a*.055,p+a*.055,b,Color("779854").lerp(Color("bbce94"),rng.randf()))
	var flower=Kit.new()
	for i in 6:
		var p=Vector3(.27,.0,.0).rotated(U,i*2.4)
		var b=p+U*rng.randf_range(.24,.57)
		flower.beam(p,b,.012,Color("598832"),.007,3)
		flower.beam(b,b+U*.082,.025,Color("d094be") if i%2 else Color("fff0d3"),.084,5)
	var bush=Kit.new()
	for i in 5: bush.sculpt(Vector3(.62,.31,.0).rotated(U,i*2.4),Vector3(.55,rng.randf_range(.42,.88),.56),Color("56866a").lightened(rng.randf()*.25),8,5,.18)
	var meshes=[tuft.mesh(wind),flower.mesh(wind),bush.mesh(wind)]
	for xx in range(-60,120,20):
		for zz in range(-120,120,20):
			var data=[[],[],[]]
			for i in (87 if software_browser else (154 if portable else 232)):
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
	label.font=preload("res://ui/Alegreya-SemiBold.ttf")
	label.font_size=90
	label.outline_size=0
	label.modulate=CREAM
	label.pixel_size=scale_px
	add_child(label)
	label.position=p
	label.rotation.y=angle

func build():
	var houses = preload("houses.gd").new(self)
	houses.cottage(Vector3(-8.8,0,12),PI/2,0,"WERKSTATT")
	houses.cottage(Vector3(8.9,0,12),-PI/2,1,"HANDEL")
	houses.cottage(Vector3(-10,0,26),PI/2+.24,2,"")
	houses.cottage(Vector3(12,0,25),-PI/2-.23,0,"")
	for i in 4:
		houses.cottage(Vector3(-9-i%2*4,0,-43-i*16),PI/2+.10, i%3,"")
		if i<3: houses.cottage(Vector3(10+i%2*6,0,-48-i*20),-PI/2-.2,(i+1)%3,"")
	for i in 3:
		houses.cottage(Vector3(36+i*20,0,-36),0,2,"")
	var masonry = Kit.new()
	# The viaduct frames the valley approach. The center span keeps the route clear.
	for i in range(-2,3):
		var center = float(i)*8.0
		for side in [-1,1]:
			for row in 5:
				masonry.box(Vector3(center+side*3.48,.5+row,-42),Vector3(1.05,.97,2.38),Color("c0a99b").darkened(.035*row))
			wall(Vector3(center+side*3.48,2.48,-42),Vector3(1.05,4.96,2.38))
		for j in 17:
			var a = j*PI/17.
			var b = (j+1)*PI/17. - .013
			for z in [-43.24,-40.76]:
				var inner = Vector3(center+cos(a)*2.97,4.8+sin(a)*2.9,z)
				var outer = Vector3(center+cos(a)*3.95,4.8+sin(a)*3.83,z)
				var outer_end = Vector3(center+cos(b)*3.95,4.8+sin(b)*3.83,z)
				var inner_end = Vector3(center+cos(b)*2.97,4.8+sin(b)*2.9,z)
				var stone = Color("dfc8b3").darkened(rng.randf_range(0,.15))
				if z>-42: masonry.quad(inner,outer,outer_end,inner_end,stone)
				else: masonry.quad(inner,inner_end,outer_end,outer,stone)
				if z>-42: masonry.quad(inner,inner_end,inner_end-Vector3.BACK*2.48,inner-Vector3.BACK*2.48,stone.darkened(.21))
		masonry.box(Vector3(center,8.85,-42),Vector3(8.02,.57,2.65),Color("a99383"))
		masonry.box(Vector3(center,9.33,-42),Vector3(8.06,.36,2.95),Color("c48465"))
		for j in 6:
			masonry.box(Vector3(center+j*1.28-3.3,9.66,-40.71),Vector3(.51,.46,.39),Color("dbbe9f"))
	for p in [Vector3(-12,0,-31),Vector3(37,0,-19),Vector3(59,0,-19)]:
		var y = height(p.x,p.z)
		var base = Vector3(p.x,y,p.z)
		var tower_height = 11.0
		masonry.lathe(base,[[2.5,0,2.5,0],[2.12,2,2.12,0],[1.61,8.2,1.61,0],[1.82,9,1.82,0]],Color("d8b7a2"),16)
		masonry.lathe(base,[[2.1,8.9,2.1,0],[1.44,10,1.44,0],[.14,12.25,.14,0]],Color("974a4b"),16)
		wall(base+U*4,Vector3(3.2,8,3.2))
		var toward_road = Vector3.BACK if p.x<0 else Vector3.LEFT
		var axle = base + U*(tower_height-3.1) + toward_road*1.92
		masonry.beam(axle-toward_road*.3,axle+toward_road*.46,.21,INK)
		var rotor = Kit.new()
		for j in 4:
			var d = U.rotated(B,j*TAU/4)
			var cross = d.cross(B)
			rotor.beam(Vector3.ZERO,d*4.32,.08,INK,.058)
			rotor.quad(d*.9,d*4.29,d*4.02+cross*.82,d*1.28+cross*1.08,CREAM)
			rotor.quad(d*.9,d*1.28+cross*1.08,d*4.02+cross*.82,d*4.29,CREAM.darkened(.18))
			for rib in range(2,5):
				rotor.beam(d*rib-.15*d, d*rib-.15*d+cross*(1.12-.07*rib),.032,INK,.032,5)
		var sail = rotor.place(self,axle)
		if p.x>0: sail.rotation.y = -PI/2
		blades.append(sail)
	var trail = Kit.new()
	for i in range(25):
		var p = Vector3(-5-i*1.38,0,13+sin(i*.15)*5)
		p.y = height(p.x,p.z) + .07
		trail.sculpt(p,Vector3(.65,.12,.43),Color("d2c0a9"),8,4,.2)
	var pier = Vector3(-36,height(-36,13)+.58,13)
	trail.box(pier,Vector3(4.5,.20,3.8),METAL)
	wall(pier,Vector3(4.5,.20,3.8))
	for i in 9:
		trail.box(pier+Vector3(-2+i*.5,.11,0),Vector3(.48,.08,3.8),Color("987666").lightened(float(i%3)*.07))
	# Short stairs follow the meadow slope up to the lookout.
	for i in 5:
		var stair = pier+Vector3(2.2+i*.35,-i*.17,0)
		trail.box(stair,Vector3(.41,.19,2.55),METAL)
		wall(stair,Vector3(.41,.19,2.55))
	for z in [2.4,19.5]:
		for side in [-1,1]:
			var foot = Vector3(3.65*side,0,z)
			masonry.beam(foot,foot+3.46*U,.13,INK,.09)
			masonry.beam(foot+U*3.43,foot+U*3.43-R*side*.73,.07,INK)
			houses.lantern(masonry,foot+U*3.13-R*side*.67)
	for p in [Vector3(2,0,-7),Vector3(-2,0,-17),Vector3(-4,0,8),Vector3(4,0,5),Vector3(2,0,-29),Vector3(7,0,-31),Vector3(-5,0,15)]:
		trail.box(p+U*.47,Vector3(1.7,.91,1.05),METAL)
		for j in 5:
			trail.box(p+Vector3(j*.335-.67,.91,0),Vector3(.323,.105,1.1),Color("a27c58").lightened((j%3)*.045))
		for d in [-1,1]: trail.box(p+U*.46+R*d*.59,Vector3(.086,.95,1.1),INK)
		wall(p+U*.49,Vector3(1.75,.98,1.09))
	# Raised garden beds and a cloth-covered workshop table mark the settlement.
	for i in 3:
		var bed = Vector3(-5.4-float(i)*1.32,.19,21.3)
		trail.box(bed,Vector3(.96,.41,2.4),Color("71574e"))
		trail.box(bed+U*.21,Vector3(.81,.08,2.23),Color("8b6f68"))
		for j in 6:
			var sprout = bed+Vector3((j%2-.5)*.37,.38,(j-2.5)*.32)
			for petal in 4:
				var spread = R.rotated(U,petal*TAU/4)
				trail.sculpt(sprout+spread*.12,Vector3(.19,.10,.10),Color("87a46f"),8,4)
			trail.beam(sprout,sprout+U*.32,.019,Color("667957"),.013,5)
			trail.sculpt(sprout+U*.32,Vector3(.09,.08,.08),Color("ca88a7"),9,5)
	var boat = Vector3(-52,-1.78,15.2)
	trail.sculpt(boat,Vector3(1.,.51,2.43),Color("765467"),17,10,.065)
	trail.sculpt(boat+U*.32,Vector3(.82,.18,2.03),Color("b49875"),17,8,.07)
	trail.beam(boat+U*.22,boat+U*3.1,.052,INK,.033,7)
	var foot = boat+U*.64
	var tip = boat+U*2.99
	var leech = foot+B*1.60+U*.13
	trail.tri(foot,tip,leech,CREAM)
	trail.tri(foot,leech,tip,CREAM.darkened(.16))
	masonry.place(self,Vector3.ZERO,houses.pigment)
	trail.place(self,Vector3.ZERO,houses.pigment)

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
	sun.shadow_enabled=level>0 and not software_browser
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if portable else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance=([18,30,44,55] if portable else [28,42,73,112])[level]
	env.ssao_enabled=level>=2 and not portable
	env.ssao_radius=1.35
	env.ssao_intensity=3.0
	env.ssr_enabled=level==3 and not portable
	env.glow_enabled=level>=2 and not portable
	env.glow_intensity=.38
	get_viewport().msaa_3d=0 if portable else [0,0,1,2][level]
	get_viewport().mesh_lod_threshold=[4.,2.,1.,.75][level]
	for inst in grass:
		if not inst.has_meta("range"): inst.set_meta("range",inst.visibility_range_end)
		inst.visibility_range_end=inst.get_meta("range")*[.48,.76,1.,1.35][level]
		inst.multimesh.visible_instance_count=int(inst.multimesh.instance_count*[.38,.68,.9,1.][level]*(.65 if portable else 1.))

func pollen():
	if OS.has_feature("web") or OS.has_feature("mobile"): return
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

func profile_names():
	if OS.has_feature("web"): return ["Browser Sparsam","Browser Standard","Browser Hoch","Browser Klar"]
	if OS.has_feature("mobile"): return ["Android Akku","Android Standard","Android Hoch","Android Klar"]
	return ["Low","Medium","High","Ultra"]

func update_atmosphere():
	var blend = 1.0 if atmosphere_mode == 2 else 0.0
	if atmosphere_mode == 1: blend = .5-.5*cos(time*TAU/420.)
	landscape_sky.sky_top_color=Color("587eb0").lerp(Color("242944"),blend)
	landscape_sky.sky_horizon_color=Color("f4d7bb").lerp(Color("63607b"),blend)
	env.ambient_light_color=Color("beb5db").lerp(Color("8e9ac7"),blend)
	env.ambient_light_energy=lerpf(.69,.39,blend)
	sun.light_energy=lerpf(1.67,.43,blend)*(.72 if weather else 1.)
	sun.rotation_degrees.x=lerpf(-49.,-20.,blend)
	env.fog_density=.018 if weather else .0038+.004*blend
	env.fog_light_color=Color("d3c4d2").lerp(Color("726a87"),blend)
	wind.set_shader_parameter("wind",.21 if weather else .055)
