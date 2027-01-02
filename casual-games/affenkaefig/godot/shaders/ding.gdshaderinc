#include "common.gdshaderinc"
#include "platz.gdshaderinc"
#include "laterne.gdshaderinc"
varying vec4 sf; varying vec3 lp;
void rand(vec3 n, vec3 v, float k, inout vec3 em) { em += rimc.rgb * pow(max(1. - clamp(dot(n, v), 0., 1.), 0.), 3.) * k; }

// Nachts: Buehnenlicht von vorn und weiches Fuelllicht, damit Figuren nicht im Schwarz versinken
vec3 abend(vec3 n, vec3 v, mat4 inv) { vec3 w = (inv * vec4(v, 1.)).xyz, wn = (inv * vec4(n, 0.)).xyz, d = vec3(0., 7., -30.) - w; float l = length(d), k = min(night, 1.);
	vec3 a = buehnenlicht(w.xz) * (.3 + .2 * abs(wn.x + wn.z)) + laterne(w, wn) * .5 + k * (vec3(.10, .115, .19) * (.55 + .45 * wn.y) + mix(vec3(1.5, .5, .14), vec3(1.4, .16, .2), .5 + .5 * sin(beat * .785)) * max(0., dot(wn, d / l) * .65 + .35) * (.5 + .7 * beatk(beat)) / (1. + l * l / 500.));
	return a / (1. + .9 * max(a.r, max(a.g, a.b))); } // weich gedeckelt: im Buehnenlicht bleibt Haut Haut
