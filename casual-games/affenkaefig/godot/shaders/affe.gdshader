shader_type spatial;
#include "form.gdshaderinc"
instance uniform float gold = 0.;
void fragment() {
	vec4 q = texture(relief, UV); vec3 c = texture(farbe, UV).rgb, n = kante(VERTEX, NORMAL, UV, q.xy * 2. - 1., 1.15), em = vec3(0.); float me = 1. - step(.22, q.w) * 1.; me *= step(.13, q.w); float ao = q.z * q.z * .75 + q.z * .25;
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.)).xyz; float fr = pow(max(1. - clamp(dot(n, VIEW), 0., 1.), 0.), 5.);
	NORMAL = n; ALBEDO = c * mix(.45 + .55 * ao, 1., .0) * mix(vec3(1.), vec3(1.05, .97, .92), 1. - ao); AO = ao; AO_LIGHT_AFFECT = .35; ROUGHNESS = q.w; METALLIC = me * .55; SPECULAR = .4;
	em += spiegel(r) * ao * (me * c * 1.1 + (1. - me) * (.03 + .5 * fr) * (1. - q.w) * (1. - q.w)); rand(n, VIEW, .55 * ao, em); em += c * abend(n, VERTEX, INV_VIEW_MATRIX) * 1.5 * ao; em += c * smoothstep(.55, .95, max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) * min(night, 1.) * .5 * (.6 + .8 * beatk(beat)); em += vec3(1., .5, .06) * gold * (.1 + .9 * pow(max(1. - clamp(dot(n, VIEW), 0., 1.), 0.), 2.)); EMISSION = em + vec3(.54, .29, 0.) * gold * .5;
}
