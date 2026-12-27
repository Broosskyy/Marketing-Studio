shader_type spatial;
render_mode cull_disabled;
#include "ding.gdshaderinc"
void vertex() { sf = CUSTOM0; lp = VERTEX; }
void fragment() { vec3 c = lin(COLOR.rgb), em = vec3(0.); float gr = fbm(lp * 1.9); c *= .58 + .84 * gr; 
	ALBEDO = c; ROUGHNESS = clamp(sf.x + (gr - .5) * .45, .06, 1.); METALLIC = sf.y; em += c * (sf.z < 0. ? -sf.z * (.2 + beatk(beat)) : sf.z); rand(NORMAL, VIEW, .35, em); EMISSION = em; }
