shader_type spatial;
render_mode cull_disabled, skip_vertex_transform, diffuse_lambert_wrap;
#include "common.gdshaderinc"
#include "platz.gdshaderinc"
#include "laterne.gdshaderinc"
global uniform sampler2D karte : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
global uniform sampler2D maske : filter_linear, repeat_disable;
global uniform sampler2D platz : filter_linear, repeat_disable;
uniform vec2 mitte;
uniform vec4 halle[3]; // Mitte und Richtung der begehbaren Hallen: auf Hallenboden waechst nichts
uniform vec2 halb[3];
varying vec4 vg; varying vec3 bl;
void vertex() {
	float i = float(INSTANCE_ID); vec3 o = fract(vec3(i * .754877, i * .569840, i * .438579)); const float S = 52.; vec2 gp = o.xz * S; gp += floor((mitte - gp) / S + .5) * S; vec2 gu = (gp - BX.xy) / BX.zw; vec3 mk = textureLod(maske, gu, 0.).rgb, gc = textureLod(karte, gu, 0.).rgb;
	vec2 pu = (gp - vec2(-720., -700.)) / vec2(1856., 1344.); float pz = any(greaterThan(abs(pu - .5), vec2(.5))) ? 0. : step(.4, textureLod(platz, pu, 0.).r), gn = smoothstep(-.05, .02, gc.g - max(gc.r, gc.b)), gs = (.55 + o.y) * gn * smoothstep(.45, .7, gn) * (1. - smoothstep(.12, .3, mk.r + mk.b + pz)) * smoothstep(S / 2., S / 2. - 10., length(gp - mitte)), ga = o.y * 62.8; vec3 w = vec3(VERTEX.x * cos(ga) - VERTEX.z * sin(ga), VERTEX.y, VERTEX.x * sin(ga) + VERTEX.z * cos(ga)) * gs * 1.25; float tr = tritt(gp); gs *= step(tr, o.y * 1.6); w *= 1. - .6 * tr; bl = buehnenlicht(gp) + laterne(vec3(gp.x, hgt(gp), gp.y), vec3(0., 1., 0.)) * .4;
	for (int k = 0; k < 3; k++) { vec2 q = gp - halle[k].xy; if (abs(dot(q, halle[k].zw)) < halb[k].x + 1.5 && abs(dot(q, vec2(-halle[k].w, halle[k].z))) < halb[k].y + 1.) gs = 0.; }
	w.xz += gp + vec2(sin(TIME * 1.8 + gp.x * .4), cos(TIME * 1.5 + gp.y * .4)) * VERTEX.y * .16 * gs; if (gs > .01) w.y += hgt(gp); else w.y = -999.; vg = vec4(wiese(photo(gc), gp) * (.8 + .5 * fract(o.y * 37.)), VERTEX.y); VERTEX = (VIEW_MATRIX * vec4(w, 1.)).xyz; NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0., 1., 0.));
}
void fragment() { ALBEDO = vg.rgb * (.7 + vg.a * 4.5); ROUGHNESS = 1.; SPECULAR = .1; EMISSION = ALBEDO * bl * 1.7; }
