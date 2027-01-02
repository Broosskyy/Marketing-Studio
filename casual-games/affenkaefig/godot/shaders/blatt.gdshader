shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;
#include "common.gdshaderinc"
#include "laterne.gdshaderinc"
#include "laub.gdshaderinc"
varying flat vec4 cu; varying vec3 wp;
void vertex() { cu = INSTANCE_CUSTOM; wp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; VERTEX.xz += sin(TIME * 2.6 + wp.x * 5. + wp.z * 7.) * .018 * VERTEX.y; }
void fragment() { vec4 t = zweig(UV, floor(cu.x + .5)); 
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	if (t.a < .5) discard;
#else
	ALPHA = clamp(t.a, 0., 1.); ALPHA_SCISSOR_THRESHOLD = .4; ALPHA_ANTIALIASING_EDGE = .25; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(karten, 0).xy);
#endif
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL; t.rgb = mix(vec3(dot(t.rgb, vec3(.3, .59, .11))), t.rgb, .68) * vec3(1.06, .95, .95); vec3 c = t.rgb * mix(vec3(.8, .95, .7), vec3(1.25, 1.15, .8), cu.y) * cu.z * (HOCH > 1. ? 1.5 : 1.), wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.)).xyz); ALBEDO = c; ROUGHNESS = .6; SPECULAR = .25; BACKLIGHT = c * vec3(.7, .9, .3); EMISSION = c * laterne(wp, wn); }
