shader_type spatial;
#include "form.gdshaderinc"
// Menschen (tools/leute/person.py): Haut mit durchscheinendem Licht, Stoff mit feinem Gewebe; farbe.a = 0 heisst: Oberteil, darf umgefaerbt werden
instance uniform float gold = 0.; instance uniform vec4 hemd : source_color = vec4(0.); uniform vec3 grund : source_color = vec3(.5);
void fragment() {
	vec4 q = texture(relief, UV), f = texture(farbe, UV); vec3 c = f.rgb, em = vec3(0.); float haut = step(.2, q.w) * (1. - smoothstep(.52, .56, q.w)), auge = 1. - step(.14, q.w), ao = q.z * q.z * .6 + q.z * .4; c = mix(c, hemd.rgb * clamp(dot(c, vec3(.33)) / max(dot(grund, vec3(.33)), .004), .3, 2.2), hemd.a * (1. - f.a));
	vec3 n = kante(VERTEX, NORMAL, UV, q.xy * 2. - 1., 1.1); float st = smoothstep(.72, .84, q.w); vec2 g = UV * 15000.; float web = sin(g.x) * sin(g.y) * (1. - smoothstep(.6, 2., max(length(dFdx(g)), length(dFdy(g))))); c *= 1. + .22 * web * st;
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.)).xyz; float fr = pow(max(1. - clamp(dot(n, VIEW), 0., 1.), 0.), 5.);
	NORMAL = n; ALBEDO = c * mix(vec3(1.), vec3(1.10, .92, .86), haut * (1. - ao)) * (.55 + .45 * ao); AO = ao; AO_LIGHT_AFFECT = .3; ROUGHNESS = q.w; SPECULAR = mix(.28, .42, haut); BACKLIGHT = haut * c * vec3(.42, .13, .08); SSS_STRENGTH = haut * .28;
	em += spiegel(r) * ao * (.02 + .45 * fr) * (1. - q.w) * (1. - q.w) * (1. + 1.5 * auge); em += spiegel(r) * fr * st * .05 * ao; rand(n, VIEW, .45 * ao, em); em += c * abend(n, VERTEX, INV_VIEW_MATRIX) * 1.5 * ao; em += vec3(1., .5, .06) * gold * (.1 + .9 * pow(max(1. - clamp(dot(n, VIEW), 0., 1.), 0.), 2.)); EMISSION = em + vec3(.54, .29, 0.) * gold * .5;
}
