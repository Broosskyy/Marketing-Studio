shader_type spatial;
render_mode cull_disabled, skip_vertex_transform, diffuse_burley, alpha_to_coverage;
#include "common.gdshaderinc"
#include "platz.gdshaderinc"
#include "laterne.gdshaderinc"
#include "laub.gdshaderinc"
global uniform sampler2D karte : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
global uniform sampler2D maske : filter_linear, repeat_disable;
global uniform sampler2D platz : filter_linear, repeat_disable;
uniform vec2 mitte; uniform float S = 64.;
uniform vec4 halle[3]; uniform vec2 halb[3];
varying vec3 vg; varying vec3 bl; varying float eb; varying float hy; varying float fern;
void vertex() {
	float i = float(INSTANCE_ID); vec3 o = fract(vec3(i * .754877, i * .569840, i * .438579)); o.xz = vec2(h21(vec2(i, 3.1)), h21(vec2(i * .37, 91.7))); o.y = h21(vec2(i * 1.3, 17.)); vec2 gp = o.xz * S; gp += floor((mitte - gp) / S + .5) * S; vec2 gu = (gp - BX.xy) / BX.zw; vec3 mk = textureLod(maske, gu, 0.).rgb, gc = textureLod(karte, gu, 0.).rgb; vec2 pu = (gp - vec2(-720., -700.)) / vec2(1856., 1344.);
	float pz = any(greaterThan(abs(pu - .5), vec2(.5))) ? 0. : step(.4, textureLod(platz, pu, 0.).r), gn = smoothstep(-.05, .02, gc.g - max(gc.r, gc.b)), wi = n3(vec3(gp * .045, 4.)) + .35 * (n3(vec3(gp * .31, 7.)) - .5), hoch = smoothstep(.52, .64, wi); eb = 6. + step(fract(o.y * 57.), hoch); float weg = length(gp - mitte);
	float da = smoothstep(.45, .7, gn) * (1. - smoothstep(.12, .3, mk.r + mk.b + pz)), gs = da * smoothstep(S * .5, S * .34, weg) * mix(.8, 1.1, hoch) * (.75 + .5 * fract(o.y * 91.)); float tr = tritt(gp); gs *= step(tr, o.y * 1.6) * (1. - .6 * tr);
	for (int k = 0; k < 3; k++) { vec2 q = gp - halle[k].xy; if (abs(dot(q, halle[k].zw)) < halb[k].x + 1.5 && abs(dot(q, vec2(-halle[k].w, halle[k].z))) < halb[k].y + 1.) gs = 0.; }
	float ga = o.y * 62.8, c = cos(ga), s = sin(ga); vec3 w = vec3(VERTEX.x * c - VERTEX.z * s, VERTEX.y, VERTEX.x * s + VERTEX.z * c) * gs; float wind = sin(TIME * 1.7 + gp.x * .35 + gp.y * .2) + .5 * sin(TIME * 3.9 + gp.y * 1.3); w.xz += vec2(.8, .5) * wind * VERTEX.y * VERTEX.y * .16 * gs + gp;
	w.y = gs > .05 ? w.y + hgt(gp) : -999.; hy = VERTEX.y; fern = weg / S; vec3 g = wiese(photo(gc), gp); vg = g * (.85 + .3 * fract(o.y * 37.)); bl = buehnenlicht(gp) + laterne(vec3(gp.x, hgt(gp), gp.y), vec3(0., 1., 0.)) * .4; VERTEX = (VIEW_MATRIX * vec4(w, 1.)).xyz; NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0., 1., 0.));
}
void fragment() { vec4 t = zweig(UV, eb); t.a *= 1. - smoothstep(.55, 1., abs(UV.x * 2. - 1.) + (h21(floor(UV * vec2(60., 1.))) - .5) * .5);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	if (t.a < .45) discard;
#else
	ALPHA = clamp(t.a, 0., 1.); ALPHA_SCISSOR_THRESHOLD = .4; ALPHA_ANTIALIASING_EDGE = .25; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(karten, 0).xy);
#endif
	float l = dot(vg, vec3(.3, .59, .11)); t.rgb /= HOCH; vec3 q = t.rgb / vec3(.085, .10, .035), c = mix(vg * (.35 + .65 * q), t.rgb * clamp(l / .09, .7, 1.4), .4) * mix(.75, 1.35, smoothstep(0., eb > 6.5 ? .34 : .17, hy)); c = mix(vg, c * (HOCH > 1. ? .72 : 1.), smoothstep(0., .1, hy)); ALBEDO = c; ROUGHNESS = .75; SPECULAR = .22; BACKLIGHT = c * vec3(.7, .8, .25) * smoothstep(.02, .3, hy); EMISSION = c * bl * 1.7; NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0., 1., 0.)); }
