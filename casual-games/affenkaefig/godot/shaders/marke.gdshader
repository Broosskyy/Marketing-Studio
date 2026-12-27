shader_type spatial;
#include "common.gdshaderinc"
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying float h;
void vertex() { h = COLOR.r; }
void fragment() { vec3 c = texture(bild, UV).rgb; ALBEDO = c * .92; ROUGHNESS = .55; SPECULAR = .3; EMISSION = c * h * (.25 + 1.3 * min(night, 1.)); }
