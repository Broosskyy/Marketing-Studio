shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
instance uniform float p = 0.; instance uniform float o = 0.;
void fragment() { vec2 v = vec2(UV.x, 1. - UV.y); float y = v.y / max(p, .01), n = fbm(vec3(v.x * 4., v.y * 5. - TIME * 7., o + TIME)), w = (.5 - abs(v.x - .5)) * 2., f = smoothstep(.0, .6, w * (1.35 - y) * (.45 + n) - y * .32) * smoothstep(0., .04, v.y); ALBEDO = mix(vec3(2.4, .28, .03), vec3(5., 2.9, .7), f * f) * f * step(.02, p); }
