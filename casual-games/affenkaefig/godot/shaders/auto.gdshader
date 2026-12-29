shader_type spatial;
render_mode cull_back;
#include "common.gdshaderinc"
#include "laterne.gdshaderinc"
uniform vec4 lack : source_color = vec4(.5, .1, .1, 1.);
uniform vec3 rad = vec3(1.3, -1.25, .34); // z vorn, z hinten, Radius
uniform vec4 mass = vec4(.92, .94, 1.53, 0.); // Halbbreite, Guertellinie, Dach, Bauart (0 Kombi, 1 Sport, 2 Van, 3 Security)
uniform vec2 ende = vec2(-2.1, 2.1);
varying vec3 lp; varying vec3 ln;
void vertex() { lp = VERTEX; ln = NORMAL; }
float kasten(vec2 p, vec2 m, vec2 h, float r, float e) { vec2 q = abs(p - m) - h + r; return 1. - smoothstep(-e, e, length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r); }
float linie(float x, float w, float e) { return 1. - smoothstep(w, w + e, abs(x)); }
void fragment() {
	vec3 p = lp, n = normalize(ln); float ax = abs(p.x), d = length(VERTEX), e = clamp(d * .0011, .003, .06), nr = 1. - smoothstep(14., 45., d), G = mass.y, H = mass.z, art = mass.w;
	float r1 = length(p.zy - vec2(rad.x, rad.z)), r2 = length(p.zy - vec2(rad.y, rad.z)), rr = min(r1, r2); if (rr < rad.z + .06 && ax > mass.x - .3 && abs(n.x) > .35) discard;
	float seite = smoothstep(.45, .62, abs(n.x)), vorn = smoothstep(.55, .7, n.z), hint = smoothstep(.55, .7, -n.z);
	vec3 c = lack.rgb; float ro = .32, me = .2, gl = 0.; vec3 em = vec3(0.);
	if (art > 1.5 && art < 2.5) c = mix(c, vec3(.78, .74, .64), smoothstep(G - .05 - e, G - .05 + e, p.y));
	if (art > 2.5) { float s = step(abs(p.y - .7), .13) * seite; c = mix(c, vec3(.02), s * step(.5, fract(p.z * 1.6 + p.y * 1.6))); }
	if (art > .5 && art < 1.5) c = mix(c, vec3(.85), linie(ax - .2, .1, e) * step(.4, n.y) * step(p.z, 2.1));
	// Scheiben
	float up = smoothstep(G + .035, G + .035 + e, p.y), oben = 1. - smoothstep(H - .13, H - .13 + e, p.y), vz = art > 1.5 && art < 2.5 ? 1.2 : .15, sg = up * oben * seite, saeul = art == 2. ? min(abs(p.z - .75), abs(p.z + .6)) : art == 1. ? 9. : abs(p.z + .42);
	float vord = art == 2. ? 1.72 - (p.y - G) * .62 : (art == 1. ? .78 : .84) - (p.y - G) * 1.32 + (art == 3. ? .06 : 0.), hin = art == 2. ? -1.95 : art == 1. ? -1.15 + (p.y - G) * .9 : -1.72 + (p.y - G) * .32;
	sg *= smoothstep(.035, .035 + e, saeul) * smoothstep(hin, hin + e, p.z) * (1. - smoothstep(vord, vord + e, p.z));
	float hb = mass.x * (.86 - .2 * (p.y - G) / (H - G)), front = up * (1. - smoothstep(H - .07, H - .07 + e, p.y)) * (1. - smoothstep(hb - .04, hb - .04 + e, ax)) * step(.22, n.z) * step(p.z, 2.05), heck = up * (1. - smoothstep(H - .1, H - .1 + e, p.y)) * (1. - smoothstep(hb - .1, hb - .1 + e, ax)) * step(.2, -n.z);
	gl = clamp(max(sg * (1. - step(.6, abs(n.z))), max(front, heck)), 0., 1.);
	float rahm = clamp(up * oben * seite * smoothstep(hin - .05, hin - .05 + e, p.z) * (1. - smoothstep(vord + .05, vord + .05 + e, p.z)), 0., 1.); c = mix(c, vec3(.012), rahm * (1. - gl) * .9);
	// Fugen, Griffe, Leisten
	float unterG = 1. - step(G + .01, p.y), t1 = art == 2. ? 1.35 : .8, t2 = art == 2. ? .35 : -.42, fu = max(linie(p.z - t1, .004, e), max(linie(p.z - t2, .004, e), linie(p.z + (art == 1. ? .43 : 1.32), .004, e) * step(art, 2.5))) * step(.36, p.y) * seite * unterG;
	fu = max(fu, linie(p.y - .36, .004, e) * seite * step(rad.y + rad.z, p.z) * step(p.z, rad.x - rad.z)); fu = max(fu, linie(ax - mass.x * .8, .004, e) * step(.5, n.y) * step(vord, p.z) * step(p.z, ende.y - .25) * step(p.y, G + .1)); c *= 1. - .8 * fu * nr;
	float gr = seite * nr * max(kasten(p.zy, vec2(t2 + .16, G - .12), vec2(.09, .014), .012, e), kasten(p.zy, vec2(t2 - .72, G - .12), vec2(.09, .014), .012, e) * step(art, .5)); c = mix(c, vec3(.5), gr);
	float dun = 1. - smoothstep(.31, .31 + e, p.y); dun = max(dun, (1. - smoothstep(rad.z + .1, rad.z + .1 + e, rr)) * step(.35, abs(n.x)) * step(mass.x - .3, ax)); c = mix(c, vec3(.018), dun); ro = mix(ro, .75, dun);
	// Front und Heck
	vec2 q = vec2(ax, p.y); float y0 = art == 2. ? .74 : art == 1. ? .5 : .66, L = kasten(q, vec2(mass.x * .7, y0), vec2(.19, art == 1. ? .032 : .085), .04, e), kuehl = kasten(q, vec2(0., y0 - (art == 1. ? .12 : .02)), vec2(mass.x * .43, art == 1. ? .07 : .075), .03, e), ein = kasten(q, vec2(0., .4), vec2(mass.x * .62, .055), .03, e), sch = kasten(q, vec2(0., art == 2. ? .52 : .47), vec2(.26, .055), .01, e);
	float vo = step(.35, n.z) * step(1.6, p.z) * step(p.y, G), hi = step(.35, -n.z) * step(p.z, -1.6);
	float gitter = .5 + .5 * smoothstep(.2, .3, abs(fract(p.y * 32.) - .5)); c = mix(c, vec3(.015) * gitter, max(kuehl, ein) * vo); ro = mix(ro, .5, max(kuehl, ein) * vo);
	c = mix(c, vec3(.75, .78, .8), L * vo); em += vec3(1., .93, .8) * L * vo * (.35 + 3.2 * min(night, 1.)) * (.4 + .6 * kasten(q, vec2(mass.x * .7, y0), vec2(.12, .05), .04, .04));
	float yr = art == 2. ? .86 : art == 1. ? .74 : .78, R = art == 1. ? kasten(q, vec2(0., yr), vec2(mass.x * .82, .028), .02, e) : kasten(q, vec2(mass.x * .75, yr), vec2(.13, art == 2. ? .16 : .1), .03, e); c = mix(c, vec3(.35, .01, .01), R * hi); em += vec3(.9, .02, .01) * R * hi * (.35 + 1.6 * min(night, 1.));
	float st = linie(p.y - .54, .004, e) * max(vo, hi) * nr; c *= 1. - .7 * st;
	float sw = sch * max(vo, hi); c = mix(c, vec3(.82), sw); c = mix(c, vec3(.03), sw * nr * step(.35, fract(ax * 17.)) * step(abs(p.y - (art == 2. ? .52 : .47)), .028) * step(ax, .2)); ro = mix(ro, .5, sw);
	// Glas: dunkler Innenraum, Himmel spiegelt sich
	c = mix(c, vec3(.012, .015, .018), gl); ro = mix(ro, .04, gl); me *= 1. - max(gl, max(dun, sw));
	vec3 vw = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.)).xyz), nw = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz), rf = reflect(vw, nw); float fr = pow(max(1. - clamp(dot(NORMAL, VIEW), 0., 1.), 0.), 4.), hz = smoothstep(-.04, .1, rf.y + .05 * n3(vec3(rf.xz * 5., 1.)));
	vec3 sp = mix(vec3(.05, .048, .045), mix(vec3(.72, .78, .84), vec3(.2, .36, .62), smoothstep(.05, .7, rf.y)), hz) * max(.03, 1. - night); em += sp * mix(.03 + .45 * fr, .14 + .7 * fr, gl) * (1. - dun) * (1. - sw);
	ALBEDO = c; ROUGHNESS = ro; METALLIC = me; SPECULAR = .5; CLEARCOAT = (1. - gl) * (1. - dun) * (1. - sw); CLEARCOAT_ROUGHNESS = .04; EMISSION = em + c * laterne((INV_VIEW_MATRIX * vec4(VERTEX, 1.)).xyz, nw) * .7;
}
