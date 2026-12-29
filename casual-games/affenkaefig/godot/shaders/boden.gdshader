shader_type spatial;
#include "common.gdshaderinc"
#include "stoff.gdshaderinc"
#include "platz.gdshaderinc"
#include "laterne.gdshaderinc"
global uniform sampler2D karte : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
global uniform sampler2D maske : filter_linear, repeat_disable;
global uniform sampler2D platz : filter_linear, repeat_disable;
uniform sampler2D luft : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 org = vec3(0.);
uniform float weit = 0.;
varying vec3 wp;
float f_(vec2 u) { return n3(vec3(u * 5., 9.)); }
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
const vec3 HOF = vec3(.17, .17, .175);
#else
const vec3 HOF = vec3(.125, .126, .13);
#endif
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; w.y = hgt(w.xz); NORMAL = hnor(w.xz, weit > .5 ? 24. : 4.);
	if (weit > .5) w.y -= 7. * (1. - smoothstep(g_pl.w - 150., g_pl.w - 20., length(w.xz - g_pl.xz)));
	wp = w; VERTEX.y = w.y;
}
void fragment() {
	float hart_ = 0., tri_ = 0.; vec2 g = (wp.xz - BX.xy) / BX.zw, ug = (wp.xz - org.xy) / 256.; vec3 mk = texture(maske, g).rgb; float wa = smoothstep(.4, .6, mk.r), d = length(VERTEX), nah = org.z > .5 ? 1. - smoothstep(22., 110., d) : 1. - smoothstep(22., 90., d);
	vec3 fern = photo(org.z > .5 ? texture(luft, ug).rgb : texture(karte, g).rgb), c; fern = wiese(fern, wp.xz); c = fern; vec2 re = vec2(0.); float ro = .95;
	// Nah am Spieler echtes Material, nur der Farbton kommt weich aus dem Luftbild
	if (nah > 0. && weit < .5) {
		vec3 w = photo(org.z > .5 ? textureLod(luft, ug, 4.).rgb : textureLod(karte, g, 0.).rgb); float l = dot(w, vec3(.3, .59, .11)), n = n3(vec3(wp.xz * .09, 3.)), hof = smoothstep(.4, .8, mk.b);
		vec2 u = wp.xz; vec3 a = stoff2(WIESE, u / 2.2, n), b = stoff2(SCHOTTER, u / 3., n); float gn = smoothstep(-.045, .03, w.g - max(w.r, w.b) + (dot(a, vec3(.33)) - 1.) * .05 + (n - .5) * .05 + (h21(floor(u * 60.)) - .5) * .012);
		float hell = clamp(pow(max(l / .13, 0.), .45), .72, 1.35); vec3 gr = mix(vec3(.085, .125, .042), vec3(.15, .165, .07), n) * mix(vec3(1.), a, .85), tr = vec3(.20, .172, .092) * mix(vec3(1.), a * vec3(1., .95, 1.), .9) * (.8 + .4 * n3(vec3(u * .5, 6.))), er = mix(mix(tr, vec3(.19, .165, .12) * b, smoothstep(.6, .72, n3(vec3(u * .16, 5.)))), vec3(.22, .212, .197) * b, hof);
		vec2 pu = (wp.xz - vec2(-720., -700.)) / vec2(1856., 1344.); vec3 pz = any(greaterThan(abs(pu - .5), vec2(.5))) ? vec3(0.) : texture(platz, pu).rgb; float hart = max(smoothstep(.35, .65, mk.g) * (1. - gn), smoothstep(.5 - .03, .5 + .03, pz.r + (n3(vec3(u * 1.7, 2.)) - .5) * .05)), bet = max(smoothstep(.45, .55, pz.b), (1. - step(.001, pz.r)) * step(.5, n3(vec3(floor(u / 24.), 4.))));
		vec3 as = HOF * mix(vec3(1.), stoff2(ASPHALT, u / 4., n), 1.2) * (.85 + .3 * n), be = vec3(.36, .35, .325) * mix(vec3(1.), stoff(PUTZ, u / 3.), .9) * (.82 + .3 * n); vec2 fu = abs(fract(vec2(dot(u, vec2(.966, -.257)), dot(u, vec2(.257, .966))) / 5.) - .5); float jb = .003 + d * .0004; float jo = smoothstep(.494 - jb, .494 + jb * .5, max(fu.x, fu.y)) * (1. - smoothstep(25., 70., d)); be *= 1. - .45 * jo; float fl = smoothstep(.62, .8, n3(vec3(u * .22, 8.))) * smoothstep(.4, .7, n3(vec3(u * 1.3, 1.))); vec3 ha_ = mix(as, be, bet) * (1. - .35 * fl); ha_ = mix(ha_, gr * .8, jo * bet * smoothstep(.6, .75, n3(vec3(u * .9, 3.))) * .8); ha_ = mix(ha_, vec3(.62, .42, .03) * (.7 + .4 * f_(u)), smoothstep(.93, .97, pz.g) * .85);
		vec3 m = mix(mix(er, gr, gn), ha_, hart) * hell; m = wiese(m, u); m = mix(m, m * clamp(w / max(l, .02) , .6, 1.5), .35 * (1. - hart * .7)); float tr_ = tritt(u) * (1. - hart);
		if (tr_ > .01) { float ma = smoothstep(.55, .75, n3(vec3(u * .35, 11.)) + (dot(b, vec3(.33)) - 1.) * .12), hm = smoothstep(.42, .6, n3(vec3(u * 1.9, 5.)) + (dot(a, vec3(.33)) - 1.) * .3); vec3 st = mix(vec3(.27, .235, .13), vec3(.19, .20, .085), hm) * mix(vec3(1.), a, .9), ms = vec3(.125, .095, .062) * mix(vec3(1.), b, .8); // platte Halme, dazwischen blanke Erde
			st = mix(st, ms, ma); vec2 z = floor(u * 7.), k = fract(u * 7.) - .5; float h = h21(z), w = h * 40.; k = vec2(k.x * cos(w) - k.y * sin(w), k.x * sin(w) + k.y * cos(w)); // Konfetti und Becher
			float nn = 1. - smoothstep(9., 24., d); if (h > .955) st = mix(st, h > .992 ? vec3(.62, .60, .55) : .28 + .25 * cos(h * 900. + vec3(0., 2.1, 4.2)), nn * step(abs(k.x), h > .992 ? .3 : .2) * step(abs(k.y), h > .992 ? .22 : .09)); m = mix(m, st, tr_); }
		c = mix(fern, m, nah); hart_ = hart * nah; tri_ = tr_ * nah;
		vec3 ra = rel(WIESE, u / 2.2), rb = rel(SCHOTTER, u / 3.), r = mix(mix(rb, ra, max(gn, 1. - hof)), rel(ASPHALT, u / 4.), hart); re = r.xy * nah * (1. - wa); ro = mix(.95, r.z, nah);
	}
	if (nah < 1. && weit < .5) c = mix(c, vec3(.185, .165, .085) * (.8 + .4 * n3(vec3(wp.xz * .3, 6.))), tritt(wp.xz) * (1. - nah) * .85);
	vec2 na = nass(wp.xz) * vec2(1., max(hart_, tri_ * .9)); float fe = max(hart_, .35 + .5 * tri_) * na.x; c *= 1. - fe * mix(.36, .6, na.y); ro = mix(ro, mix(.42, .05, na.y), na.x * max(hart_, max(tri_ * .6, na.y))); re *= 1. - na.y; vec3 bl_ = buehnenlicht(wp.xz);
	EMISSION = c * (bl_ * 1.7 + laterne(wp, vec3(0., 1., 0.))) + spiegelung(wp, normalize(wp - CAMERA_POSITION_WORLD), vec2(na.x * max(hart_, tri_ * .5), na.y)) + bl_ * na.y * .22 + scannen(wp, vec3(0., 1., 0.));
	ALBEDO = mix(c, vec3(.006, .024, .034), wa * .92); ROUGHNESS = mix(ro, .06, wa); SPECULAR = mix(mix(.3, .55, max(na.y, na.x * hart_)), .6, wa); vec3 N = NORMAL; if (na.y > .1 && d < 30.) N = normalize(N + (VIEW_MATRIX * vec4(ringe(wp.xz, .35 * na.y), 0.)).xyz);
	if (wa > .1) { float t = TIME * .7; vec2 q = wp.xz * .42; float k = 1. - smoothstep(60., 500., d); vec3 b = vec3(n3(vec3(q + t, t * .4)) + .5 * n3(vec3(q * 2.7 - t, 1.)) - .75, 0., n3(vec3(q - t, 4. + t * .4)) + .5 * n3(vec3(q * 2.7 + t, 9.)) - .75) * .13 * (.15 + .85 * k); N = normalize(N + (VIEW_MATRIX * vec4(b, 0.)).xyz * wa); }
	NORMAL = kipp(N, vec3(1., 0., 0.), vec3(0., 0., -1.), re, VIEW_MATRIX);
}
