shader_type spatial;
// Fensterbank und Klapplaeden: welche Fenster es gibt, wuerfelt dieselbe Rechnung wie in haus.gdshader aus
#include "common.gdshaderinc"
#include "laterne.gdshaderinc"
varying vec3 wp; varying vec3 wn; varying vec3 fa; varying vec3 lo; varying flat float teil; varying flat float ho;
void vertex() {
	float cx = INSTANCE_CUSTOM.x, fl = INSTANCE_CUSTOM.y, kd = floor(INSTANCE_CUSTOM.z + .5), sd = INSTANCE_CUSTOM.w; vec3 ext = COLOR.rgb; teil = UV.x; lo = VERTEX;
	float nx = max(1., floor(ext.z / 2.75)), h1 = h21(vec2(cx + sd * 7., fl + sd)), h2 = h21(vec2(cx * 3. + sd, fl * 5. + 1.)); vec2 a = vec2(-.56, .95), b = vec2(.56, 2.3); if (h2 > .82) { a.x = -.95; b.x = .95; }
	bool blind = kd < .5, door = fl < .5 && kd < 3.5 && abs(cx - floor(nx * .5 * (.4 + fract(sd * 3.7)))) < .5 && fract(sd * 9.1) < min(ext.z * .07, .5) && !blind;
	float da = (h1 < (blind ? .45 : .1) || door) ? 0. : 1.; float laden = step(.62, fract(sd * 5.71)) * step(kd, 3.5) * step(.5, kd) * step(ext.x, 9.5) * step((b.x - a.x) + 1.9, ext.z / nx + 1.); vec3 s, m; ho = b.y - a.y + .1;
	if (teil < .5) { s = vec3(b.x - a.x + .26, .045, .17); m = vec3(0., a.y - .1, .06); } else { da *= laden; float l = (b.x - a.x) * .5; s = vec3(l * .94, ho, .045); m = vec3((teil < 1.5 ? -1. : 1.) * (b.x + .1 + l * .5), (a.y + b.y) * .5, .045); }
	fa = teil < .5 ? mix(vec3(.30, .29, .28), vec3(.52, .50, .47), step(.5, fract(sd * 2.3))) : sd * 0. + (fract(sd * 11.3) < .35 ? vec3(.035, .10, .055) : fract(sd * 11.3) < .6 ? vec3(.14, .06, .03) : fract(sd * 11.3) < .8 ? vec3(.09, .13, .17) : vec3(.45, .43, .39));
	VERTEX = (VERTEX * s + m) * da; wp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.)).xyz);
}
void fragment() { vec3 c = fa * (.85 + .3 * n3(wp * 6.)); float r = .7; if (teil > .5 && UV.y < .5) { vec2 q = abs(lo.xy); float l = fract((lo.y + .5) * ho / .055), in_ = step(q.x, .39) * step(q.y, .455) * step(.025, q.y); c *= mix(1., .45 + .75 * l, in_ * (1. - smoothstep(8., 30., length(VERTEX)))); c *= mix(1., .75, in_); r = .6; } ALBEDO = c; ROUGHNESS = r; EMISSION = c * laterne(wp, wn); }
