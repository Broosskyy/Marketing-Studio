shader_type spatial;
varying vec3 world_position;
void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	VERTEX.y += cos(world_position.z*.31 + TIME*.8)*.055;
}
void fragment() {
	vec2 p = world_position.xz;
	float swell = sin(p.y*1.8 + sin(p.x*.57)*1.3 - TIME*.87);
	float ripple = sin(p.x*3.3+p.y*.85+TIME*1.4);
	float foam = smoothstep(.91,1.0,swell)*smoothstep(.42,.93,ripple);
	vec3 deep = vec3(.12,.33,.41);
	vec3 shallow = vec3(.37,.69,.63);
	vec3 tinted = mix(deep,shallow,smoothstep(-95.,-42.,p.x));
	tinted = mix(tinted,vec3(.85,.91,.77),foam*.45);
	ALBEDO = OUTPUT_IS_SRGB ? tinted : pow(tinted,vec3(2.2));
	NORMAL = normalize(NORMAL + vec3(.025*ripple,0.,.06*swell));
	ROUGHNESS = .31;
}
