shader_type spatial;
render_mode cull_back;
// Autolack und alle festen Teile; UV.x nennt den Stoff (Liste in tools/modell/auto.py)
#include "common.gdshaderinc"
#include "laterne.gdshaderinc"
uniform vec4 lack : source_color = vec4(.5, .1, .1, 1.);
uniform vec4 lack2 : source_color = vec4(.5, .1, .1, 1.);
varying flat vec3 farbe; varying flat vec4 wert; // rau, metall, klarlack, leuchten
varying vec3 lp;
const vec3 F[18] = vec3[](vec3(0.), vec3(.018), vec3(.012), vec3(.62, .63, .65), vec3(.008, .01, .012), vec3(.30, .31, .33), vec3(.34, .004, .006), vec3(.8, .25, .01), vec3(.72), vec3(.028, .027, .027), vec3(.004), vec3(0.), vec3(.42, .42, .41), vec3(.75, .02, .015), vec3(.5), vec3(.009), vec3(.36, .37, .39), vec3(.01, .05, .3));
const vec2 RM[18] = vec2[](vec2(.35, 0.), vec2(.62, 0.), vec2(.85, 0.), vec2(.16, 1.), vec2(.05, 0.), vec2(.28, .8), vec2(.1, 0.), vec2(.2, 0.), vec2(.45, 0.), vec2(.9, 0.), vec2(.95, 0.), vec2(.35, 0.), vec2(.1, 0.), vec2(.12, 0.), vec2(.05, 0.), vec2(.12, 0.), vec2(.3, .75), vec2(.1, 0.));
void vertex() {
	int m = int(UV.x + .5); farbe = m == 0 ? lack.rgb : m == 11 ? lack2.rgb : F[m]; float l = m == 0 || m == 11 ? 1. : 0.;
	wert = vec4(RM[m], l, m == 12 ? 1. : m == 13 ? 2. : m == 6 ? 3. : 0.); lp = VERTEX;
}
void fragment() {
	vec3 c = farbe; float ro = wert.x, me = wert.y, l = wert.z; vec3 wp = (INV_VIEW_MATRIX * vec4(VERTEX, 1.)).xyz, vw = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.)).xyz), nw = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz);
	float nv = clamp(dot(NORMAL, VIEW), 0., 1.), tief = smoothstep(.05, .75, lp.y), staub = (1. - smoothstep(.25, .75, lp.y + .12 * n3(lp * 5.))) * l; 
	c = mix(c, c * .5, l * (1. - nv) * .7); float flitter = l * (1. - smoothstep(3., 9., length(VERTEX))) * (h21(floor(lp.xy * 900.) + floor(lp.z * 900.)) - .5); c *= 1. + .35 * flitter; c = mix(c, vec3(.16, .14, .115), staub * .28); ro += staub * .25; // Farbe kippt am Rand, Strassenstaub unten
	float hell = l > .5 ? .085 + .915 * pow(1. - nv, 4.) : me > .5 ? .75 : ro < .3 ? .04 + .7 * pow(1. - nv, 5.) : 0.;
	vec3 rf = reflect(vw, nw); float hz = smoothstep(-.05, .08, rf.y + .06 * (n3(vec3(rf.xz * 6., 1.)) - .5));
	// Umgebung im Lack: Strasse, Haeuserzeile, Himmel mit Wolken
	float az = atan(rf.z, rf.x) * 4., first = .05 + .22 * h21(vec2(floor(az), 7.)), wolke = smoothstep(.45, .75, n3(vec3(rf.xz * 2.6 / max(rf.y + .3, .2), 3.)) * .7 + n3(vec3(rf.xz * 7. / max(rf.y + .3, .2), 8.)) * .3);
	vec3 oben_ = mix(mix(vec3(.80, .86, .92), vec3(.20, .36, .66), smoothstep(.05, .7, rf.y)), vec3(1.05), wolke * .85), zeile = mix(vec3(.10, .09, .08), vec3(.36, .32, .26), h21(vec2(floor(az), 2.)));
	vec3 sp = mix(vec3(.07, .066, .06), mix(zeile, oben_, smoothstep(first - .03, first + .03, rf.y)), hz) * max(.025, 1. - night) * 1.25;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	float an = 1.; if (l > .5) ro = mix(.16, ro, staub * .6);
#else
	float an = .45; // hier spiegelt zusaetzlich der echte Himmel
#endif
	vec3 em = sp * hell * an * (me > .5 ? c : vec3(1.)) * mix(.35, 1., tief);
	float n1 = min(night, 1.); em += wert.w == 1. ? vec3(1., .94, .82) * (.25 + 5. * n1) : wert.w == 2. ? vec3(1., .03, .015) * (.45 + 2.6 * n1) : wert.w == 3. ? vec3(.5, .004, .004) * (.1 + .5 * n1) : vec3(0.);
	ALBEDO = c; ROUGHNESS = ro; METALLIC = me; SPECULAR = .5; CLEARCOAT = l * (1. - staub * .7); CLEARCOAT_ROUGHNESS = .03; AO = mix(.35, 1., tief); EMISSION = em + c * laterne(wp, nw) * .7;
}
