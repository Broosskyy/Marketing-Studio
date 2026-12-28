extends RefCounted
# Shared shader parts: noise for sky and ground, and the little lit or glowing pictures of all effects.
const NOISE := """
float hash(vec2 p) { p = fract(p*vec2(0.1031,0.1030)); p += dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*1.7); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1.0,0.0)),f.x),mix(hash(i+vec2(0.0,1.0)),hash(i+vec2(1.0,1.0)),f.x),f.y);
}
"""

const SPRITE := """shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
varying flat vec4 kind;
varying flat vec4 tone;
void vertex() { kind = INSTANCE_CUSTOM; tone = COLOR; }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
	vec4 h = fract(sin(vec4(dot(i,vec2(12.9,78.2)),dot(i+vec2(1.0,0.0),vec2(12.9,78.2)),dot(i+vec2(0.0,1.0),vec2(12.9,78.2)),dot(i+vec2(1.0,1.0),vec2(12.9,78.2))))*437.58);
	return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);
}
void fragment() {
	vec2 p = UV*2.0-1.0;
	float d = length(p);
	vec3 c = pow(tone.rgb,vec3(2.2));
	float a = tone.a;
	float add = 0.0;
	int k = int(kind.x+0.5);
	if (k==0) {
		// disc with a rim: y rim width, z fill, w part of the circle
		if (d>1.0) discard;
		float soft = fwidth(d)*1.5;
		float rim = smoothstep(1.0-kind.y-soft,1.0-kind.y,d)*(1.0-smoothstep(1.0-soft,1.0,d));
		if (kind.w<0.999 && fract(atan(p.x,-p.y)/6.2832+1.0)>kind.w) rim = 0.0;
		a *= max(rim,kind.z*step(d,1.0));
		add = 0.35;
	} else if (k==1) {
		// band: y softness of the edge, w glow
		float edge = abs(p.y);
		a *= mix(1.0-smoothstep(0.86,1.0,edge),pow(max(0.0,1.0-edge),1.6),kind.y);
		a *= mix(1.0,1.0-smoothstep(0.7,1.0,abs(p.x)),kind.z);
		add = kind.w;
	} else if (k==2) {
		a *= pow(max(0.0,1.0-d),2.0);
		add = 1.0;
	} else if (k==3) {
		// fire: y age, z seed
		float n = noise(p*2.6+kind.z*17.0)*0.6+noise(p*5.5-kind.z*9.0)*0.4;
		float body = 1.0-smoothstep(0.30,1.0,d+(0.5-n)*0.7+kind.y*0.35);
		c = mix(c,vec3(1.0,0.93,0.70),clamp((1.0-d*1.5)*(1.0-kind.y*1.3),0.0,1.0));
		a *= body;
		add = 0.55*(1.0-kind.y);
	} else if (k==4) {
		float n = noise(p*2.4+kind.z*13.0);
		a *= 1.0-smoothstep(0.25,1.0,d+(0.5-n)*0.6);
	} else if (k>5) {
		// Solid little shapes for looks. x stays, y points up.
		vec2 q = vec2(p.x,-p.y);
		vec2 m = abs(q);
		float e = fwidth(q.x)+fwidth(q.y);
		float far = 1.0;
		if (k==6) { far = m.x/0.42+m.y-1.0; c *= q.x>0.0 ? 1.25 : 0.70; }
		else if (k==7) {
			float hex = max(m.x*0.866+m.y*0.5,m.y);
			far = hex-0.92;
			c *= q.y>m.x*0.58 ? 1.35 : q.x>0.0 ? 0.95 : 0.65;
			if (hex<0.42) c = pow(tone.rgb,vec3(2.2))*1.5;
			if (hex>0.74) c = vec3(1.0,0.75,0.18);
		} else if (k==8) far = sqrt(m.x)+sqrt(m.y)-1.0;
		else if (k==9) {
			float turn = atan(q.y,q.x);
			turn = abs(mod(turn+0.5236,1.0472)-0.5236);
			vec2 arm = vec2(cos(turn),sin(turn))*d;
			far = max(arm.y-0.085,arm.x-0.95);
			far = min(far,max(abs(arm.y-(arm.x-0.42))-0.09,max(0.42-arm.x,arm.x-0.72)));
		} else if (k==10) {
			far = m.x-0.60*sqrt(max(0.0,1.0-q.y*q.y))*(0.62+0.38*q.y);
			far = max(far,q.y-0.72-m.x*0.9);
			c *= 0.78+0.28*q.y;
		} else if (k==11) {
			float y = q.y-kind.y*m.x*0.5;
			far = max(y-(0.30-0.22*m.x*m.x),-0.34*(1.0-m.x)+0.20*abs(sin(m.x*6.2832))-0.04-y);
			far = max(far,m.x-0.97);
			far = min(far,max(abs(m.x-0.10)-0.05,max(q.y-0.52,-q.y)));
		} else if (k==12) {
			float edge = max(m.x,m.y);
			far = max(edge-0.95,0.89-edge);
			a *= max(1.0-smoothstep(-e,e,far),0.35*max(0.0,1.0-abs(edge-0.90)*9.0));
			far = -1.0;
			add = 0.5;
		} else if (k==13) {
			float tip = 0.80-1.0*abs(fract(q.x/0.8+0.5)-0.5)*2.0;
			far = max(m.x-0.84,max(q.y-max(tip,-0.30),-0.70-q.y));
			if (q.y<-0.42) c *= 0.7;
		} else if (k==14) { far = d-0.92; c = mix(c*(1.1-0.6*d),vec3(1.0),smoothstep(0.30,0.12,length(q-vec2(-0.30,0.35)))); }
		else { far = max(m.x-0.92,m.y-0.60); c = mix(c*0.62,vec3(1.0),smoothstep(0.35,0.0,abs(q.x+q.y*0.5-kind.y))); }
		a *= 1.0-smoothstep(-e*0.5,e*0.5,far);
	} else {
		// spark: pointed at both ends
		float body = max(0.0,1.0-abs(p.y)/max(0.05,1.0-abs(p.x)));
		a *= body;
		add = 1.0;
	}
	if (a<0.004) discard;
	ALBEDO = c*a;
	ALPHA = a*(1.0-add);
}"""
