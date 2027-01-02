// Foto-Materialien (tools/pack-stoffe.py): farbe geteilt durch ihren Mittelwert, damit jede Grundfarbe moeglich ist
uniform sampler2DArray farbe : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray hoehe : filter_linear_mipmap, repeat_enable;
const vec3 SM[10] = vec3[10](vec3(.2403, .2245, .2126), vec3(.1704, .1189, .0816), vec3(.4073, .3663, .3512), vec3(.1550, .0997, .0832), vec3(.1880, .1374, .0759), vec3(.3198, .2357, .1061), vec3(.2980, .2361, .1510), vec3(.0712, .0466, .0189), vec3(.1933, .2001, .1983), vec3(.3108, .0864, .0269));
const float ASPHALT = 0., GEHWEG = 1., PUTZ = 2., KLINKER = 3., STEIN = 4., WIESE = 5., SCHOTTER = 6., LAUB = 7., SCHIEFER = 8., ZIEGEL = 9.;
vec3 stoff(float l, vec2 uv) { vec3 c = texture(farbe, vec3(uv, l)).rgb; return c * (c * (c * .305306 + .682171) + .012523) / SM[int(l)]; } // Ebenen kommen ohne sRGB-Umrechnung an
const float HO[10] = float[10](.0012, .0035, 0., .011, .020, .010, .008, .010, .011, .020); // Tiefe des Reliefs in Kachelbreiten
global uniform float tiefe;
// Echte Tiefe: der Blick wandert durch das Hoehenbild, bis er auf die Oberflaeche trifft. v zeigt zum Auge (entlang uv.x, uv.y, Normale)
vec2 tiefer(float l, vec2 uv, vec3 v, float k) { float h = HO[int(l)] * tiefe * k; if (h < .0004) return uv; vec2 s = -v.xy / max(v.z, .22) * h, a = dFdx(uv), b = dFdy(uv); float t = 0., e = 0., q = 0.; for (int i = 0; i < 12; i++) { q = 1. - textureGrad(hoehe, vec3(uv + s * t, l), a, b).r; if (q <= t) break; e = q - t; t += 1. / 12.; } float n = t - q; return uv + s * (t - n / max(n + e, 1e-3) / 12. * step(.01, t)); }
float mulde(float l, vec2 uv, float k) { return mix(1., .5 + .5 * smoothstep(0., .7, texture(hoehe, vec3(uv, l)).r), k * min(tiefe, 1.)); } // in Fugen und unter Ziegeln ist es dunkler
vec3 rel(float l, vec2 uv) { vec3 r = texture(relief, vec3(uv, l)).rgb; return vec3(r.rg * 2. - 1., r.b); }
// Zwei verdrehte Lagen, damit sich nichts sichtbar wiederholt
vec3 stoff2(float l, vec2 uv, float k) { return mix(stoff(l, uv), stoff(l, mat2(vec2(.61, .47), vec2(-.47, .61)) * uv + .37), k); }
vec3 kipp(vec3 n, vec3 t, vec3 b, vec2 r, mat4 v) { return normalize(n + (v * vec4(t * r.x + b * r.y, 0.)).xyz); }
