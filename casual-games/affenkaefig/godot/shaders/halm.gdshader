shader_type spatial;
render_mode cull_disabled, skip_vertex_transform, diffuse_burley;
#include "common.gdshaderinc"
#include "platz.gdshaderinc"
#include "laterne.gdshaderinc"
global uniform sampler2D karte : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
global uniform sampler2D maske : filter_linear, repeat_disable;
global uniform sampler2D platz : filter_linear, repeat_disable;
uniform vec2 mitte; uniform vec2 innen; uniform float S = 64.; uniform float R = .3; uniform float breit = 1.; uniform vec4 loch = vec4(0.); // loch: innen uebernimmt der dichte Rasen
uniform vec4 halle[3]; uniform vec2 halb[3];
varying vec3 vg; varying vec3 bl; varying vec4 hm; varying float hw; varying float hh; // Hoehe am Halm, Seite, Zufall, trocken
void vertex() {
	float i = float(INSTANCE_ID); vec3 o = fract(vec3(i * .754877, i * .569840, i * .438579)); o.xz = vec2(h21(vec2(i, 3.1)), h21(vec2(i * .37, 91.7))); o.y = h21(vec2(i * 1.3, 17.)); vec2 gp = o.xz * S; gp += floor((mitte - gp) / S + .5) * S; vec2 gu = (gp - BX.xy) / BX.zw; vec3 mk = textureLod(maske, gu, 0.).rgb, gc = textureLod(karte, gu, 0.).rgb; vec2 pu = (gp - vec2(-720., -700.)) / vec2(1856., 1344.);
	float pz = any(greaterThan(abs(pu - .5), vec2(.5))) ? 0. : step(.4, textureLod(platz, pu, 0.).r), gn = smoothstep(-.05, .02, gc.g - max(gc.r, gc.b)), wi = n3(vec3(gp * .045, 4.)) + .35 * (n3(vec3(gp * .31, 7.)) - .5), hoch = smoothstep(.52, .64, wi); float wiesig = step(fract(o.y * 57.), hoch); float weg = length(gp - mitte);
	float da = smoothstep(.45, .7, gn) * (1. - smoothstep(.12, .3, mk.r + mk.b + pz)), gs = da * smoothstep(S * .5, S * .34, weg) * mix(.8, 1.1, hoch) * (.75 + .5 * fract(o.y * 91.)); float tr = tritt(gp); gs *= step(tr, o.y * 1.6) * (1. - .6 * tr);
	for (int k = 0; k < 3; k++) { vec2 q = gp - halle[k].xy; if (abs(dot(q, halle[k].zw)) < halb[k].x + 1.5 && abs(dot(q, vec2(-halle[k].w, halle[k].z))) < halb[k].y + 1.) gs = 0.; }
	// Ein Halm: UV = Platz im Bueschel, UV2 = Zufall, VERTEX.x Seite, VERTEX.y Hoehe
	float a0 = o.y * 62.8; vec2 wu = gp + R * vec2(UV.x * cos(a0) - UV.y * sin(a0), UV.x * sin(a0) + UV.y * cos(a0)); float z1 = UV2.x, z2 = UV2.y, t = VERTEX.y, dk = length(wu - CAMERA_POSITION_WORLD.xz); gs *= step(loch.z, max(abs(wu.x - innen.x), abs(wu.y - innen.y)) + (z2 - .5) * 2.);
	float wh = smoothstep(.50, .72, n3(vec3(wu * .045, 4.)) + .35 * (n3(vec3(wu * .31, 7.)) - .5)), h = gs * mix(mix(.055, .135, z1) * mix(1., 1.5, step(.5, loch.z)), mix(.20, .62, z1 * z1), wh * (.4 + .6 * wiesig)), al = z2 * 6.2832 + a0, neig = mix(.35, 1.05, fract(z1 * 7.3)) * mix(1., .7, wiesig), w = breit * mix(.0032, .0060, fract(z2 * 9.1)) * (1. + wiesig * .2); w = max(w, dk * .00075 * breit) * (1. - t * t) * step(.02, gs);
	float wind = (sin(TIME * 1.7 + wu.x * .35 + wu.y * .2) + .6 * sin(TIME * 3.9 + wu.y * 1.3 + wu.x * .7)) * .10 + .07; vec2 ri = vec2(cos(al), sin(al)) * neig + vec2(.8, .5) * wind * (1. + wiesig); float bo = t * t; vec3 p = vec3(ri.x * bo * h, t * h * (1. - .28 * neig * t), ri.y * bo * h);
	vec3 quer = normalize(vec3(-sin(al), 0., cos(al))); vec3 zk = normalize(vec3(CAMERA_POSITION_WORLD.x - wu.x, 0., CAMERA_POSITION_WORLD.z - wu.y) + 1e-4), qk = vec3(-zk.z, 0., zk.x); quer = normalize(mix(quer, qk * sign(dot(quer, qk) + 1e-4), .6)); p += quer * VERTEX.x * w;
	vec3 wo = vec3(wu.x + p.x, hgt(wu) + p.y - .01, wu.y + p.z); if (gs < .05) wo.y = -999.; vec3 tg = normalize(vec3(ri.x * 2. * t, 1., ri.y * 2. * t)), no = normalize(cross(quer, tg)); if (no.y < 0.) no = -no; no = normalize(no + vec3(0., 1.1, 0.) + quer * VERTEX.x * .5);
	float tro = smoothstep(.55, .95, fract(z1 * 13.7) * .6 + .55 * n3(vec3(wu * .13, 9.))); hm = vec4(t, VERTEX.x, z2, tro); hw = dk; hh = h; vg = wiese(photo(gc), wu); bl = buehnenlicht(gp) + laterne(vec3(gp.x, hgt(gp), gp.y), vec3(0., 1., 0.)) * .4; VERTEX = (VIEW_MATRIX * vec4(wo, 1.)).xyz; NORMAL = normalize(mat3(VIEW_MATRIX) * no);
}
void fragment() {
	float l = dot(vg, vec3(.3, .59, .11)), t = hm.x; vec3 gr = mix(vec3(.075, .118, .030), vec3(.125, .150, .042), hm.z), st = vec3(.30, .245, .125), c = mix(gr, st, hm.w * (.35 + .65 * t)); c *= clamp(l / .085, .65, 1.45); c = mix(c, vg, mix(.3, .8, smoothstep(8., 45., hw)));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	c *= 1.35;
#endif

	c *= mix(mix(.45, .28, smoothstep(.1, .35, hh)), 1.4, t) * (.86 + .28 * abs(hm.y)); ALBEDO = c; ROUGHNESS = .62; SPECULAR = .3 * t; BACKLIGHT = c * vec3(.75, .85, .25) * t; AO = mix(.35, 1., t); AO_LIGHT_AFFECT = .5; EMISSION = c * bl * 1.7;
}
