shader_type spatial;
render_mode cull_disabled;
#include "common.gdshaderinc"
uniform vec3 c = vec3(1.); instance uniform float o = 0.;
void vertex() { float k = VERTEX.x; VERTEX.z += sin(k * 4. - TIME * 5. + o + VERTEX.y) * .16 * k; VERTEX.y -= k * k * .05; NORMAL = normalize(vec3(-cos(k * 4. - TIME * 5. + o + VERTEX.y) * .5 * k, 0., 1.)); }
void fragment() { vec2 q = vec2(UV.x - .5, (UV.y - .5) * 2.7); float r = length(q), a = atan(q.x, -q.y); float ban = (1. - smoothstep(.055, .075, abs(r - .28))) * step(abs(a), 1.15); vec3 k = mix(c, dot(c, vec3(.33)) > .4 ? vec3(.03) : vec3(1., .62, .05), ban); if (!FRONT_FACING) NORMAL = -NORMAL; ALBEDO = k; ROUGHNESS = .8; BACKLIGHT = k * .6; EMISSION = k * min(night, 1.) * .25; }
