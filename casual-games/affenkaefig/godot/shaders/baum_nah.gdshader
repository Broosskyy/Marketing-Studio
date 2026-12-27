shader_type spatial;
render_mode cull_disabled, skip_vertex_transform, diffuse_lambert_wrap;
#include "baum.gdshaderinc"
void vertex() {
	vec4 p; float art; vec3 bt; baum(start + INSTANCE_ID, p, art, bt); tint = bt; float con = step(.5, art) * step(art, 1.5), h = p.w, rw = mix(clamp(h * .34, 1.1, 5.2), clamp(h * .2, 1., 3.4), con); if (art > 1.5) rw = max(.7, h * .62);
	vec3 q = VERTEX; float a = fract(sin(p.x * 12.9 + p.z * 78.2) * 43758.5) * 6.28; q.xz = dreh(a) * q.xz; float ky = VERTEX.y; if (art > 1.5) ky = max(0., (ky - .3) * 1.35);
	float tap = mix(1. + .13 * sin(a * 3. + atan(q.z, q.x) * 3.), 1.75 * (1.02 - ky), con); vec3 w = vec3(q.x * rw * tap, ky * h, q.z * rw * tap); w.xz += (sin(TIME * 1.4 + p.x * .3 + VERTEX.y * .8) * .012 + sin(TIME * 3.1 + p.z) * .005) * ky * h;
	tk = UV2.x; ao = .42 + .58 * smoothstep(.25, .95, ky) * (.7 + .3 * length(VERTEX.xz)); if (con > .5 && UV.x < .5) UV.x += .5;
	VERTEX = (VIEW_MATRIX * vec4(w + p.xyz, 1.)).xyz; NORMAL = normalize(mat3(VIEW_MATRIX) * NORMAL);
}
void fragment() {
	vec4 t = texture(bild, UV); if (tk < .5 && t.a < .42) discard; float d = length(VERTEX); if (d < 4.5 && fract(sin(dot(floor(FRAGCOORD.xy), vec2(12.9898, 78.233))) * 43758.5) > smoothstep(2.6, 4.5, d)) discard;
	if (!FRONT_FACING) NORMAL = -NORMAL; ALBEDO = tk > .5 ? vec3(.16, .12, .09) : tint * (.25 + t.rgb * 2.5) * ao; ROUGHNESS = 1.; SPECULAR = .1; if (tk < .5) BACKLIGHT = ALBEDO * .5;
}
