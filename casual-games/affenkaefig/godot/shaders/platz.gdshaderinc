// Festivalwiese: niedergetretene Flaechen vor den Buehnen und auf den Wegen, nachts Buehnenlicht auf dem Boden. Lage wie Festival.SZENEN
const vec4 BUE[6] = vec4[6](vec4(0., -40., 30., 40.), vec4(-109., 6., 17., 20.), vec4(102., -36., 17., 18.), vec4(-203., 28., 27., 27.), vec4(-74., -138., 21., 21.), vec4(66., -162., 16., 16.)); // Mitte des Publikums, halbe Breite und Tiefe
const vec3 BUF[6] = vec3[6](vec3(1.5, .35, .08), vec3(1.4, .10, .16), vec3(.12, .8, 1.3), vec3(1.4, .75, .12), vec3(.35, .30, 1.5), vec3(1.2, .10, .65));
const vec4 WEGE[8] = vec4[8](vec4(0., 124., 0., -5.), vec4(0., 24., 61., 24.), vec4(61., 6., 61., 76.), vec4(0., 28., -190., 28.), vec4(-32., 20., -74., -112.), vec4(32., 10., 88., -20.), vec4(36., -30., 60., -140.), vec4(0., 66., -58., 66.)); // von, nach
bool auf_platz(vec2 p) { return p.x > -260. && p.x < 160. && p.y > -200. && p.y < 145.; }
float tritt(vec2 p) {
	if (!auf_platz(p)) return 0.;
	float t = 0., n = n3(vec3(p * .16, 4.)) - .5, m = n3(vec3(p * .9, 2.)) - .5;
	for (int i = 0; i < 6; i++) { vec2 q = (p - BUE[i].xy) / (i == 0 ? BUE[i].zw : BUE[i].wz); t = max(t, .95 * smoothstep(1.25, .75, length(q) + n * .5 + m * .2)); }
	for (int i = 0; i < 8; i++) { vec2 a = WEGE[i].xy, b = WEGE[i].zw - a; float d = length(p - a - b * clamp(dot(p - a, b) / dot(b, b), 0., 1.)); t = max(t, .9 * smoothstep(5.2, 2.2, d + n * 4. + m * 1.6)); }
	return t; }
vec3 buehnenlicht(vec2 p) {
	if (night < .05 || !auf_platz(p)) return vec3(0.);
	vec3 c = vec3(0.); for (int i = 0; i < 6; i++) { vec2 q = p - BUE[i].xy; float w = beat * .4 + float(i) * 2.1; q += vec2(sin(w), cos(w * .8)) * 9.; c += BUF[i] * exp(-dot(q, q) / (i == 0 ? 2000. : 900.)) * (.45 + .55 * beatk(beat + float(i) * .25)); }
	vec2 q = abs(p - vec2(0., 56.)) - vec2(30., 40.); c += vec3(.62, .40, .16) * (1. - smoothstep(0., 14., max(q.x, q.y))) * (.75 + .25 * cos((p.y - 14.) * .3696)); // unter den Lichterketten
	q = abs(p - vec2(61.5, 40.)) - vec2(3., 36.); c += vec3(.60, .42, .20) * (1. - smoothstep(0., 13., max(q.x, q.y))) * (.8 + .2 * cos((p.y - 12.) * .4833)); // Essensmeile
	return c * night * 1.7; }
