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
	c = mix(c, c * .55, l * (1. - nv) * .6); c = mix(c, vec3(.16, .14, .115), staub * .28); ro += staub * .25; // Farbe kippt am Rand, Strassenstaub unten
	float hell = l > .5 ? .05 + .95 * pow(1. - nv, 5.) : me > .5 ? .75 : ro < .3 ? .04 + .7 * pow(1. - nv, 5.) : 0.;
	vec3 rf = reflect(vw, nw); float hz = smoothstep(-.05, .08, rf.y + .06 * (n3(vec3(rf.xz * 6., 1.)) - .5));
	vec3 sp = mix(vec3(.07, .066, .06), mix(vec3(.74, .79, .84), vec3(.17, .32, .6), smoothstep(.03, .65, rf.y)), hz) * max(.025, 1. - night);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	float an = 1.;
#else
	float an = .45; // hier spiegelt zusaetzlich der echte Himmel
#endif
	vec3 em = sp * hell * an * (me > .5 ? c : vec3(1.)) * mix(.35, 1., tief);
	float n1 = min(night, 1.); em += wert.w == 1. ? vec3(1., .94, .82) * (.25 + 5. * n1) : wert.w == 2. ? vec3(1., .03, .015) * (.45 + 2.6 * n1) : wert.w == 3. ? vec3(.5, .004, .004) * (.1 + .5 * n1) : vec3(0.);
	ALBEDO = c; ROUGHNESS = ro; METALLIC = me; SPECULAR = .5; CLEARCOAT = l * (1. - staub * .7); CLEARCOAT_ROUGHNESS = .03; AO = mix(.35, 1., tief); EMISSION = em + c * laterne(wp, nw) * .7;
}
