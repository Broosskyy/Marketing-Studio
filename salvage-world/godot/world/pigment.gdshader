shader_type spatial;
varying vec3 surface_position;
void vertex() {
	surface_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 p = surface_position;
	float wash = sin(p.x*.68 + p.z*.47 + sin(p.y*1.6)) * sin(p.z*.82 - p.y*.61);
	float strokes = sin(p.x*13. + p.z*17. + sin(p.z*6. - p.y*3.)*1.9);
	float grain = sin(dot(p, vec3(83.7,41.1,57.2)));
	vec3 pigment = COLOR.rgb * (.98 + .075*wash + .014*strokes + .016*grain);
	if (OUTPUT_IS_SRGB) { ALBEDO = pigment; }
	else { ALBEDO = pow(max(pigment, vec3(0.)), vec3(2.2)); }
	ROUGHNESS = .91;
}
