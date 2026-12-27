#include "common.gdshaderinc"
varying vec4 sf; varying vec3 lp;
void rand(vec3 n, vec3 v, float k, inout vec3 em) { em += rimc.rgb * pow(1. - clamp(dot(n, v), 0., 1.), 3.) * k; }
