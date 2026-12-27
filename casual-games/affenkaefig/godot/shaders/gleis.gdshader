shader_type spatial;
#include "common.gdshaderinc"
#include "stoff.gdshaderinc"
void fragment() {
	float x = UV.x, ax = abs(x), d = length(VERTEX), nr = 1. - smoothstep(25., 90., d); vec2 u = vec2(x, UV.y) / 1.5; vec3 c = vec3(.17, .15, .135) * stoff(SCHOTTER, u) * (.75 + .5 * stoff(SCHOTTER, u * 2.7).g); vec3 r = rel(SCHOTTER, u); float ro = .95, me = 0.;
	float sch = step(fract(UV.y / .62), .4) * step(ax, 1.28); c = mix(c, vec3(.16, .145, .125) * (.8 + .4 * h21(vec2(floor(UV.y / .62), 1.))), sch * nr); r.xy *= 1. - sch;
	float s = step(.675, ax) * step(ax, .805); c = mix(c, mix(vec3(.16, .09, .055), vec3(.55), step(.685, ax) * step(ax, .795) * step(.5, NORMAL.y * 0. + 1.)), s); ro = mix(ro, .3, s); me = s * .7;
	ALBEDO = c; ROUGHNESS = ro; METALLIC = me; NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(r.x, 0., -r.y, 0.)).xyz * (1. - s) * .8);
}
