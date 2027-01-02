shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
#include "form.gdshaderinc"
// Haarstreifen: haar = Helligkeit, Tiefe, Zufall je Haar, Deckung; Glanz laeuft quer zur Straehne
instance uniform float gold = 0.; uniform sampler2D haar : filter_linear_mipmap_anisotropic, repeat_disable; uniform vec3 ton : source_color = vec3(.2, .12, .08);
varying vec3 laengs; varying float zu;
void vertex() { lp = VERTEX; zu = CUSTOM0.x; laengs = (MODELVIEW_MATRIX * vec4(TANGENT, 0.)).xyz; }
void fragment() {
	vec4 h = texture(haar, UV); float a = h.a * (1. + .35 * max(0., log2(max(length(dFdx(UV)), length(dFdy(UV))) * 1024.))); ALPHA = clamp(a, 0., 1.); ALPHA_SCISSOR_THRESHOLD = .42; ALPHA_ANTIALIASING_EDGE = .25; ALPHA_TEXTURE_COORDINATE = UV * 1024.;
	float w = smoothstep(0., .35, UV.y); vec3 c = ton * (.38 + 1.05 * h.r) * (.80 + .4 * zu) * (.82 + .36 * h.b) * (.50 + .5 * w) * (.55 + .45 * h.g), em = vec3(0.); NORMAL = normalize(FRONT_FACING ? NORMAL : mix(NORMAL, -NORMAL, .0)); ALBEDO = c; ROUGHNESS = .6; SPECULAR = .2;
	BACKLIGHT = c * .5; rand(NORMAL, VIEW, .35, em); em += c * abend(NORMAL, VERTEX, INV_VIEW_MATRIX) * 1.4 + vec3(1., .55, .08) * gold * .8; EMISSION = em; }
void light() { vec3 t = normalize(laengs); float l = clamp(dot(NORMAL, LIGHT) * .6 + .4, 0., 1.); vec3 hv = normalize(LIGHT + VIEW); float s1 = dot(normalize(t + NORMAL * .12), hv), s2 = dot(normalize(t - NORMAL * .10), hv); DIFFUSE_LIGHT += l * ATTENUATION * LIGHT_COLOR / 3.1416; SPECULAR_LIGHT += (pow(max(0., sqrt(1. - s1 * s1)), 120.) * .035 + pow(max(0., sqrt(1. - s2 * s2)), 28.) * .12 * ALBEDO * 3.) * l * ATTENUATION * LIGHT_COLOR; }
