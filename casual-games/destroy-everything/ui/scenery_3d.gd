extends RefCounted
# Look of the worlds for the camera inside the game: sky, wet ground, lit skyline. Shaders only, no files.
# top of the sky, light at the horizon, haze, clouds, sun or moon, light on the wall, how wet, how much the ground glows
const LOOKS := [
	["#2a2350","#ff9a48","#8f5a48","#d9694a","#ffe0a0","#ffab2e",0.55,0.25],
	["#03101f","#1fb4dc","#1b5168","#1d5a78","#c8f6ff","#3fe6ff",0.75,1.10],
	["#17508f","#ffd59a","#8fa9b0","#f3c9a4","#fff4d0","#ffb861",0.70,0.20],
	["#0a1a50","#63bdf0","#3a6ea6","#5b93cc","#e6f6ff","#7fdcff",0.95,0.45],
	["#160407","#ff5a1c","#74281a","#7a2016","#ffcf7a","#ff6a1e",0.35,1.20],
	["#07031c","#ff2f9c","#4b1a68","#5a1f8c","#ffe45a","#ff3fd0",1.00,1.40]]

const NOISE := """
float hash(vec2 p) { p = fract(p*vec2(0.1031,0.1030)); p += dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*1.7); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1.0,0.0)),f.x),mix(hash(i+vec2(0.0,1.0)),hash(i+vec2(1.0,1.0)),f.x),f.y);
}
"""

const DOME := """shader_type sky;
uniform vec4 top : source_color; uniform vec4 low : source_color; uniform vec4 haze : source_color;
uniform vec4 cloud : source_color; uniform vec4 star : source_color; uniform int world = 0; uniform bool simple = false;
"""+NOISE+"""
void sky() {
	vec3 way = EYEDIR;
	float h = max(way.y,0.0);
	vec3 c = mix(low.rgb,top.rgb,pow(clamp(h*1.7,0.0,1.0),0.55));
	c = mix(haze.rgb,c,smoothstep(0.0,0.10,h));
	// The sun or moon stands where a run starts looking.
	vec3 at = normalize(vec3(-0.20,world==1||world==3 ? 0.52 : 0.27,-1.0));
	float near = max(dot(way,at),0.0);
	float disc = acos(clamp(near,-1.0,1.0));
	float size = world==5 ? 0.21 : world==4 ? 0.10 : 0.075;
	c += low.rgb*pow(near,9.0)*0.55;
	float body = 1.0-smoothstep(size-0.004,size,disc);
	vec3 face = star.rgb*1.25;
	if (world==5) {
		// Striped neon sun.
		float y = (way.y-at.y)/size;
		face = mix(vec3(1.0,0.10,0.55),vec3(1.0,0.80,0.20),clamp(y*0.5+0.55,0.0,1.0))*1.25;
		if (y<0.25) body *= step(0.32-0.22*y,fract(y*4.5));
	}
	if (world==1||world==3) face *= 0.72+0.28*noise(way.xy*38.0);
	c = mix(c,face,body);
	c += star.rgb*0.35*exp(-max(disc-size,0.0)*14.0);
	if (!AT_CUBEMAP_PASS && !simple) {
		vec2 plane = way.xz/max(way.y+0.10,0.05);
		if (world!=2) {
			vec2 p = way.xz/(abs(way.y)+0.6)*95.0;
			float s = hash(floor(p));
			c += vec3(0.9,0.95,1.0)*step(0.985,s)*(1.0-smoothstep(0.05,0.42,length(fract(p)-0.5)))*smoothstep(0.12,0.5,h)*(1.0-body);
		}
		float f = noise(plane*0.9)*0.55+noise(plane*2.1+7.0)*0.30+noise(plane*4.7+3.0)*0.15;
		float thick = smoothstep(0.47,0.80,f)*smoothstep(0.02,0.20,h)*(world==5 ? 0.45 : 0.85);
		vec3 lit = mix(cloud.rgb*0.55,cloud.rgb+low.rgb*0.45,smoothstep(0.45,0.70,noise(plane*1.4+vec2(0.0,0.35))));
		c = mix(c,lit,thick);
		if (world==3||world==1) {
			// Curtains of northern light.
			float wave = noise(vec2(plane.x*0.8,2.0))*1.4+plane.y*0.35;
			float band = pow(max(0.0,1.0-abs(fract(wave)-0.5)*2.6),2.0)*(0.55+0.45*noise(vec2(plane.x*7.0,1.0)));
			c += mix(vec3(0.05,0.95,0.55),vec3(0.35,0.35,1.0),clamp(h*1.8,0.0,1.0))*band*smoothstep(0.10,0.34,h)*(world==3 ? 0.60 : 0.22);
		}
	}
	COLOR = c;
}"""

