shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
uniform vec3 c : source_color = vec3(1., .72, .04); instance uniform float k = 1.;
varying float h;
void vertex() { h = VERTEX.y / 90. + .5; }
void fragment() { ALBEDO = c * 1.8 * pow(max(1. - h, 0.), 2.) * .55 * k; }
