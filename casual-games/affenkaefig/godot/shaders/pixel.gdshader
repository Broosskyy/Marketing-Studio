shader_type spatial;
render_mode cull_back;
#include "ding.gdshaderinc"
void vertex() { sf = CUSTOM0; lp = VERTEX; }
void fragment() { vec3 c = lin(COLOR.rgb), em = vec3(0.); float gr = .5; c *= .58 + .84 * gr; c *= .72 + .5 * h31(floor(lp * 8. + .01));
	ALBEDO = c; ROUGHNESS = clamp(sf.x + (gr - .5) * .45, .06, 1.); METALLIC = sf.y; em += c * (sf.z < 0. ? -sf.z * (.2 + beatk(beat)) : sf.z); rand(NORMAL, VIEW, .1, em); EMISSION = em; }
