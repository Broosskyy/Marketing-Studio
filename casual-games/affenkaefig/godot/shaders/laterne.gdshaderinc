// Echte Lichtkegel der naechsten Strassenlaternen. stadt.gd schreibt sie: xyz Lichtpunkt, w Staerke (0: Ende der Liste)
global uniform sampler2D laternen : filter_nearest, repeat_disable;
vec3 laterne(vec3 p, vec3 n) {
	if (night < .05) return vec3(0.);
	float s = 0.; for (int i = 0; i < 16; i++) { vec4 l = texelFetch(laternen, ivec2(i, 0), 0); if (l.w <= 0.) break; vec3 d = l.xyz - p; float q = dot(d, d); if (q > 800.) continue; float r = sqrt(q); s += l.w * max(0., .25 + .75 * dot(n, d / r)) * (1. - q / 800.) / (1. + q * .035) * smoothstep(-.9, .5, d.y / r); }
	return vec3(1.5, .92, .42) * s * 5.2 * min(night, 1.); }