const GROUND := """shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
uniform sampler2D picture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 times = vec2(1.0); uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 trim : source_color; uniform float wet = 0.5; uniform float glow = 0.3; uniform vec2 area = vec2(50.0);
uniform bool still = false; uniform bool simple = false;
varying vec2 at;
"""+NOISE+"""
void vertex() { at = VERTEX.xz+area*0.5; }
void fragment() {
	vec2 uv = UV*times;
	vec3 c = texture(picture,uv).rgb;
	float light = dot(c,vec3(0.33));
	if (simple) {
		// Slow devices: only the picture and the light at the wall.
		vec2 left = min(at,area-at);
		ALBEDO = c*tint.rgb;
		ROUGHNESS = 0.7;
		EMISSION = trim.rgb*exp(-max(min(left.x,left.y),0.0)*0.85)*0.15;
	} else {
	// Plates stand out: the picture itself is the relief.
	float e = 0.0025;
	float dx = dot(texture(picture,uv+vec2(e,0.0)).rgb,vec3(0.33))-light;
	float dy = dot(texture(picture,uv+vec2(0.0,e)).rgb,vec3(0.33))-light;
	float large = noise(at*0.22)*0.6+noise(at*0.75+9.0)*0.4;
	float water = smoothstep(0.50,0.74,large)*wet;
	vec3 bump = normalize(vec3(-dx*6.0*(1.0-water),1.0,-dy*6.0*(1.0-water)));
	NORMAL = normalize((VIEW_MATRIX*vec4(bump,0.0)).xyz);
	// Calmer and darker than what stands on it, so that mechs and enemies catch the eye.
	c = mix(vec3(light),c,0.72)*tint.rgb*mix(0.74,0.60,water)*(0.88+0.24*noise(at*0.33+4.0));
	float colour = max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));
	float lines = smoothstep(0.16,0.42,colour)*smoothstep(0.10,0.45,max(c.r,max(c.g,c.b)));
	float wave = still ? 0.7 : 0.55+0.75*pow(max(0.0,sin((at.x+at.y)*0.30-TIME*1.6)),6.0);
	vec2 rest = min(at,area-at);
	float wall = exp(-max(min(rest.x,rest.y),0.0)*0.85);
	ALBEDO = c;
	ROUGHNESS = mix(0.85,0.55,water);
	SPECULAR = mix(0.12,0.22,water);
	EMISSION = c*lines*wave*glow+trim.rgb*wall*0.22*(0.5+0.9*light);
	}
}"""

