shader_type spatial;
#include "common.gdshaderinc"
#include "laterne.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.)).xyz); }
void fragment() { float n = n3(wp * vec3(3., .7, 3.)); vec3 c = mix(vec3(.23, .25, .26), vec3(.36, .37, .37), n); ALBEDO = c; METALLIC = .35; ROUGHNESS = .5 + .2 * n; EMISSION = c * laterne(wp, wn); }
