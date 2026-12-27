shader_type spatial;
#include "ding.gdshaderinc"
varying vec3 kc;
void vertex() { sf = CUSTOM0; lp = VERTEX; vec2 o = MODEL_MATRIX[3].xz; float ph = fract(sin(dot(o, vec2(12.9, 78.2))) * 43758.5), k = abs(sin(3.14159 * (beat + ph * .16)));
	vec3 hemd = INSTANCE_CUSTOM.rgb; float st = step(1.5, sf.w), sh = step(.5, mod(sf.w, 2.)); kc = lin(COLOR.rgb) * mix(vec3(2.4), hemd, sh);
	if (st > .5) { if (ph < .62) VERTEX = vec3(.7, 2.2, .1); kc = ph > .88 ? vec3(1., .95, .85) : ph > .75 ? vec3(1., .55, .05) : vec3(1., .05, .06); }
	float up = smoothstep(1.7, 2.3, lp.y); VERTEX.x += up * sin(3.14159 * beat * .5 + ph * 2.) * .28 * step(.45, abs(lp.x)); VERTEX.y += k * (.12 + ph * .42); VERTEX.xz *= 1. + .05 * (1. - k); VERTEX *= smoothstep(3.2, 4.2, distance(MODEL_MATRIX[3].xyz + vec3(0., 1.4, 0.), CAMERA_POSITION_WORLD)); }
void fragment() { vec3 em = kc * sf.z; ALBEDO = kc; ROUGHNESS = .75; rand(NORMAL, VIEW, 1.3, em); EMISSION = em + ALBEDO * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 1.6; }
