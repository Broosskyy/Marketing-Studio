shader_type spatial;
varying vec3 world;
void vertex(){
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	VERTEX.y+=sin(world.x*1.6+TIME)*.035+cos(world.z+TIME)*.04;
}
void fragment(){
	vec2 p=world.xz;
	float f=sin(p.x*.9+TIME+sin(p.y*3.))+sin(p.y*5.+TIME*1.4+sin(p.x*3.));
	NORMAL=normalize(NORMAL + vec3(f*.038,0.,sin(p.y*6.+f)*.09));
	ALBEDO=mix(vec3(.012,.22,.33),vec3(.035,.65,.56),smoothstep(-96.,-58.,p.x))+smoothstep(1.86,2.,f)*.52;
	ROUGHNESS=.2;
	METALLIC=.28;
}
