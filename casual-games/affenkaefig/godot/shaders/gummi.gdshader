shader_type spatial;
render_mode blend_mix, depth_draw_never, shadows_disabled;
varying flat float k;
void vertex() { k = INSTANCE_CUSTOM.x; }
void fragment() { ALBEDO = vec3(.008); ROUGHNESS = .55; ALPHA = min(1., k + .3) * .62 * smoothstep(.5, .3, abs(UV.x - .5)); }
