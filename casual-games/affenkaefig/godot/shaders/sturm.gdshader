shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add, fog_disabled;
#include "common.gdshaderinc"
void fragment() { float b = beatk(beat), w = n3(vec3(UV.x * 160., UV.y * 14. - TIME * .7, TIME * .3)), l = pow(abs(sin(UV.x * 402.)), 24.); ALBEDO = mix(vec3(.55, .05, .12), vec3(.9, .35, .05), w) * (.35 + .5 * w + .5 * b * l); ALPHA = (.32 + .35 * w) * smoothstep(1., .25, 1. - UV.y) * smoothstep(.0, .3, UV.y); }
