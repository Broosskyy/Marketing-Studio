shader_type spatial;
render_mode skip_vertex_transform;
#include "form.gdshaderinc"
// Einwohner (einwohner.gd): die Instanzmatrix traegt Beginn, Tempo, Groesse | Richtung | Laenge, Taetigkeit, Zufall | Anfang. Der Shader laesst sie gehen und tun.
global uniform float volk;
uniform vec2 grenze = vec2(-1., 1e5); uniform vec4 grund : source_color = vec4(0.); uniform sampler2DArray lagen : filter_linear_mipmap; uniform sampler2D tanz : filter_nearest, repeat_disable; uniform float dauer[36];
varying flat float lage;
void vertex() {
	vec3 was = MODEL_MATRIX[0].xyz, dir = MODEL_MATRIX[1].xyz, wie = MODEL_MATRIX[2].xyz, p = MODEL_MATRIX[3].xyz; float seit = max(0., volk - was.x), weg = min(seit * was.y, wie.x), zu = wie.z; p += dir * weg; lage = INSTANCE_CUSTOM.x;
	float weit = distance(p.xz, g_pl.xz); int tu = int(wie.y + .5); vec3 w = p, n = vec3(0., 1., 0.);
	if (was.z > 0. && (weit >= grenze.x || (IN_SHADOW_PASS && weit < 90.)) && weit < grenze.y) { // das leichte Netz wirft auch fuer die Nahen den Schatten
		float ph = tu < 14 ? (beat + floor(zu * 7.)) * .25 : tu < 16 ? weg / (dauer[tu] * was.z) + zu : seit / dauer[tu] + zu; int f = int(fract(ph) * 64.) * 3, z = tu * 11; ivec2 k = ivec2(CUSTOM0.xy * 255. + .5);
		vec4 a0 = texelFetch(tanz, ivec2(f, z + k.x), 0), a1 = texelFetch(tanz, ivec2(f + 1, z + k.x), 0), a2 = texelFetch(tanz, ivec2(f + 2, z + k.x), 0); float g = CUSTOM0.z;
		if (g < .98) { a0 = mix(texelFetch(tanz, ivec2(f, z + k.y), 0), a0, g); a1 = mix(texelFetch(tanz, ivec2(f + 1, z + k.y), 0), a1, g); a2 = mix(texelFetch(tanz, ivec2(f + 2, z + k.y), 0), a2, g); }
		vec4 q = vec4(VERTEX, 1.); vec3 v = vec3(dot(a0, q), dot(a1, q), dot(a2, q)) * was.z; n = vec3(dot(a0.xyz, NORMAL), dot(a1.xyz, NORMAL), dot(a2.xyz, NORMAL)); vec2 d = normalize(dir.xz + vec2(1e-6, 0.)); mat2 R = mat2(vec2(d.y, -d.x), d); v.xz = R * v.xz; n.xz = R * n.xz;
		w = p + v * smoothstep(.9, 1.6, distance(p + vec3(0., 1.2, 0.), CAMERA_POSITION_WORLD)) * smoothstep(0., 12., grenze.y - weit); }
	lp = VERTEX; VERTEX = (VIEW_MATRIX * vec4(w, 1.)).xyz; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.)).xyz);
}
void fragment() { vec3 c = kleid(texture(lagen, vec3(UV, grund.a < .5 ? floor(lage + .5) : 0.)), lage, grund); float ao = texture(relief, UV).z; vec3 em = vec3(0.); ALBEDO = c * (.35 + .65 * ao); ROUGHNESS = .8; SPECULAR = .3; rand(NORMAL, VIEW, .5, em); EMISSION = em + c * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 1.6; }
