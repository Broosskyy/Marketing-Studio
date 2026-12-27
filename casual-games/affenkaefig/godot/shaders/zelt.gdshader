shader_type spatial;
render_mode cull_disabled;
#include "common.gdshaderinc"
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() { vec3 c = lin(COLOR.rgb); float nah = 1. - smoothstep(20., 60., length(VERTEX)), naht = smoothstep(.0, .015, abs(fract(UV.x * 4.) - .5) - .0); c *= mix(1., .7 + .3 * naht, nah) * (.9 + .2 * n3(lp * 5.)); c = mix(c, c * .45, step(UV.y, .1));
	float tuer = step(abs(lp.x), .5 * (1. - lp.y / 1.5)) * step(1., lp.z); c = mix(c, c * .25, tuer); ALBEDO = c; ROUGHNESS = .8; SPECULAR = .25; BACKLIGHT = c * .5; EMISSION = c * min(night, 1.) * (.12 + .5 * exp(-lp.y * 1.2)) * step(.45, h31(floor(NODE_POSITION_WORLD) + COLOR.rgb * 9.)); }
