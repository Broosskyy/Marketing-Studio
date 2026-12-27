shader_type spatial;
#include "common.gdshaderinc"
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
	vec2 g = (wp.xz - BX.xy) / BX.zw; vec3 mk = texture(maske, g).rgb; float wa = smoothstep(.4, .6, mk.r), d = length(VERTEX), nr = 1. - smoothstep(18., 95., d), n1 = 1. - smoothstep(5., 26., d);
	vec3 c = photo(org.z > .5 ? texture(luft, (wp.xz - org.xy) / 256.).rgb : texture(karte, g).rgb);
	float gn = smoothstep(.0, .09, c.g * 1.02 - max(c.r, c.b)), f = mix(.5, fbm(vec3(wp.xz * 2.1, 2.)), nr), f3 = mix(.5, fbm(vec3(wp.xz * 9., 7.)), n1), hd = smoothstep(.35, .75, mk.b);
	float det = mix(.68 + .64 * f, .86 + .28 * f, hd) * mix(1., .55 + .9 * f3, n1 * mix(.9, .35, hd)); c *= mix(1., det, nr); c = mix(c, c * vec3(1.02, 1.06, .92), gn * .6);
	ALBEDO = mix(c, vec3(.006, .024, .034), wa * .92); ROUGHNESS = mix(.95, .06, wa); SPECULAR = mix(.35, .6, wa);
	if (wa > .1) { float t = TIME * .7; vec2 q = wp.xz * .42; float k = 1. - smoothstep(60., 500., d); vec3 b = vec3(n3(vec3(q + t, t * .4)) + .5 * n3(vec3(q * 2.7 - t, 1.)) - .75, 0., n3(vec3(q - t, 4. + t * .4)) + .5 * n3(vec3(q * 2.7 + t, 9.)) - .75) * .13 * (.15 + .85 * k); NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(b, 0.)).xyz * wa); }
	else if (nr > .01) NORMAL = bump(NORMAL, VERTEX, (f * .1 + f3 * .035 * n1) * (1. - hd * .8), nr * .8);
}
