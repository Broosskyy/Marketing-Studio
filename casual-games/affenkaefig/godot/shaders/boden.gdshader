shader_type spatial;
#include "common.gdshaderinc"
#include "stoff.gdshaderinc"
global uniform sampler2D karte : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
global uniform sampler2D maske : filter_linear, repeat_disable;
uniform sampler2D luft : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 org = vec3(0.);
uniform float weit = 0.;
varying vec3 wp;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; w.y = hgt(w.xz); NORMAL = hnor(w.xz, weit > .5 ? 24. : 4.);
	if (weit > .5) w.y -= 7. * (1. - smoothstep(g_pl.w - 150., g_pl.w - 20., length(w.xz - g_pl.xz)));
	wp = w; VERTEX.y = w.y;
}
void fragment() {
	vec2 g = (wp.xz - BX.xy) / BX.zw, ug = (wp.xz - org.xy) / 256.; vec3 mk = texture(maske, g).rgb; float wa = smoothstep(.4, .6, mk.r), d = length(VERTEX), nah = org.z > .5 ? 1. - smoothstep(22., 110., d) : 1. - smoothstep(22., 90., d);
	vec3 fern = photo(org.z > .5 ? texture(luft, ug).rgb : texture(karte, g).rgb), c = fern; vec2 re = vec2(0.); float ro = .95;
	// Nah am Spieler echtes Material, nur der Farbton kommt weich aus dem Luftbild
	if (nah > 0. && weit < .5) {
		vec3 w = photo(org.z > .5 ? textureLod(luft, ug, 4.).rgb : textureLod(karte, g, 0.).rgb); float l = dot(w, vec3(.3, .59, .11)), n = n3(vec3(wp.xz * .09, 3.)), hof = smoothstep(.4, .8, mk.b);
		vec2 u = wp.xz; vec3 a = stoff2(WIESE, u / 2.2, n), b = stoff2(SCHOTTER, u / 3., n); float gn = smoothstep(-.03, .012, w.g - max(w.r, w.b) + (dot(a, vec3(.33)) - 1.) * .02 + (n - .5) * .03);
		float hell = clamp(pow(l / .13, .45), .72, 1.35); vec3 gr = mix(vec3(.085, .125, .042), vec3(.15, .165, .07), n) * mix(vec3(1.), a, .85), er = mix(vec3(.235, .215, .175), vec3(.22, .212, .197), hof) * b;
		vec3 m = mix(er, gr, gn) * hell; m = mix(m, m * clamp(w / max(l, .02) , .6, 1.5), .35); c = mix(fern, m, nah);
		vec3 ra = rel(WIESE, u / 2.2), rb = rel(SCHOTTER, u / 3.), r = mix(rb, ra, gn); re = r.xy * nah * (1. - wa); ro = mix(.95, r.z, nah);
	}
	ALBEDO = mix(c, vec3(.006, .024, .034), wa * .92); ROUGHNESS = mix(ro, .06, wa); SPECULAR = mix(.3, .6, wa); vec3 N = NORMAL;
	if (wa > .1) { float t = TIME * .7; vec2 q = wp.xz * .42; float k = 1. - smoothstep(60., 500., d); vec3 b = vec3(n3(vec3(q + t, t * .4)) + .5 * n3(vec3(q * 2.7 - t, 1.)) - .75, 0., n3(vec3(q - t, 4. + t * .4)) + .5 * n3(vec3(q * 2.7 + t, 9.)) - .75) * .13 * (.15 + .85 * k); N = normalize(N + (VIEW_MATRIX * vec4(b, 0.)).xyz * wa); }
	NORMAL = kipp(N, vec3(1., 0., 0.), vec3(0., 0., -1.), re, VIEW_MATRIX);
}
