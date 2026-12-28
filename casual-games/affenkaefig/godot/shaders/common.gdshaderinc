global uniform float beat;
global uniform float night;
global uniform vec4 rimc : source_color;
global uniform vec4 g_pl;
global uniform vec4 g_pt;
global uniform sampler2D hmap : filter_nearest, repeat_disable;
const vec4 BX = vec4(-5376., -6912., 7424., 8192.);
float h31(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float h21(vec2 p) { return h31(vec3(p, 7.)); }
float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1., 0., 0.)), f.x), mix(h31(i + vec3(0., 1., 0.)), h31(i + vec3(1., 1., 0.)), f.x), f.y), mix(mix(h31(i + vec3(0., 0., 1.)), h31(i + vec3(1., 0., 1.)), f.x), mix(h31(i + vec3(0., 1., 1.)), h31(i + 1.), f.x), f.y), f.z); }
float fbm(vec3 p) { return n3(p) * .55 + n3(p * 2.3 + 5.) * .3 + n3(p * 5.1 + 9.) * .15; }
float beatk(float b) { return pow(max(1. - fract(b), 0.), 2.2); }
vec3 lin(vec3 c) { return pow(max(c, 0.), vec3(2.2)); }
// Hoehe wie in geo.gd, gleiche Dreiecke
float hq(ivec2 i) { vec2 b = texelFetch(hmap, i, 0).ra * 255.; float v = floor(b.x + .5) * 256. + floor(b.y + .5); return (v > 32767. ? v - 65536. : v) * .1; }
float hgt(vec2 p) { vec2 f = clamp((p - BX.xy) / 4., vec2(0.), vec2(1855., 2047.)); ivec2 i = ivec2(floor(f)); f -= floor(f);
	float a = hq(i), b = hq(i + ivec2(1, 0)), c = hq(i + ivec2(0, 1)), d = hq(i + ivec2(1, 1));
	return f.x + f.y < 1. ? a + (b - a) * f.x + (c - a) * f.y : d + (c - d) * (1. - f.x) + (b - d) * (1. - f.y); }
vec3 hnor(vec2 p, float e) { return normalize(vec3(hgt(p - vec2(e, 0.)) - hgt(p + vec2(e, 0.)), 2. * e, hgt(p - vec2(0., e)) - hgt(p + vec2(0., e)))); }
// Luftbild: Blaustich raus, Gruen satter, Helligkeit wie echtes Material
vec3 photo(vec3 c) { c *= vec3(1.1, 1., .78); float l = dot(c, vec3(.3, .59, .11)); c = max(mix(vec3(l), c, 1.3), 0.); float v = smoothstep(.02, .3, (c.g - c.b) / (l + .03)) * smoothstep(-.12, .06, (c.g - c.r) / (l + .03)); c *= mix(vec3(1.), vec3(.98, 1.12, .6), v); return pow(max(c, 0.), vec3(1.22)) * .74; }
// Wiese im Juni: trockene und saftige Flecken, weniger Neongruen
vec3 wiese(vec3 c, vec2 p) { float l = dot(c, vec3(.3, .59, .11)), v = smoothstep(.08, .45, (c.g - max(c.r, c.b)) / (l + .02)); if (v < .01) return c; float a = n3(vec3(p * .021, 1.)), b = n3(vec3(p * .11, 2.)); return c * mix(vec3(1.), mix(vec3(1.42, 1.08, .95), vec3(1.1, .92, 1.15), smoothstep(.25, .75, a * .65 + b * .35)), v); }
vec3 bump(vec3 n, vec3 v, float b, float k) { vec3 dp = dFdx(v), dq = dFdy(v), r1 = cross(dq, n), r2 = cross(n, dp); float dt = dot(dp, r1); return normalize(abs(dt) * n - sign(dt) * (dFdx(b) * r1 + dFdy(b) * r2) * k); }
