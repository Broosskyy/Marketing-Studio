shader_type spatial;
render_mode depth_draw_never, cull_disabled;
#include "common.gdshaderinc"
global uniform sampler2D karte : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D luft : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 org = vec3(0.);
varying vec3 rd; varying vec3 wp;
void vertex() { rd = CUSTOM0.xyz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; w.y = hgt(w.xz) + .03; NORMAL = hnor(w.xz, 4.); wp = w; w = mix(w, CAMERA_POSITION_WORLD, .006); VERTEX = w - MODEL_MATRIX[3].xyz; }
void fragment() {
	float t = floor(rd.z + .5), ax = abs(rd.x), d = length(VERTEX), nr = 1. - smoothstep(10., 45., d), f = fbm(vec3(wp.xz * 1.3, 1.)), g = mix(.5, n3(vec3(wp.xz * 38., 3.)), nr), bm = 0., ro = .9, al;
	vec3 av = photo(org.z > .5 ? textureLod(luft, (wp.xz - org.xy) / 256., 5.).rgb : texture(karte, (wp.xz - BX.xy) / BX.zw).rgb); vec3 c = mix(av, vec3(dot(av, vec3(.3, .59, .11))), .75);
	if (t > 8.5) { c = mix(c, vec3(.22, .212, .2), .65) * (.8 + .35 * f); vec2 q = wp.xz * 2.6; q.x += .5 * mod(floor(q.y), 2.); vec2 z = fract(q); float jo = min(min(z.x, 1. - z.x), min(z.y, 1. - z.y)); c *= mix(1., .62 + .38 * smoothstep(.0, .07, jo), nr) * (.88 + .24 * mix(.5, h21(floor(q)), nr)); bm = smoothstep(0., .07, jo) * .012 * nr; c = mix(c, vec3(.33, .32, .305), step(.94, ax)); al = .92; }
	else { float cr = smoothstep(.012, .0, abs(fbm(vec3(wp.xz * .8, 8.)) - .5)) * smoothstep(.55, .7, n3(vec3(wp.xz * .11, 2.))), pt = step(.8, h21(floor(vec2(rd.y / 7., rd.x * 1.5 + 2.)))) * step(ax, .9);
		c = mix(c, vec3(.115, .112, .11), .72) * (.78 + .36 * f) * (.72 + .56 * g); c *= 1. - .5 * cr * nr - .16 * pt; c *= 1. + .1 * smoothstep(.25, .0, abs(ax - .5)); bm = g * .006 * nr; ro = .86 - .1 * f; al = .94; float wr = .75 + .25 * smoothstep(.3, .6, f);
		if (t < 2.5 && t > .5) c = mix(c, vec3(.72), (1. - smoothstep(.014, .02, ax)) * step(.5, fract(rd.y / 9.)) * wr); if (t < 1.5) c = mix(c, vec3(.72), smoothstep(.925, .932, ax) * (1. - smoothstep(.955, .962, ax)) * wr); }
	al *= (1. - smoothstep(60., 170., d)) * (1. - smoothstep(.93, 1., ax) * step(t, 8.5) * .7);
	ALBEDO = c; ALPHA = al; ROUGHNESS = ro; SPECULAR = .4; if (nr > .01) NORMAL = bump(NORMAL, VERTEX, bm, nr);
}
