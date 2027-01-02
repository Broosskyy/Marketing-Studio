shader_type spatial;
render_mode cull_back;
#include "ding.gdshaderinc"
#include "stoff.gdshaderinc"
varying vec3 wn; varying flat float art; varying flat vec2 rl;
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz; art = floor(COLOR.a * 8. + .5); rl = UV2; lp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() {
	float d = length(VERTEX), nr = 1. - smoothstep(20., 80., d), ro = rl.x, me = step(rl.x, .45) * .35; vec3 c = lin(COLOR.rgb), n = NORMAL, em = vec3(0.), T = normalize(vec3(-wn.z, 1e-4, wn.x) + vec3(1e-3, 0., 0.)), B = normalize(cross(wn, T)); float v = n3(lp * .9), f = n3(lp * 7.); vec2 re = vec2(0.);
	if (art == 1.) { float r = fract(UV.x * 3.2); re.x = (smoothstep(0., .2, r) - smoothstep(.5, .7, r) - .5) * .6 * nr; c *= .86 + .2 * v; c *= 1. - .25 * smoothstep(.55, .9, n3(vec3(lp.x * 2.5, lp.y * .25, lp.z * 2.5))); me = .2; }
	else if (art == 2.) { vec2 u = abs(wn.y) > .6 ? lp.xz : vec2(dot(lp.xz, vec2(wn.z, -wn.x)), lp.y); c *= mix(vec3(1.), stoff(PUTZ, u / 2.), .85) * (.75 + .5 * v); re = rel(PUTZ, u / 2.).xy * .8; vec2 q = abs(fract(u / 4.) - .5); c *= 1. - .35 * smoothstep(.495, .5, max(q.x, q.y)) * nr; }
	else if (art == 3.) { c *= (.7 + .5 * n3(vec3(UV.x * 24., UV.y * 1.3, 3.))) * (1. - .5 * smoothstep(.46, .5, abs(fract(UV.x * 5.) - .5)) * nr); }
	else if (art == 4.) { c = mix(vec3(.02), vec3(.75, .45, .02), step(.5, fract((UV.x + UV.y) * 1.6))) * (.8 + .3 * f); }
	else if (art == 5.) { vec2 q = abs(fract(vec2(UV.x + UV.y, UV.x - UV.y) * 7.) - .5); if (d < 45. && max(q.x, q.y) < .43) discard; }
	else if (art == 6.) { // Schaufenster mit Raum dahinter: Rueckwand mit Regalen, davor Auslage. Rot: Sorte, Gruen: Zufall
		vec3 k = floor(COLOR.rgb * 255. + .5); vec3 r = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.)).xyz); vec3 a = vec3(dot(r, normalize(vec3(-wn.z, 0., wn.x))), r.y, max(-dot(r, normalize(wn)), .06)); vec2 u = UV + vec2(k.g * 3.1, 0.); float nah_ = 1. - smoothstep(18., 45., d);
		float tb = 2.4 / a.z, ty = a.y < 0. ? (-1.25 - u.y) / min(a.y, -.001) : (1.45 - u.y) / max(a.y, .001); vec2 h = u + a.xy * min(tb, ty); float li = night > .3 ? 1. : .8; vec3 grund = .5 + .5 * cos(k.r * 1.7 + vec3(0., 2.1, 4.2)), warm = vec3(1., .86, .66);
		if (ty < tb) c = a.y < 0. ? mix(vec3(.20, .14, .09), vec3(.30, .29, .27), step(.5, fract(k.r * .37))) * (.75 + .25 * step(.5, fract(dot(floor(vec2(h.x, a.z * ty) * 2.5), vec2(.5))))) : vec3(.7) + 1.2 * step(abs(fract(h.x / 1.6) - .5), .22) * step(abs(fract(a.z * ty / 1.1) - .5), .2);
		else { float fa = fract((h.y + 1.25) / .52), rg = floor((h.y + 1.25) / .52), wa = floor(h.x / .23); vec2 z = vec2(wa + k.r * 13., rg + k.g); float hh = .35 + .5 * h21(z); vec3 wf = .5 + .45 * cos(6.28 * h21(z + 3.) + vec3(0., 2., 4.) + k.r); c = mix(vec3(.34, .27, .2) * .6, mix(grund, wf, .65), step(fa, hh) * step(.1, fract(h.x / .23)) * step(rg, 3.5) * step(.12, h21(z + 9.))); c = mix(c, vec3(.42, .34, .26), step(.92, fa) * step(rg, 3.5)); if (rg > 3.5) c = grund * .55 + .15; }
		c *= warm * li * (.55 + .45 * smoothstep(2.6, 0., min(tb, ty) * a.z));
		vec2 q = u + a.xy * (.4 / a.z); float w = floor(q.x / .62); vec2 z = vec2(w, k.r + k.g); float br = .13 + .12 * h21(z), ho = -.62 + .85 * h21(z + 5.) * step(.25, h21(z + 2.)); vec2 e = vec2(abs(fract(q.x / .62) - .5) * .62, q.y); float ku = length(vec2(e.x, max(0., q.y - ho) * 1.1)); if (q.y > -1.2 && ku < br && nah_ > .02) c = mix(c, (.5 + .45 * cos(6.28 * h21(z + 7.) + vec3(0., 2., 4.))) * warm * li * (1.1 - e.x / br * .5), nah_);
		if (q.y < -.95) c = grund * .5 * warm * li;
		em += c * (night > .3 ? 1.15 : .5); c *= .35; ro = .06; me = 0.;
	}
	else if (art == 7.) { // Hecke: Blaetter in zwei Groessen, aussen eine lockere Schicht mit Luecken
		vec2 u = abs(wn.y) > .6 ? lp.xz : vec2(dot(lp.xz, normalize(vec2(wn.z, -wn.x))), lp.y); vec2 z0 = u * 13. + vec2(n3(lp * 5.), n3(lp * 5. + 9.)) * 1.4, z = floor(z0), k = fract(z0) - .5; float h = h21(z), w = h * 6.3; k = vec2(k.x * cos(w) + k.y * sin(w), k.y * cos(w) - k.x * sin(w)); float bl = 1. - smoothstep(.75, 1., length(k * vec2(1.7, 2.9))), na = 1. - smoothstep(12., 32., d), g = n3(lp * 4.) * .6 + n3(lp * 11.) * .5;
		if (ro > .97 && (d > 30. || bl * step(.3, h) < .35)) discard;
		vec3 q = lin(COLOR.rgb); q = mix(vec3(dot(q, vec3(.3, .59, .11))), q, .7) * vec3(1.05, .96, .95); float hk = mix(g, mix(.12, .45 + .8 * h, bl) * (.85 + .3 * k.y), na); if (ro > .97) hk += .25; c = q * mix(vec3(.35, .4, .3), vec3(1.75, 1.6, 1.3), hk) * (.75 + .5 * v); c *= .55 + .45 * smoothstep(-.2, .9, UV.y);
		re = (vec2(h, h21(z + 4.)) - .5) * 1.6 * na * bl + (vec2(n3(lp * 9.), n3(lp * 9. + 7.)) - .5) * 1.2 * nr; ro = mix(.95, .62, bl * na); me = 0.; }
	else if (art == 8.) { vec2 u = abs(wn.y) > .6 ? lp.xz : vec2(dot(lp.xz, vec2(wn.z, -wn.x)), lp.y); vec3 ma = stoff(STEIN, u / 1.3); c *= mix(vec3(1.), ma, .9) * (.8 + .5 * v); re = rel(STEIN, u / 1.3).xy; ro = .92; me = 0.; }
	else c *= .88 + .2 * v;
	if (abs(rl.y) > .01) em = c * (rl.y < 0. ? -rl.y * (.25 + beatk(beat)) : rl.y);
	vec3 vw = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.)).xyz), rf = reflect(vw, normalize(wn)); float fr = pow(max(1. - clamp(dot(n, VIEW), 0., 1.), 0.), 5.), gl = (1. - ro) * (1. - ro) * (art == 2. ? .12 : 1.); em += mix(vec3(.08), mix(vec3(.6, .66, .72), vec3(.2, .35, .6), smoothstep(.0, .7, rf.y)), smoothstep(-.05, .1, rf.y)) * max(.04, 1. - night) * gl * (.05 + .6 * fr + me * c * 1.5);
	ALBEDO = c; ROUGHNESS = clamp(ro + (f - .5) * .15, .05, 1.); METALLIC = me; SPECULAR = .4; EMISSION = em + c * abend(n, VERTEX, INV_VIEW_MATRIX) * 1.2; NORMAL = kipp(n, T, B, re, VIEW_MATRIX);
}
