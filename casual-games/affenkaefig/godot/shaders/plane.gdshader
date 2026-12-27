shader_type spatial;
render_mode cull_disabled;
#include "ding.gdshaderinc"
void fragment() { float d = length(VERTEX), s = smoothstep(-.03 - d * .0006, .03 + d * .0006, sin(UV.x * 3.14159)); vec3 c = mix(vec3(.42, .012, .02), vec3(.62, .56, .46), s) * (.82 + .3 * n3(vec3(UV * vec2(9., 30.), 1.))), em = vec3(0.); ALBEDO = c; ROUGHNESS = .7; BACKLIGHT = c * .55; SPECULAR = .3; EMISSION = c * min(night, 1.) * (.18 + .5 * beatk(beat) * (FRONT_FACING ? .25 : 1.)) * mix(vec3(1., .5, .3), vec3(1., .3, .8), .5 + .5 * sin(beat * .39)); if (!FRONT_FACING) NORMAL = -NORMAL; }
