#include "common.gdshaderinc"
uniform sampler2D dat : filter_nearest, repeat_disable;
uniform sampler2D dat2 : filter_nearest, repeat_disable;
uniform sampler2D bild : source_color, filter_linear_mipmap, repeat_disable;
instance uniform int start = 0;
varying vec3 tint; varying float ao; varying float tk;
vec3 hsl(float h, float s, float l) { vec3 r = clamp(abs(mod(h * 6. + vec3(0., 4., 2.), 6.) - 3.) - 1., 0., 1.); return l + s * (r - .5) * (1. - abs(2. * l - 1.)); }
void baum(int id, out vec4 p, out float art, out vec3 ton) { ivec2 q = ivec2(id % 512, id / 512); vec4 a = floor(texelFetch(dat, q, 0) * 255. + .5), b = floor(texelFetch(dat2, q, 0) * 255. + .5);
	vec2 w = BX.xy + b.xy * 256. + a.xy + .5; art = b.z; p = vec4(w.x, hgt(w) - .15, w.y, a.z / 5. * 1.04 + .2); float sh = mod(a.w, 16.), hu = floor(a.w / 16.) - 8., con = step(.5, art) * step(art, 1.5);
	ton = (hsl((con > .5 ? .30 : .232) - hu * .008 + mod(a.x * 7., 5.) * .006, con > .5 ? .22 : .24, .066 + sh * .0072 + mod(a.y * 13., 7.) * .003)); }
mat2 dreh(float a) { return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))); }
