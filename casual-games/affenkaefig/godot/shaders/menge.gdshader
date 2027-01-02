shader_type spatial;
#include "form.gdshaderinc"
// Publikum: jede Figur tanzt einen eigenen, in tanz gebackenen Tanz (affe.gd tanz_bild); ic: Kleidung, Zufall, Taenze ruhig + 16 * wild, Leuchtstab
uniform vec2 grenze = vec2(-1., 1e5); uniform vec4 grund : source_color = vec4(0.); uniform sampler2DArray lagen : filter_linear_mipmap; uniform sampler2D tanz : filter_nearest, repeat_disable;
varying flat vec4 ic; varying float hand;
void vertex() {
	ic = INSTANCE_CUSTOM; float ph = ic.y, weit = distance(MODEL_MATRIX[3].xz, g_pl.xz); hand = CUSTOM0.w;
	if ((weit < grenze.x && !(IN_SHADOW_PASS && weit < 90.)) || weit >= grenze.y) { // das leichte Netz wirft auch fuer die Nahen den Schatten VERTEX = vec3(0.); } else {
		float wild = step(.5, fract(floor(beat / 16. + ph * .06) * .5)), t = mix(mod(ic.z, 16.), floor(ic.z / 16.), wild), b = beat + (ph - .5) * .22 + floor(ph * 7.) * (t == 3. || t == 8. || t == 13. ? 1. : 2.); int f = int(fract(b * .25) * 64.) * 3, z = int(t + .5) * 11; ivec2 k = ivec2(CUSTOM0.xy * 255. + .5);
		vec4 a0 = texelFetch(tanz, ivec2(f, z + k.x), 0), a1 = texelFetch(tanz, ivec2(f + 1, z + k.x), 0), a2 = texelFetch(tanz, ivec2(f + 2, z + k.x), 0); float w = CUSTOM0.z;
		if (w < .98) { a0 = mix(texelFetch(tanz, ivec2(f, z + k.y), 0), a0, w); a1 = mix(texelFetch(tanz, ivec2(f + 1, z + k.y), 0), a1, w); a2 = mix(texelFetch(tanz, ivec2(f + 2, z + k.y), 0), a2, w); }
		vec4 p = vec4(VERTEX, 1.); vec3 v = vec3(dot(a0, p), dot(a1, p), dot(a2, p)), n = vec3(dot(a0.xyz, NORMAL), dot(a1.xyz, NORMAL), dot(a2.xyz, NORMAL)); float dr = .3 * sin(.785 * beat * .5 + ph * 40.), c = cos(dr), s = sin(dr); mat2 R = mat2(vec2(c, s), vec2(-s, c)); v.xz = R * v.xz; n.xz = R * n.xz;
		VERTEX = v * smoothstep(1.2, 2.0, distance(MODEL_MATRIX[3].xyz + vec3(0., 1.2, 0.), CAMERA_POSITION_WORLD)); NORMAL = n; }
	lp = VERTEX;
}
void fragment() {
	vec3 c = kleid(texture(lagen, vec3(UV, grund.a < .5 ? floor(ic.x + .5) : 0.)), ic.x, grund); float ao = texture(relief, UV).z; vec3 em = vec3(0.); ALBEDO = c * (.35 + .65 * ao); ROUGHNESS = .8; SPECULAR = .3; rand(NORMAL, VIEW, .8, em); EMISSION = em + c * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 1.8 + step(.5, ic.w) * smoothstep(.3, .7, hand) * mix(vec3(.1, 2., 2.4), vec3(2.4, .4, .1), step(.5, fract(ic.y * 7.))) * min(night + .1, 1.);
}
