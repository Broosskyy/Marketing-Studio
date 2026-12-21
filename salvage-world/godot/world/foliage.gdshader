shader_type spatial;
render_mode cull_disabled;
uniform float wind = 0.06;
void vertex(){
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	float phase = TIME*2.1 + dot(p.xz,vec2(.71,.32));
	VERTEX.x += wind*clamp(VERTEX.y,0.,1.)*(sin(phase)+sin(phase*1.73)*.28);
	NORMAL = normalize(NORMAL*.82 + vec3(0.,.56,0.));
}
void fragment(){
	ALBEDO = OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2));
	ROUGHNESS=.84;
}
