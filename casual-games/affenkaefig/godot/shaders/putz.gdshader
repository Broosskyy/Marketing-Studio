shader_type spatial;
#include "form.gdshaderinc"
// Kopfputz: Farbe je Punkt (linear), UV.x Rauheit, UV.y Metall, ganze Zweierschritte darin Leuchten
instance uniform float gold = 0.; varying vec3 wo;
void vertex() { wo = VERTEX; }
void fragment() {
	float li = floor(UV.y * .5) * .1, me = UV.y - floor(UV.y * .5) * 2.; vec3 c = COLOR.rgb, em = vec3(0.), n = normalize(NORMAL), r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.)).xyz; float fr = pow(max(1. - clamp(dot(n, VIEW), 0., 1.), 0.), 5.), gl = (1. - UV.x) * (1. - UV.x), st = step(.7, UV.x);
	c *= 1. + st * .25 * (n3(wo * 900.) - .5); ALBEDO = c; ROUGHNESS = UV.x; METALLIC = me * .7; SPECULAR = .5; em += spiegel(r) * gl * (.05 + .6 * fr + me * c); rand(n, VIEW, .35, em); em += c * li * (.6 + .6 * min(night, 1.)) + c * abend(n, VERTEX, INV_VIEW_MATRIX) * 1.3 + vec3(1., .55, .08) * gold * .6; EMISSION = em;
}
