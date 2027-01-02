shader_type spatial;
render_mode cull_back, depth_draw_never;
// Autoscheiben (UV.x 4) und klare Lampenglaeser (14)
#include "common.gdshaderinc"
varying flat float klar;
void vertex() { klar = UV.x > 9. ? 1. : 0.; }
void fragment() {
	vec3 vw = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.)).xyz), nw = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz), rf = reflect(vw, nw); float fr = .05 + .95 * pow(1. - clamp(dot(NORMAL, VIEW), 0., 1.), 4.5), hz = smoothstep(-.05, .1, rf.y + .08 * (n3(vec3(rf.xz * 5., 1.)) - .5));
	vec3 sp = mix(vec3(.05, .048, .045), mix(vec3(.72, .78, .84), vec3(.18, .34, .62), smoothstep(.03, .7, rf.y)), hz) * max(.03, 1. - night);
	ALBEDO = vec3(.006, .009, .01); ROUGHNESS = .03; SPECULAR = .6; EMISSION = sp * fr * .8; ALPHA = clamp(mix(.62, .06, klar) + fr * .8, 0., 1.);
}
