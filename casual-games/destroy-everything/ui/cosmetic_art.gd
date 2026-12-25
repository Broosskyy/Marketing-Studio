extends RefCounted
# Pictures and colours for core/cosmetics.gd. Skins and explosions are built by tools/skin_forge.py
# and loaded only when worn or looked at.
const Items = preload("res://core/cosmetics.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const FRAMES := 12
static var blasts: Dictionary = {}
# Skin pictures in use, last used at the end. Without a hold on them a picture that is loaded while
# drawing is freed again before the frame is on screen, and a white box appears in its place.
const KEEP := 24
static var mechs: Dictionary = {}

# key = mech picture ("player_mk1", "kit_scout", …); look = cosmetic id. Unknown looks keep the original.
static func mech(look: String, key: String, fallback: Texture2D = null) -> Texture2D:
	var art := String(Items.ITEMS.get(look,{}).get("art",""))
	var path := "res://art/skins/%s/%s.webp" % [art,key]
	if art=="":
		return AtlasSkin.art(key,fallback)
	var tex: Texture2D = mechs.get(path)
	if tex==null:
		if not ResourceLoader.exists(path):
			return AtlasSkin.art(key,fallback)
		tex = load(path) as Texture2D
	mechs.erase(path)
	mechs[path] = tex
	if mechs.size()>KEEP:
		mechs.erase(mechs.keys()[0])
	return tex

static func blast(look: String) -> Dictionary:
	var art := String(Items.ITEMS.get(look,{}).get("art",""))
	if art=="":
		return {}
	if not blasts.has(art):
		var sheet: Texture2D = load("res://art/blasts/%s_frames.webp" % art)
		var frames: Array[Texture2D] = []
		var cell := Vector2(sheet.get_width()/4.0,sheet.get_height()/3.0)
		for i in range(FRAMES):
			var frame := AtlasTexture.new()
			frame.atlas = sheet
			frame.region = Rect2(Vector2(i%4,int(i/4))*cell,cell)
			frame.filter_clip = true
			frames.append(frame)
		blasts[art] = {"frames":frames,"burst":load("res://art/blasts/%s_burst.webp" % art)}
	return blasts[art]

static func beam(look: String, clock: float = 0.0) -> Color:
	if look=="beam_rainbow":
		return Color.from_hsv(fmod(clock*0.55,1.0),0.75,1.0)
	if look=="beam_crystal":
		return Color("#5ff5dc").lerp(Color("#d07bff"),0.5+0.5*sin(clock*3.0))
	if BLENDS.has(look):
		return Color(BLENDS[look][0]).lerp(Color(BLENDS[look][1]),0.5+0.5*sin(clock*3.4))
	return color(look)

# Lasers that swing between two colours.
const BLENDS := {"beam_neon":["#ff2bd6","#2bf5ff"],"beam_magma":["#ff3c14","#ffc23c"],"beam_chrome":["#ffffff","#8fb4dc"],"beam_solar":["#ffe27a","#ff8a1e"],
	"beam_winter":["#ff4a4a","#ffffff"],"beam_blossom":["#ff8fc2","#fff0f7"],"beam_summer":["#1fd6cf","#ffb35c"],"beam_halloween":["#ff8a1e","#9a4dff"],"beam_royal":["#4f8dff","#ffd76a"]}

# ---------- shapes shared by the auras and the explosions ----------
static func draw_flake(canvas: CanvasItem, at: Vector2, arm: float, turn: float, tone: Color) -> void:
	for i in range(3):
		var way := Vector2.from_angle(turn+float(i)*TAU/6.0)*arm
		canvas.draw_line(at-way,at+way,tone,maxf(1.5,arm*0.16),true)
		for side in [-1.0,1.0]:
			var fork: Vector2 = at+way*0.55*side
			var out: Vector2 = way*0.38*side
			canvas.draw_line(fork,fork+out.rotated(0.9),tone,maxf(1.0,arm*0.11),true)
			canvas.draw_line(fork,fork+out.rotated(-0.9),tone,maxf(1.0,arm*0.11),true)

static func draw_petal(canvas: CanvasItem, at: Vector2, arm: float, turn: float, tone: Color) -> void:
	var way := Vector2.from_angle(turn)*arm
	var side := way.orthogonal()
	canvas.draw_colored_polygon(PackedVector2Array([at-way,at-way*0.2+side*0.55,at+way*0.75+side*0.42,at+way*0.55,at+way*0.75-side*0.42,at-way*0.2-side*0.55]),tone)

static func draw_bat(canvas: CanvasItem, at: Vector2, span: float, beat: float, tone: Color) -> void:
	var lift := span*0.3*(0.35+0.65*beat)
	for side in [-1.0,1.0]:
		canvas.draw_colored_polygon(PackedVector2Array([at+Vector2(0,-span*0.12),at+Vector2(side*span*0.5,-span*0.18-lift),at+Vector2(side*span,-lift*0.6),at+Vector2(side*span*0.72,span*0.16-lift*0.4),at+Vector2(side*span*0.42,span*0.06),at+Vector2(side*span*0.14,span*0.26)]),tone)
	canvas.draw_circle(at,span*0.17,tone)

static func color(look: String) -> Color:
	return Color(String(Items.ITEMS.get(look,{}).get("color","#59e6ff")))

static func beam_picture(look: String) -> Texture2D:
	var stops := ""
	for i in range(7):
		var tone: Color = Color.from_hsv(float(i)/7.0,0.8,1.0) if look=="beam_rainbow" else beam(look,float(i)*0.17-0.5)
		stops += '<stop offset="%.2f" stop-color="#%s"/>' % [float(i)/6.0,tone.to_html(false)]
	var img := Image.new()
	var source := '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160"><defs><linearGradient id="g">%s</linearGradient></defs><g stroke="url(#g)" stroke-linecap="round" fill="none"><path d="M22 111 118 55" stroke-width="40" opacity=".22"/><path d="M22 111 118 55" stroke-width="22" opacity=".9"/></g><path d="M22 111 118 55" stroke="#fff" stroke-width="8" stroke-linecap="round"/><g fill="url(#g)"><path d="m122 14 9 26 25-6-17 20 17 20-26-4-9 25-8-25-27 3 18-19-17-20 26 6Z"/></g><circle cx="122" cy="54" r="13" fill="#fff"/></svg>' % stops
	return ImageTexture.create_from_image(img) if img.load_svg_from_string(source)==OK else null

# Small picture for the list: the same shapes the aura draws in the game, standing still.
static func aura_picture(look: String) -> Texture2D:
	var tone := "#"+color(look).to_html(false)
	var shapes := ""
	match look:
		"aura_ember":
			for spot in [[34,108,11],[52,70,8],[44,38,5],[80,26,6],[112,46,8],[124,86,11],[104,124,9],[66,132,12],[88,60,4],[30,66,4]]:
				shapes += '<circle cx="%d" cy="%d" r="%d" fill="#ffd15c"/><circle cx="%d" cy="%d" r="%d" fill="%s"/>' % [spot[0],spot[1],spot[2],spot[0],spot[1],int(spot[2])-2,tone]
		"aura_ice":
			for i in range(6):
				shapes += '<path d="M80 6 89 26 80 40 71 26Z" transform="rotate(%d 80 80)" fill="#eafaff" stroke="%s" stroke-width="3"/>' % [i*60,tone]
		"aura_storm":
			for i in range(4):
				shapes += '<path d="M58 22 76 10 82 26 102 14 112 34" transform="rotate(%d 80 80)" fill="none" stroke="%s" stroke-width="10" stroke-linejoin="round"/><path d="M58 22 76 10 82 26 102 14 112 34" transform="rotate(%d 80 80)" fill="none" stroke="#fff" stroke-width="4"/>' % [i*90,tone,i*90]
		"aura_hero":
			for i in range(12):
				shapes += '<path d="M80 4 88 46 72 46Z" transform="rotate(%d 80 80)" fill="%s" opacity="%s"/>' % [i*30,tone,"1" if i%2==0 else ".5"]
		"aura_master":
			for i in range(8):
				shapes += '<path d="M80 6 96 14 92 30 68 30 64 14Z" transform="rotate(%d 80 80)" fill="%s" stroke="#eafff6" stroke-width="3"/>' % [i*45,tone if i%2==0 else "#ffd45a"]
		"aura_crystal":
			for i in range(8):
				shapes += '<path d="M80 2 90 20 80 44 70 20Z" transform="rotate(%d 80 80)" fill="%s" stroke="#ffffff" stroke-width="3"/><path d="M80 2 80 44 70 20Z" transform="rotate(%d 80 80)" fill="#ffffff" opacity=".35"/>' % [i*45,tone if i%2==0 else "#c77bff",i*45]
		"aura_emerald":
			for i in range(6):
				shapes += '<path d="M80 6 95 15 95 31 80 40 65 31 65 15Z" transform="rotate(%d 80 80)" fill="%s" stroke="#ffe27a" stroke-width="4"/>' % [i*60,tone]
		"aura_crown":
			for i in range(5):
				shapes += '<path d="M80 2 84 16 98 20 84 24 80 38 76 24 62 20 76 16Z" transform="rotate(%d 80 80)" fill="#fff0b0" stroke="%s" stroke-width="2"/>' % [i*72,tone]
		"aura_void":
			for i in range(3):
				shapes += '<path d="M80 12 C124 14 146 52 134 88 C132 54 112 34 80 34Z" transform="rotate(%d 80 80)" fill="%s"/>' % [i*120,tone]
		"aura_neon":
			for i in range(3):
				shapes += '<rect x="34" y="34" width="92" height="92" transform="rotate(%d 80 80)" fill="none" stroke="%s" stroke-width="5"/>' % [i*30,tone if i%2==0 else "#ff2bd6"]
		"aura_magma":
			for i in range(7):
				shapes += '<path d="M80 8 92 24 86 42 74 42 68 24Z" transform="rotate(%d 80 80)" fill="%s" stroke="#ffd45a" stroke-width="3"/>' % [i*51,tone]
		"aura_chrome":
			for i in range(3):
				shapes += '<path d="M80 10 A70 70 0 0 1 141 45 L124 55 A50 50 0 0 0 80 30Z" transform="rotate(%d 80 80)" fill="%s" stroke="#ffffff" stroke-width="3"/>' % [i*120,tone]
		"aura_solar":
			for i in range(16):
				shapes += '<path d="M80 %d 87 38 73 38Z" transform="rotate(%s 80 80)" fill="%s"/>' % [2 if i%2==0 else 14,str(i*22.5),tone if i%2==0 else "#ffe58a"]
			shapes += '<circle cx="80" cy="80" r="46" fill="none" stroke="#ffe58a" stroke-width="5"/>'
		"aura_royal":
			for i in range(6):
				shapes += '<path d="M62 34 58 10 72 20 80 4 88 20 102 10 98 34Z" transform="rotate(%d 80 80)" fill="%s" stroke="#5b9bff" stroke-width="3"/>' % [i*60,tone]
		"aura_winter":
			for i in range(6):
				shapes += '<g transform="rotate(%d 80 80) translate(80 22)" stroke="%s" stroke-width="4" stroke-linecap="round"><path d="M0 -16V16M-14 -8 14 8M-14 8 14 -8"/></g>' % [i*60,tone]
		"aura_blossom":
			for i in range(8):
				shapes += '<path d="M80 4 C94 10 94 30 80 38 C66 30 66 10 80 4Z" transform="rotate(%d 80 80)" fill="%s" stroke="#fff0f7" stroke-width="3"/>' % [i*45,tone]
		"aura_summer":
			for i in range(5):
				shapes += '<path d="M46 26 C58 8 82 6 92 22 C80 16 72 24 80 34 C68 40 54 36 46 26Z" transform="rotate(%d 80 80)" fill="%s" stroke="#f0fffb" stroke-width="3"/>' % [i*72,tone]
		"aura_halloween":
			for i in range(5):
				shapes += '<path d="M80 12 C90 2 104 6 108 18 C100 16 96 22 94 28 C88 22 84 26 80 32 C76 26 72 22 66 28 C64 22 60 16 52 18 C56 6 70 2 80 12Z" transform="rotate(%d 80 80)" fill="%s" stroke="#ff9a2e" stroke-width="2"/>' % [i*72,tone]
		_:
			tone = "#6d7f9c"
			shapes = '<path d="M46 46 114 114" stroke="#6d7f9c" stroke-width="10" stroke-linecap="round"/>'
	var source := '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160"><circle cx="80" cy="80" r="66" fill="%s" opacity=".14"/><circle cx="80" cy="80" r="50" fill="none" stroke="%s" stroke-width="6" opacity=".7"/>%s</svg>' % [tone,tone,shapes]
	var img := Image.new()
	return ImageTexture.create_from_image(img) if img.load_svg_from_string(source)==OK else null

static func picture(look: String, mech_key: String = "player_mk3") -> Texture2D:
	match String(Items.ITEMS[look].kind):
		"mech": return mech(look,mech_key)
		"beam": return beam_picture(look)
		"aura": return aura_picture(look)
	return blast(look).get("burst") if look!="blast_original" else AtlasSkin.art("explosion_large")

# The small shapes that fly out of an explosion; each set has its own. age: 0 = just hit, 1 = gone.
static func draw_shards(canvas: CanvasItem, look: String, at: Vector2, extent: float, age: float) -> void:
	var fade := 1.0-age
	var out := 1.0-fade*fade
	var turn := at.x*0.013+at.y*0.021
	match look:
		"blast_plasma":
			for i in range(5):
				var way := Vector2.from_angle(turn+float(i)*TAU/5.0)
				var from := at+way*extent*(0.3+out*0.7)
				var side := way.orthogonal()*extent*0.16
				canvas.draw_polyline(PackedVector2Array([from,from+way*extent*0.18+side,from+way*extent*0.32-side,from+way*extent*0.52]),Color(0.55,0.92,1.0,fade),4,true)
		"blast_frost":
			for i in range(7):
				var way := Vector2.from_angle(turn+float(i)*TAU/7.0)
				var mid := at+way*extent*(0.35+out*0.95)
				var long := way*extent*0.24
				var side := way.orthogonal()*extent*0.08
				canvas.draw_colored_polygon(PackedVector2Array([mid+long,mid+side,mid-long*0.6,mid-side]),Color(0.86,0.97,1.0,fade))
		"blast_fireworks":
			for i in range(12):
				var way := Vector2.from_angle(turn+float(i)*TAU/12.0)
				var spot := at+way*extent*(0.3+out*(1.25 if i%2==0 else 0.85))+Vector2(0,extent*0.35*age*age)
				var tone := Color.from_hsv(fmod(float(i)*0.29+turn,1.0),0.7,1.0,fade)
				canvas.draw_line(spot-way*extent*0.2,spot,Color(tone,fade*0.55),3,true)
				canvas.draw_circle(spot,maxf(2.0,extent*0.05),tone)
		"blast_crystal":
			# Splinters in two colours that turn while they fly.
			for i in range(10):
				var way := Vector2.from_angle(turn+float(i)*TAU/10.0)
				var mid := at+way*extent*(0.3+out*(1.1 if i%2==0 else 0.8))
				var spin := Vector2.from_angle(turn+float(i)*1.7+age*4.0)*extent*(0.17 if i%2==0 else 0.12)
				canvas.draw_colored_polygon(PackedVector2Array([mid+spin,mid+spin.orthogonal()*0.45,mid-spin*0.7]),Color(0.56,0.97,0.90,fade) if i%2==0 else Color(0.80,0.50,1.0,fade))
		"blast_emerald":
			# Cut stones with a golden edge.
			for i in range(6):
				var way := Vector2.from_angle(turn+float(i)*TAU/6.0)
				var mid := at+way*extent*(0.35+out*0.85)
				var gem := PackedVector2Array()
				for k in range(7):
					gem.append(mid+Vector2.from_angle(turn+age*2.0+float(k%6)*TAU/6.0)*extent*0.13)
				canvas.draw_colored_polygon(gem.slice(0,6),Color(0.18,0.88,0.55,fade))
				canvas.draw_polyline(gem,Color(1.0,0.89,0.48,fade),3,true)
		"blast_neon":
			for i in range(3):
				var half := extent*(0.35+out*(0.45+0.28*float(i)))
				var tone := Color(1.0,0.17,0.84,fade) if i%2==0 else Color(0.17,0.96,1.0,fade)
				var corners := PackedVector2Array()
				for k in range(5):
					corners.append(at+Vector2.from_angle(turn+age*1.2*(1.0 if i%2==0 else -1.0)+float(k)*TAU/4.0)*half)
				canvas.draw_polyline(corners,tone,4,true)
		"blast_void":
			# Pulled inwards instead of flying out.
			for i in range(9):
				var angle := turn+float(i)*TAU/9.0+age*3.0
				var spot := at+Vector2.from_angle(angle)*extent*(1.35-out*1.15)
				canvas.draw_line(spot,at+Vector2.from_angle(angle-0.35)*extent*(1.5-out*1.15),Color(0.66,0.42,1.0,fade*0.7),3,true)
				canvas.draw_circle(spot,maxf(2.0,extent*0.045),Color(0.86,0.74,1.0,fade))
		"blast_royal":
			for i in range(6):
				var spot := at+Vector2.from_angle(turn+float(i)*TAU/6.0)*extent*(0.35+out*0.9)
				var arm := extent*0.17*fade+2.0
				canvas.draw_colored_polygon(PackedVector2Array([spot+Vector2(0,-arm),spot+Vector2(arm*0.22,-arm*0.22),spot+Vector2(arm,0),spot+Vector2(arm*0.22,arm*0.22),spot+Vector2(0,arm),spot+Vector2(-arm*0.22,arm*0.22),spot+Vector2(-arm,0),spot+Vector2(-arm*0.22,-arm*0.22)]),Color(1.0,0.88,0.45,fade))
		"blast_magma":
			# Heavy drops that fall in an arc.
			for i in range(10):
				var way := Vector2.from_angle(turn+float(i)*TAU/10.0)
				var spot := at+way*extent*(0.3+out*(1.0 if i%2==0 else 0.7))+Vector2(0,extent*0.6*age*age)
				canvas.draw_circle(spot,extent*(0.10 if i%2==0 else 0.07)*(1.0-age*0.5),Color(0.95,0.25,0.05,fade))
				canvas.draw_circle(spot,extent*0.045*(1.0-age*0.5),Color(1.0,0.86,0.4,fade))
		"blast_chrome":
			# Polished plates that flip over.
			for i in range(8):
				var way := Vector2.from_angle(turn+float(i)*TAU/8.0)
				var mid := at+way*extent*(0.3+out*0.95)
				var flat := 0.25+0.75*absf(cos(age*9.0+float(i)*1.3))
				var long := way.rotated(age*3.0)*extent*0.15
				var side := long.orthogonal()*flat*0.7
				canvas.draw_colored_polygon(PackedVector2Array([mid+long+side,mid+long-side,mid-long-side,mid-long+side]),Color(0.75+0.25*flat,0.84+0.16*flat,1.0,fade))
		"blast_solar":
			for i in range(14):
				var way := Vector2.from_angle(turn+float(i)*TAU/14.0)
				var side := way.orthogonal()*extent*0.05*fade
				var from := at+way*extent*(0.2+out*0.5)
				canvas.draw_colored_polygon(PackedVector2Array([from+side,from+way*extent*(0.75 if i%2==0 else 0.45),from-side]),Color(1.0,0.86 if i%2==0 else 0.6,0.35,fade))
		"blast_winter":
			for i in range(8):
				var way := Vector2.from_angle(turn+float(i)*TAU/8.0)
				draw_flake(canvas,at+way*extent*(0.35+out*(0.95 if i%2==0 else 0.65))+Vector2(0,extent*0.2*age),extent*0.14,turn+age*2.0,Color(0.95,0.99,1.0,fade))
		"blast_blossom":
			for i in range(11):
				var way := Vector2.from_angle(turn+float(i)*TAU/11.0)
				draw_petal(canvas,at+way*extent*(0.3+out*(1.0 if i%2==0 else 0.7))+Vector2(sin(age*7.0+float(i))*extent*0.1,0),extent*0.12,turn+float(i)+age*5.0,Color(1.0,0.66 if i%2==0 else 0.86,0.82 if i%2==0 else 0.93,fade))
		"blast_summer":
			for i in range(10):
				var way := Vector2.from_angle(turn+float(i)*TAU/10.0)
				var spot := at+way*extent*(0.3+out*0.95)+Vector2(0,extent*0.4*age*age)
				if i%2==0:
					canvas.draw_circle(spot,extent*0.08*(1.0-age*0.4),Color(0.2,0.86,0.86,fade))
					canvas.draw_circle(spot-Vector2.ONE*extent*0.025,extent*0.028,Color(1,1,1,fade))
				else:
					draw_spark(canvas,spot,extent*0.16*fade+1.0,Color(1.0,0.76,0.36,fade))
		"blast_halloween":
			for i in range(6):
				var way := Vector2.from_angle(turn+float(i)*TAU/6.0)
				draw_bat(canvas,at+way*extent*(0.3+out*1.05)-Vector2(0,extent*0.25*age),extent*0.24,sin(age*22.0+float(i)),Color(0.45,0.16,0.78,fade) if i%2==0 else Color(1.0,0.55,0.1,fade))


# Aura under the mech. Stays close to the body and see-through, so it is never mistaken for a danger zone.
static func draw_aura(canvas: CanvasItem, look: String, at: Vector2, radius: float, clock: float, still: bool) -> void:
	if look=="aura_original" or not Items.ITEMS.has(look):
		return
	var tone := color(look)
	var t := 0.0 if still else clock
	canvas.draw_circle(at,radius*1.55,Color(tone,0.10))
	canvas.draw_circle(at,radius*1.15,Color(tone,0.12))
	match look:
		"aura_ember":
			for i in range(10):
				var rise := fmod(t*0.55+float(i)*0.37,1.0)
				var spot := at+Vector2(sin(float(i)*2.4+t*1.3)*radius*1.25,radius*(1.1-2.4*rise))
				canvas.draw_circle(spot,(1.0-rise)*radius*0.13+1.5,Color(1.0,0.45+0.4*(1.0-rise),0.15,(1.0-rise)*0.9))
		"aura_ice":
			canvas.draw_arc(at,radius*1.45,0,TAU,40,Color(tone,0.45),3,true)
			for i in range(6):
				var way := Vector2.from_angle(t*0.7+float(i)*TAU/6.0)
				var spot := at+way*radius*1.45
				var side := way.orthogonal()*radius*0.09
				canvas.draw_colored_polygon(PackedVector2Array([spot+way*radius*0.30,spot+side,spot-way*radius*0.18,spot-side]),Color(0.9,0.98,1.0,0.9))
		"aura_storm":
			for i in range(4):
				var start := t*2.2+float(i)*TAU/4.0+floorf(t*9.0)*0.7*float(i%2)
				var line := PackedVector2Array()
				for k in range(5):
					line.append(at+Vector2.from_angle(start+float(k)*0.24)*radius*(1.42+0.16*sin(float(k)*2.7+floorf(t*12.0)+float(i))))
				canvas.draw_polyline(line,Color(tone,0.45),7,true)
				canvas.draw_polyline(line,Color(1,1,1,0.9),2,true)
		"aura_hero":
			for i in range(12):
				var way := Vector2.from_angle(t*0.35+float(i)*TAU/12.0)
				var side := way.orthogonal()*radius*0.10
				var far := radius*(1.75 if i%2==0 else 1.5)+radius*0.08*sin(t*3.0+float(i))
				canvas.draw_colored_polygon(PackedVector2Array([at+way*radius*0.9+side,at+way*far,at+way*radius*0.9-side]),Color(tone,0.42))
		"aura_master":
			# Armour plates that circle the mech in one direction, a dashed ring in the other.
			for i in range(8):
				var way := Vector2.from_angle(t*0.8+float(i)*TAU/8.0)
				var side := way.orthogonal()*radius*0.24
				canvas.draw_colored_polygon(PackedVector2Array([at+way*radius*1.72,at+way*radius*1.62+side,at+way*radius*1.42+side*0.75,at+way*radius*1.42-side*0.75,at+way*radius*1.62-side]),Color(tone if i%2==0 else Color("#ffd45a"),0.72))
			for i in range(6):
				var start := -t*1.2+float(i)*TAU/6.0
				canvas.draw_arc(at,radius*1.26,start,start+0.62,8,Color(tone,0.8),3,true)
		"aura_crystal":
			# Crystals that breathe in and out around the mech.
			for i in range(8):
				var way := Vector2.from_angle(t*0.55+float(i)*TAU/8.0)
				var spot := at+way*radius*(1.5+0.10*sin(t*2.2+float(i)*PI))
				var side := way.orthogonal()*radius*0.13
				var ink := Color(tone,0.85) if i%2==0 else Color(0.78,0.48,1.0,0.85)
				canvas.draw_colored_polygon(PackedVector2Array([spot+way*radius*0.34,spot+side,spot-way*radius*0.24,spot-side]),ink)
				canvas.draw_colored_polygon(PackedVector2Array([spot+way*radius*0.34,spot-way*radius*0.24,spot-side]),Color(1,1,1,0.30))
		"aura_emerald":
			# Cut stones on a golden ring.
			canvas.draw_arc(at,radius*1.5,0,TAU,44,Color(1.0,0.85,0.42,0.55),3,true)
			for i in range(6):
				var spot := at+Vector2.from_angle(t*0.6+float(i)*TAU/6.0)*radius*1.5
				var gem := PackedVector2Array()
				for k in range(7):
					gem.append(spot+Vector2.from_angle(t*0.6+float(i)*TAU/6.0+float(k%6)*TAU/6.0)*radius*0.22)
				canvas.draw_colored_polygon(gem.slice(0,6),Color(tone,0.85))
				canvas.draw_polyline(gem,Color(1.0,0.91,0.55,0.95),2,true)
		"aura_crown":
			canvas.draw_arc(at,radius*1.5,0,TAU,44,Color(tone,0.55),3,true)
			for i in range(5):
				var way := Vector2.from_angle(-t*1.1+float(i)*TAU/5.0)
				draw_spark(canvas,at+way*radius*1.5,radius*0.26,Color(1.0,0.9,0.5,0.95))
		"aura_void":
			for i in range(3):
				var start := -t*1.5+float(i)*TAU/3.0
				for k in range(6):
					var way := Vector2.from_angle(start+float(k)*0.22)
					canvas.draw_circle(at+way*radius*(1.65-0.10*float(k)),radius*(0.16-0.02*float(k)),Color(tone.lightened(0.1*float(k)),0.75-0.09*float(k)))
		"aura_neon":
			# Two frames that turn against each other.
			for i in range(2):
				var corners := PackedVector2Array()
				for k in range(5):
					corners.append(at+Vector2.from_angle(t*(0.9 if i==0 else -0.9)+float(i)*0.4+float(k)*TAU/4.0)*radius*1.62)
				var ink := Color(tone,0.9) if i==0 else Color(1.0,0.17,0.84,0.9)
				canvas.draw_polyline(corners,Color(ink,0.28),9,true)
				canvas.draw_polyline(corners,ink,3,true)
		"aura_magma":
			canvas.draw_arc(at,radius*1.42,0,TAU,40,Color(tone,0.55),5,true)
			canvas.draw_arc(at,radius*1.42,0,TAU,40,Color(1.0,0.86,0.4,0.7),2,true)
			for i in range(7):
				var way := Vector2.from_angle(t*0.4+float(i)*TAU/7.0)
				var side := way.orthogonal()*radius*0.15
				var spot := at+way*radius*(1.42+0.06*sin(t*3.0+float(i)*2.0))
				canvas.draw_colored_polygon(PackedVector2Array([spot+way*radius*0.26,spot+side,spot-way*radius*0.12,spot-side]),Color(0.24,0.08,0.05,0.9))
				canvas.draw_line(spot-way*radius*0.08,spot+way*radius*0.18,Color(1.0,0.72,0.2,0.95),3,true)
		"aura_chrome":
			# Polished arcs; a highlight runs around them.
			for i in range(3):
				var start := t*0.7+float(i)*TAU/3.0
				canvas.draw_arc(at,radius*1.5,start,start+1.5,14,Color(tone,0.85),radius*0.16,true)
				canvas.draw_arc(at,radius*1.55,start,start+1.5,14,Color(1,1,1,0.8),2,true)
			var shine := t*2.6
			canvas.draw_arc(at,radius*1.5,shine,shine+0.35,6,Color(1,1,1,0.95),radius*0.18,true)
		"aura_solar":
			# Corona: rays that flicker, a bright rim and small flares.
			for i in range(16):
				var way := Vector2.from_angle(t*0.25+float(i)*TAU/16.0)
				var side := way.orthogonal()*radius*0.10
				var far := radius*(1.55+(0.32 if i%2==0 else 0.12)+0.12*sin(t*4.0+float(i)*1.7))
				canvas.draw_colored_polygon(PackedVector2Array([at+way*radius*1.2+side,at+way*far,at+way*radius*1.2-side]),Color(tone,0.75) if i%2==0 else Color(1.0,0.92,0.55,0.75))
			canvas.draw_arc(at,radius*1.22,0,TAU,44,Color(1.0,0.94,0.66,0.85),4,true)
			for i in range(3):
				draw_spark(canvas,at+Vector2.from_angle(-t*0.9+float(i)*TAU/3.0)*radius*1.75,radius*0.22,Color(1,1,0.86,0.95))
		"aura_royal":
			# Small crowns on a blue ring.
			canvas.draw_arc(at,radius*1.45,0,TAU,44,Color(0.36,0.61,1.0,0.75),4,true)
			for i in range(6):
				var way := Vector2.from_angle(t*0.5+float(i)*TAU/6.0)
				var side := way.orthogonal()*radius*0.2
				var foot := at+way*radius*1.42
				canvas.draw_colored_polygon(PackedVector2Array([foot-side,foot-side*1.15+way*radius*0.30,foot-side*0.5+way*radius*0.16,foot+way*radius*0.38,foot+side*0.5+way*radius*0.16,foot+side*1.15+way*radius*0.30,foot+side]),Color(tone,0.95))
		"aura_winter":
			for i in range(6):
				var way := Vector2.from_angle(t*0.45+float(i)*TAU/6.0)
				draw_flake(canvas,at+way*radius*1.5,radius*0.24,-t*0.8,Color(tone,0.95))
			for i in range(8):
				var fall := fmod(t*0.3+float(i)*0.29,1.0)
				canvas.draw_circle(at+Vector2(sin(float(i)*2.1+t*0.7)*radius*1.2,radius*(-1.3+2.6*fall)),radius*0.05+1.0,Color(1,1,1,sin(fall*PI)*0.9))
		"aura_blossom":
			for i in range(10):
				var way := Vector2.from_angle(t*0.6+float(i)*TAU/10.0)
				var spot := at+way*radius*(1.42+0.18*sin(t*1.6+float(i)*2.4))
				draw_petal(canvas,spot,radius*(0.20 if i%2==0 else 0.14),t*1.3+float(i)*1.9,Color(tone,0.95) if i%2==0 else Color(1.0,0.90,0.95,0.95))
		"aura_summer":
			# Waves that roll around the mech, with sun glints.
			for i in range(5):
				var start := t*0.9+float(i)*TAU/5.0
				var crest := PackedVector2Array()
				for k in range(9):
					var along := float(k)/8.0
					crest.append(at+Vector2.from_angle(start+along*0.95)*radius*(1.34+0.34*sin(along*PI*0.85)))
				for k in range(8,-1,-1):
					var along := float(k)/8.0
					crest.append(at+Vector2.from_angle(start+along*0.95)*radius*(1.28+0.06*along))
				canvas.draw_colored_polygon(crest,Color(tone,0.7))
				canvas.draw_polyline(crest.slice(0,9),Color(0.94,1.0,0.98,0.95),3,true)
			for i in range(4):
				var beat := 0.8 if still else maxf(0.0,sin(t*2.4+float(i)*1.6))
				draw_spark(canvas,at+Vector2.from_angle(float(i)*TAU/4.0+0.5)*radius*1.75,radius*0.2*beat+0.5,Color(1.0,0.86,0.45,beat))
		"aura_halloween":
			canvas.draw_arc(at,radius*1.32,0,TAU,40,Color(1.0,0.55,0.1,0.55),3,true)
			for i in range(5):
				var way := Vector2.from_angle(t*1.1+float(i)*TAU/5.0)
				draw_bat(canvas,at+way*radius*(1.5+0.08*sin(t*3.0+float(i))),radius*0.34,0.4 if still else sin(t*9.0+float(i)*1.4),Color(tone,0.95))


static func draw_spark(canvas: CanvasItem, at: Vector2, arm: float, tone: Color) -> void:
	var thin := arm*0.2
	canvas.draw_colored_polygon(PackedVector2Array([at+Vector2(0,-arm),at+Vector2(thin,-thin),at+Vector2(arm,0),at+Vector2(thin,thin),at+Vector2(0,arm),at+Vector2(-thin,thin),at+Vector2(-arm,0),at+Vector2(-thin,-thin)]),tone)

# Shiny skins: a band of light runs over the mech and stars twinkle on it. Drawn on top of the picture.
static func draw_shiny(canvas: CanvasItem, tex: Texture2D, at: Vector2, extent: float, clock: float, still: bool) -> void:
	if tex==null:
		return
	var source := Vector2(tex.get_size())
	var scale := extent/maxf(source.x,source.y)
	var corner := at-source*scale*0.5
	if not still:
		var sweep := fmod(clock,2.6)/1.1
		if sweep<1.0:
			for k in range(3):
				var width := source.x*0.07
				var x := (sweep*1.25-0.15)*source.x+width*float(k-1)
				if x>=0.0 and x+width<=source.x:
					canvas.draw_texture_rect_region(tex,Rect2(corner+Vector2(x,0)*scale,Vector2(width,source.y)*scale),Rect2(x,0,width,source.y),Color(2.6,2.6,2.6,0.55 if k==1 else 0.3))
	for i in range(5):
		var beat := 0.8 if still else maxf(0.0,sin(clock*2.6+float(i)*1.9))
		if beat>0.05:
			var spot := at+Vector2(sin(float(i)*2.3+0.4)*0.34,cos(float(i)*3.1)*0.36)*extent
			draw_spark(canvas,spot,extent*0.085*beat,Color(1.0,1.0,0.88,beat))
