#include "ding.gdshaderinc"
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D relief : filter_linear_mipmap_anisotropic; // relief: Normale xy, Verschattung, Rauheit
// Tangentenraum aus Ableitungen, passend zu tools/form/sdf.py
vec3 kante(vec3 v, vec3 n, vec2 u, vec2 m, float k) { vec3 px = dFdx(v), py = dFdy(v); vec2 a = dFdx(u), b = dFdy(u); float d = a.x * b.y - b.x * a.y; if (abs(d) < 1e-12) return n; vec3 t = (px * b.y - py * a.y) / d, w = (py * a.x - px * b.x) / d; t = normalize(t - n * dot(t, n)); vec3 c = cross(n, t); c *= sign(dot(c, w)); m *= k; return normalize(t * m.x + c * m.y + n * sqrt(max(.05, 1. - dot(m, m)))); }
vec3 spiegel(vec3 r) { float d = 1. - min(night, 1.); return mix(vec3(.09, .08, .07) * (.15 + .85 * d), mix(vec3(.55, .62, .7), vec3(.16, .3, .56), smoothstep(.05, .7, r.y)) * d + rimc.rgb * .25 * (1. - d), smoothstep(-.06, .12, r.y)); }
