shader_type spatial;
render_mode cull_disabled, skip_vertex_transform, shadows_disabled, diffuse_lambert_wrap;
#include "baum.gdshaderinc"
instance uniform int schritt = 1;
void vertex() {
	vec4 p; float art; vec3 bt; baum(start + INSTANCE_ID * schritt, p, art, bt); tint = bt; float on = step(g_pt.y, max(abs(p.x - g_pt.x), abs(p.z - g_pt.z))), h = p.w * on, rw = mix(h * .44, h * .3, step(.5, art)); if (art > 1.5) rw = h * .8; rw *= schritt > 3 ? 1.7 : schritt > 1 ? 1.25 : 1.;
	vec2 q = dreh(fract(sin(p.x * 12.9 + p.z * 78.2) * 43758.5) * 3.14) * VERTEX.xz; vec3 w = vec3(q.x * rw * 2., VERTEX.y * h, q.y * rw * 2.) + p.xyz; ao = .5 + .5 * VERTEX.y; UV = vec2((UV.x + art) / 3., 1. - UV.y); tk = 0.;
	VERTEX = (VIEW_MATRIX * vec4(w, 1.)).xyz; NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0., 1., 0.));
}
void fragment() { vec4 t = texture(bild, UV); if (t.a < .42) discard; ALBEDO = tint * (.22 + t.rgb * 2.1) * ao; ROUGHNESS = 1.; SPECULAR = .1; }
