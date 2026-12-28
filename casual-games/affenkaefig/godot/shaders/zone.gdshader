shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Warnkreis am Boden: fuellt sich, bis der Schlag kommt
#include "common.gdshaderinc"
instance uniform float fuell = 0.; instance uniform vec3 ton = vec3(1., .12, .05);
varying vec2 q;
void vertex() { q = VERTEX.xz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; w.y = hgt(w.xz) + .09; w = mix(w, CAMERA_POSITION_WORLD, .01); VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.)).xyz; }
void fragment() { float r = length(q); if (r > 1.) discard; float a = .16 + .34 * step(r, fuell) + .8 * smoothstep(.94, .97, r) + .5 * smoothstep(.03, 0., abs(r - fuell)); ALBEDO = ton * (1.2 + .8 * step(r, fuell)); ALPHA = clamp(a, 0., .9); }
