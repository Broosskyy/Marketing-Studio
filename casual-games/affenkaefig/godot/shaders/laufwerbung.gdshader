shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() { float t = beat / 16., n = mod(floor(t), 8.), u = smoothstep(.0, .06, fract(t)), a = mod(n + 7., 8.); vec2 v = UV; float m = step(v.x, u) > .5 ? n : a; vec2 o = vec2(mod(m, 2.) * .5, floor(m / 2.) * .1);
	vec3 c = texture(bild, o + clamp(v, .004, .996) * vec2(.5, .1)).rgb; vec2 q = fract(v * vec2(152., 38.)) - .5; ALBEDO = c * mix(.85, 1.6, min(night, 1.)) * (.72 + .28 * smoothstep(.5, .3, max(abs(q.x), abs(q.y)))) + smoothstep(.02, .0, abs(v.x - u)) * step(.001, u) * step(u, .999) * .8; }
