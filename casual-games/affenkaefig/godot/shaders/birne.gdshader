shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, skip_vertex_transform, shadows_disabled;
#include "common.gdshaderinc"
uniform float gr = .5;
varying vec3 c; varying vec2 q;
void vertex() { float k = pow(max(1. - fract(beat * .5 - INSTANCE_CUSTOM.a), 0.), 2.); c = INSTANCE_CUSTOM.rgb * (.55 + 1.5 * k); q = VERTEX.xy * 2.; vec4 m = MODELVIEW_MATRIX * vec4(0., 0., 0., 1.); float s = max(gr, -m.z * .0022); c *= gr / s; VERTEX = m.xyz + vec3(VERTEX.xy * s, 0.); }
void fragment() { float d = length(q); ALBEDO = c * (smoothstep(.42, .2, d) + pow(max(0., 1. - d), 3.) * .3); }
