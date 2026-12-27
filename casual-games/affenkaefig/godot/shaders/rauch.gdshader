shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, skip_vertex_transform, shadows_disabled, unshaded;
#include "common.gdshaderinc"
varying vec2 q; varying flat vec4 c;
void vertex() { c = INSTANCE_CUSTOM; q = VERTEX.xy * 2.; vec4 m = MODELVIEW_MATRIX * vec4(0., 0., 0., 1.); VERTEX = m.xyz + vec3(VERTEX.xy * c.x, 0.); }
void fragment() { float d = length(q), n = fbm(vec3(q * 1.7 + c.y * 3., c.y + c.x * .5)); ALBEDO = mix(vec3(.62, .64, .68), vec3(.16, .15, .22), min(night, 1.)) * (.75 + .5 * n); ALPHA = c.a * smoothstep(1., .25, d + (n - .5) * .8); }
