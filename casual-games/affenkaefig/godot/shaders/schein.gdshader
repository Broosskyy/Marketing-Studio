shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
varying vec2 q;
void vertex() { q = VERTEX.xz / 7.5; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; w.y = hgt(w.xz) + .06; w = mix(w, CAMERA_POSITION_WORLD, .008); VERTEX = w - MODEL_MATRIX[3].xyz; }
void fragment() { float d = max(0., 1. - length(q)); ALBEDO = smoothstep(45., 75., length(VERTEX)) * vec3(.3, .18, .07) * d * d * (.6 + d) * clamp(night * 1.4 - .2, 0., 1.); }
