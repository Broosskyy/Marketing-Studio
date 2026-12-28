shader_type sky;
render_mode use_half_res_pass;
uniform vec4 top : source_color; uniform vec4 hor : source_color; uniform vec4 sc; uniform vec3 sd = vec3(0., 1., 0.);
void sky() { float y = max(EYEDIR.y, 0.); vec3 c = mix(hor.rgb, top.rgb, 1. - exp(-y * 3.4)); float a = max(dot(EYEDIR, normalize(sd)), 0.); c += sc.rgb * (pow(max(a, 0.), 40.) * .3 + pow(max(a, 0.), 6.) * .1); COLOR = EYEDIR.y < 0. ? hor.rgb * vec3(.26, .29, .19) : c; }
