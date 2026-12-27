shader_type spatial;
#include "ding.gdshaderinc"
instance uniform vec3 fell = vec3(.1); instance uniform vec3 haut = vec3(.5);
void vertex() { lp = VERTEX; }
void fragment() { float k = COLOR.r; vec3 em = vec3(0.); ALBEDO = mix(lin(fell) * vec3(1., 1.3, 1.5), lin(haut), k) * (.3 + .7 * COLOR.g) * (.8 + .4 * fbm(lp * 9.)); ROUGHNESS = .85 - .4 * k; rand(NORMAL, VIEW, 1.1, em); EMISSION = em + ALBEDO * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 2.2; }