# Houses around the arena: 0 rows of windows, 1 lava in the cracks, 2 clear ice.
const TOWN := """shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
uniform int kind = 0; uniform vec4 trim : source_color; uniform vec4 warm : source_color = vec4(1.0,0.72,0.36,1.0);
uniform vec4 haze : source_color; uniform bool still = false;
varying vec3 at; varying vec3 way;
"""+NOISE+"""
void vertex() { at = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; way = NORMAL; }
void fragment() {
	vec3 base = pow(COLOR.rgb,vec3(2.2));
	float lamp = 1.0-COLOR.a;
	ALBEDO = base*(1.0-lamp);
	ROUGHNESS = 0.35; SPECULAR = 0.5;
	EMISSION = base*lamp*1.6;
	float t = still ? 0.0 : TIME;
	if (kind==0 && abs(way.y)<0.4 && lamp<0.5) {
		float along = abs(way.x)>abs(way.z) ? at.z : at.x;
		vec2 p = vec2(along/0.62,at.y/0.80);
		vec2 cell = floor(p); vec2 f = fract(p);
		float pane = step(0.20,f.x)*step(f.x,0.80)*step(0.26,f.y)*step(f.y,0.74);
		float r = hash(cell+floor(vec2(COLOR.r,COLOR.g)*97.0));
		float on = step(0.60,r)*(r>0.985 ? step(0.0,sin(t*3.0+cell.x)) : 1.0);
		vec3 tone = r>0.90 ? trim.rgb : mix(warm.rgb,vec3(1.0,0.92,0.75),fract(r*13.0));
		// Far away the panes melt into an even shimmer instead of flickering.
		float fine = 1.0-smoothstep(0.25,0.8,max(fwidth(p.x),fwidth(p.y)));
		EMISSION += tone*mix(0.10,pane*on,fine)*1.15*step(0.9,at.y);
		ALBEDO *= 1.0-0.4*pane*fine;
	} else if (kind==1) {
		float v = noise(at.xy*1.1+at.z*0.7)*0.6+noise(at.zy*2.6)*0.4;
		float crack = 1.0-smoothstep(0.0,0.045,abs(v-0.5));
		EMISSION += vec3(1.0,0.26,0.04)*crack*(1.5+0.5*sin(t*1.5+at.y))*smoothstep(9.0,0.0,at.y);
	} else if (kind==2) {
		float rim = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),2.0);
		EMISSION += vec3(0.35,0.75,1.0)*(rim*0.7+0.12*noise(at.xy*1.5));
		ROUGHNESS = 0.08; SPECULAR = 0.9;
	}
	// Mist at the feet of the town.
	EMISSION += haze.rgb*exp(-max(at.y,0.0)*0.42)*0.35;
}"""

static var made := {}

static func _shader(name: String, code: String) -> Shader:
	if not made.has(name):
		var shader := Shader.new()
		shader.code = code
		made[name] = shader
	return made[name]

static func dome(region: int) -> Sky:
	var look: Array = LOOKS[region]
	var paint := ShaderMaterial.new()
	paint.shader = _shader("dome",DOME)
	for i in range(5): paint.set_shader_parameter(["top","low","haze","cloud","star"][i],Color(look[i]))
	paint.set_shader_parameter("world",region)
	var sky := Sky.new()
	sky.sky_material = paint
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	return sky

static func ground(region: int, picture: Texture2D, times: Vector2, area: Vector2, still: bool) -> ShaderMaterial:
	var look: Array = LOOKS[region]
	var paint := ShaderMaterial.new()
	paint.shader = _shader("ground",GROUND)
	paint.set_shader_parameter("picture",picture)
	paint.set_shader_parameter("times",times)
	paint.set_shader_parameter("trim",Color(look[5]))
	paint.set_shader_parameter("wet",look[6])
	paint.set_shader_parameter("glow",look[7])
	paint.set_shader_parameter("area",area)
	paint.set_shader_parameter("still",still)
	return paint

static func town(region: int, still: bool, stone: bool = false) -> ShaderMaterial:
	var look: Array = LOOKS[region]
	var paint := ShaderMaterial.new()
	paint.shader = _shader("town",TOWN)
	paint.set_shader_parameter("kind",0 if not stone else 1 if region==4 else 2)
	paint.set_shader_parameter("trim",Color(look[5]))
	paint.set_shader_parameter("haze",Color(look[2]))
	paint.set_shader_parameter("still",still)
	return paint
