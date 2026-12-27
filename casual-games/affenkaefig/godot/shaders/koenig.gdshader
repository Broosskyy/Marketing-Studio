shader_type spatial;
render_mode cull_back;
#include "ding.gdshaderinc"
void vertex() { sf = CUSTOM0; lp = VERTEX; }
void fragment() { vec3 c = lin(COLOR.rgb), em = vec3(0.); float gr = fbm(lp * 1.9); c *= .58 + .84 * gr; if (sf.y > .3) { float bt = beat, md = mod(floor(bt / 8.), 4.), f = 0., yy = lp.y, xx = abs(lp.x);
		if (md < 1.) f = smoothstep(.86, 1., fract(yy * .22 - bt * .5)); else if (md < 2.) f = smoothstep(.93, 1., max(fract(xx * .8), fract(yy * .8))) * beatk(bt); else if (md < 3.) f = smoothstep(.8, 1., fract((yy - xx * 1.3) * .2 - bt * .5)); else f = step(.62, n3(floor(lp * 1.6) + floor(bt * 2.))) * .55 * beatk(bt);
		em += mix(vec3(1.5, .05, .04), vec3(1.6, .85, .06), step(.5, fract(floor(bt / 4.) * .5))) * f * .9 * smoothstep(-3.5, 1., lp.z); }
	ALBEDO = c; ROUGHNESS = clamp(sf.x + (gr - .5) * .45, .06, 1.); METALLIC = sf.y; em += c * (sf.z < 0. ? -sf.z * (.2 + beatk(beat)) : sf.z); rand(NORMAL, VIEW, .9, em); EMISSION = em; }
