// Licht der naechsten Strassenlaternen, Schaufenster und Neonschilder. stadt.gd schreibt sie: Zeile 0 Ort und Staerke (0: Ende der Liste), Zeile 1 Farbe
global uniform sampler2D laternen : filter_nearest, repeat_disable;
global uniform vec4 wetter; // Naesse, Regen, Blitz
vec3 laterne(vec3 p, vec3 n) {
	vec3 s = vec3(wetter.z * .25 * max(0., n.y));
	if (night < .05) return s;
	for (int i = 0; i < 16; i++) { vec4 l = texelFetch(laternen, ivec2(i, 0), 0); if (l.w <= 0.) break; vec3 d = l.xyz - p; float q = dot(d, d); if (q > 800.) continue; float r = sqrt(q); s += texelFetch(laternen, ivec2(i, 1), 0).rgb * l.w * max(0., .25 + .75 * dot(n, d / r)) * (1. - q / 800.) / (1. + q * .035) * smoothstep(-.9, .5, d.y / r) * 5.2 * min(night, 1.); }
	return s; }
// Scanner: Welle und Raster in der Welt
global uniform vec4 scan;
vec3 scannen(vec3 p, vec3 n) { if (scan.w < .01) return vec3(0.); float d = distance(p.xz, scan.xy), w = fwidth(p.x) + fwidth(p.z) + fwidth(p.y); vec3 g = abs(fract(p / vec3(3., 1.5, 3.)) - .5); float l = abs(n.y) > .5 ? max(g.x, g.z) : g.y; l = smoothstep(.485 - w * .3, .5, l) * (1. - smoothstep(25., 90., d)); return (vec3(.1, .9, 1.) * smoothstep(5., 0., scan.z - d) * step(d, scan.z) * 1.6 + mix(vec3(.05, .7, .9), vec3(.9, .1, .7), smoothstep(10., 70., d)) * l * .5 * step(d, scan.z)) * scan.w; }
// Nasser Boden: x Naesse, y Pfuetze
vec2 nass(vec2 p) { if (wetter.x < .01) return vec2(0.); float a = n3(vec3(p * .23, 21.)) * .7 + n3(vec3(p * .9, 5.)) * .3; return vec2(wetter.x, smoothstep(.62 - .14 * wetter.x, .68 - .12 * wetter.x, a) * smoothstep(.25, .8, wetter.x)); }
// Lichter spiegeln sich als lange Streifen; v: Kamera zum Punkt
vec3 spiegelung(vec3 p, vec3 v, vec2 na) {
	if (na.x < .02 || night < .05) return vec3(0.);
	float w = (n3(vec3(p.xz * 3.1, TIME * 2.)) - .5) * (.03 + .05 * wetter.y); vec3 r = normalize(reflect(v, normalize(vec3(w, 1., -w)))), si = normalize(vec3(v.z, 0., -v.x) + 1e-4), s = vec3(0.); float sc = mix(2.2, 5., na.y);
	for (int i = 0; i < 16; i++) { vec4 l = texelFetch(laternen, ivec2(i, 0), 0); if (l.w <= 0.) break; vec3 d = l.xyz - p; float t = dot(d, r); if (t < 0.) continue; vec3 c = d - r * t; float a = dot(c, si), b = length(c - si * a); s += texelFetch(laternen, ivec2(i, 1), 0).rgb * l.w * exp(-a * a * sc - b * b * mix(.16, .5, na.y)); }
	return s * na.x * mix(1.5, 3.4, na.y) * (.25 + .75 * pow(max(1. - abs(v.y), 0.), 2.)) * min(night, 1.); }
// Regenringe in den Pfuetzen
vec3 ringe(vec2 p, float k) { vec2 n = vec2(0.); for (int j = 0; j < 2; j++) { vec2 u = p * (2.2 + float(j) * 1.3) + float(j) * 7.3, z = floor(u); float h = h21(z), t = fract(TIME * (1.1 + h) + h * 9.); vec2 q = u - z - .3 - .4 * vec2(h21(z + 3.), h21(z + 8.)); float l = length(q); n += q / max(l, .01) * sin((l - t * .5) * 50.) * smoothstep(.08, 0., abs(l - t * .5)) * (1. - t); } return vec3(n.x, 0., n.y) * k * wetter.y; }
