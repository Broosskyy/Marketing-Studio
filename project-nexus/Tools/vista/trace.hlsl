// Path tracer for concept pictures. PARAMS is written by vista.py. Units are metres, y is up, x right, z forward (as in Unity).
struct Vtx { float3 p; uint n; float2 uv; uint c; };
struct Geom { uint v0, i0, mat, flags; };
struct Mat { float4 a, b, c, e, k; float scale, bump, spec, trans; uint kind, flags, tex, pad; };
struct Light { float3 p, e1, e2, em; float area, prob; uint alias_; float pick; };
struct Push { uint w, h, pass, y0, y1, seed, mode, spp, x0, x1; };
/*PARAMS*/
[[vk::push_constant]] Push pc;
[[vk::binding(0)]] RaytracingAccelerationStructure tlas;
[[vk::binding(1)]] RWStructuredBuffer<float4> acc;
[[vk::binding(2)]] RWStructuredBuffer<float4> aux;
[[vk::binding(3)]] StructuredBuffer<Vtx> V;
[[vk::binding(4)]] StructuredBuffer<uint> I;
[[vk::binding(5)]] StructuredBuffer<Geom> G;
[[vk::binding(6)]] StructuredBuffer<Mat> M;
[[vk::binding(7)]] StructuredBuffer<uint> IC;
[[vk::binding(8)]] StructuredBuffer<Light> LI;
[[vk::binding(9)]] RWStructuredBuffer<float4> SK;
[[vk::binding(10)]] StructuredBuffer<uint> TX;
[[vk::binding(11)]] StructuredBuffer<Params> QQ;
#define Q QQ[0]
static const float PI = 3.14159265;
static const uint SW = 1024, SH = 512;

// ---------------------------------------------------------------- random numbers and noise
static uint rs;
uint pcg(uint v){ uint s = v*747796405u+2891336453u, w = ((s>>((s>>28u)+4u))^s)*277803737u; return (w>>22u)^w; }
float rnd(){ rs = rs*747796405u+2891336453u; uint w = ((rs>>((rs>>28u)+4u))^rs)*277803737u; return float((w>>22u)^w)*2.3283064e-10; }
float2 rnd2(){ return float2(rnd(), rnd()); }
uint h3(int3 p){ uint3 q = uint3(p)*uint3(1597334673u, 3812015801u, 2798796415u); uint n = q.x^q.y^q.z; return pcg(n); }
float hf(uint h){ return float(h)*2.3283064e-10; }
float h31(int3 p){ return hf(h3(p)); }
float h21(float2 p){ return h31(int3(int2(floor(p)), 7)); }
float2 h22(float2 p){ uint h = h3(int3(int2(floor(p)), 11)); return float2(hf(h), hf(pcg(h))); }
float vn(float3 p){
	int3 i = int3(floor(p)); float3 f = p-floor(p); f = f*f*f*(f*(f*6-15)+10);
	return lerp(lerp(lerp(h31(i), h31(i+int3(1,0,0)), f.x), lerp(h31(i+int3(0,1,0)), h31(i+int3(1,1,0)), f.x), f.y),
	            lerp(lerp(h31(i+int3(0,0,1)), h31(i+int3(1,0,1)), f.x), lerp(h31(i+int3(0,1,1)), h31(i+int3(1,1,1)), f.x), f.y), f.z);
}
static const float3x3 RO = float3x3(0,.8,.6,-.8,.36,-.48,-.6,-.48,.64);
float fbm(float3 p, int o){ float s = 0, a = .5; for (int k = 0; k < o; k++){ s += a*vn(p); p = mul(RO, p)*2.03+17.1; a *= .5; } return s/(1-a*2); }
float vn2(float2 p){ return vn(float3(p, .5)); }
float fbm2(float2 p, int o){ return fbm(float3(p, 3.7), o); }
float billow(float3 p, int o){ float s = 0, a = .5; for (int k = 0; k < o; k++){ s += a*(1-abs(vn(p)*2-1)); p = mul(RO, p)*2.1+9.3; a *= .5; } return s/(1-a*2); }
// distance to the nearest and second nearest point, cell id
float3 voro(float2 p, float jit, out float2 id){
	float2 i = floor(p), f = p-i; float a = 9, b = 9; id = 0;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++){ float2 o = float2(x, y), r = o+.5+(h22(i+o)-.5)*jit-f; float d = dot(r, r); if (d < a){ b = a; a = d; id = i+o; } else b = min(b, d); }
	return float3(sqrt(a), sqrt(b), 0);
}
float3 voro3(float3 p, out float3 id){
	float3 i = floor(p), f = p-i; float a = 9, b = 9; id = 0;
	for (int z = -1; z <= 1; z++) for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++){
		float3 o = float3(x, y, z); uint h = h3(int3(i+o)); float3 r = o+float3(hf(h), hf(pcg(h)), hf(pcg(h+1)))-f; float d = dot(r, r); if (d < a){ b = a; a = d; id = i+o; } else b = min(b, d); }
	return float3(sqrt(a), sqrt(b), 0);
}
float sm(float a, float b, float x){ float t = saturate((x-a)/(b-a)); return t*t*(3-2*t); } // also for a > b
float sq(float x){ return x*x; }
float lum(float3 c){ return dot(c, float3(.2126, .7152, .0722)); }
float3 hue(float3 c, float s, float v){ float l = lum(c); return max(0, lerp(l.xxx, c, s)*v); }
float4 unp(uint c){ return float4(c&255, c>>8&255, c>>16&255, c>>24)/255.; }
float3 oct(uint e){ float2 f = float2(int2(e<<16, e)>>16)/32767.; float3 n = float3(f, 1-abs(f.x)-abs(f.y)); float t = saturate(-n.z); n.xy += float2(n.x >= 0 ? -t : t, n.y >= 0 ? -t : t); return normalize(n); }
void basis(float3 n, out float3 t, out float3 b){ float s = n.z >= 0 ? 1 : -1, a = -1/(s+n.z), c = n.x*n.y*a; t = float3(1+s*n.x*n.x*a, s*c, -s*n.x); b = float3(c, s+n.y*n.y*a, -n.y); }
float3 cosdir(float3 n){ float2 u = rnd2(); float r = sqrt(u.x), a = 2*PI*u.y; float3 t, b; basis(n, t, b); return normalize(t*r*cos(a)+b*r*sin(a)+n*sqrt(max(0, 1-u.x))); }
float hg(float c, float g){ return (1-g*g)/(4*PI*pow(max(1e-3, 1+g*g-2*g*c), 1.5)); }

// ---------------------------------------------------------------- sky, clouds
float3 air(float3 d){
	float up = d.y, mu = dot(d, Q.sunD), u = max(up, 0);
	float3 c = lerp(Q.hor, Q.zen, 1-exp(-u*Q.skyK));
	c += Q.glow*(pow(saturate(mu*.5+.5), Q.glowP)*exp(-u*Q.glowH)+.35*pow(saturate(mu), 40));
	c = lerp(c, Q.anti, sq(saturate(-mu*.5+.5))*exp(-u*3)*Q.antiA);
	if (up < 0) c = lerp(c, Q.gnd, sm(0, .25, -up));
	return c;
}
float3 stars(float3 d){
	if (Q.starA <= 0 || d.y < -.05) return 0; float3 c = 0;
	for (int l = 0; l < 3; l++){
		float s = 90+l*70; float3 id, q = d*s, r = voro3(q, id); float h = h31(int3(id)+l*77);
		if (h > .80+l*.03){ float m = pow(saturate((h-.8)/.2), 6)*2.2+.12; c += m*lerp(float3(1,.75,.55), float3(.65,.8,1), hf(h3(int3(id)+5)))*exp(-r.x*r.x*s*.35*(1.4-m*.3)); }
	}
	float3 ax = normalize(Q.milky); float b = exp(-sq(dot(d, ax)*3.2)), n = fbm(d*5+2, 5), k = fbm(d*9-4, 5);
	c += b*(.05+.22*sq(n))*lerp(float3(.55,.6,.9), float3(1,.82,.7), n)*(1-.8*sm(.45, .7, k)*exp(-sq(dot(d, ax)*8)));
	return c*Q.starA*sm(-.05, .25, d.y);
}
float3 aurora(float3 d){
	if (Q.aurA <= 0 || d.y < .03) return 0; float3 c = 0; float j = rnd();
	for (int k = 0; k < 28; k++){
		float t = (k+j)/28., y = 1+t*1.5; float2 p = d.xz/d.y*y*Q.aurS+Q.aurO; float w = fbm2(p*.35, 3)*4;
		float r = abs(sin(p.x*.9+w+.6*sin(p.y*.7))); float s = pow(saturate(1-r), 9)*(.35+.65*sm(.3, .7, vn2(p*1.3+3)))*(.55+.45*sin(p.y*17+w*4));
		c += s*exp(-t*3.2)*lerp(Q.aurC, Q.aurD, sm(.05, .8, t))*(1-exp(-t*14));
	}
	return c*Q.aurA/28*7*sm(.03, .2, d.y);
}
float3 disc(float3 d){ // sun or moon
	float c = dot(d, Q.sunD), r = Q.discR; if (c < cos(r)) return 0;
	if (Q.moon > 0){ float3 t, b; basis(Q.sunD, t, b); float2 q = float2(dot(d, t), dot(d, b))/sin(r); float z = sqrt(saturate(1-dot(q, q))); float m = fbm(float3(q*1.6, z)+4, 5); return Q.discC*(.35+.75*sm(.3, .62, m))*sm(1, .96, length(q)); }
	return Q.discC;
}
float4 CL(int l, int f){ return l == 0 ? (f == 0 ? Q.c0 : Q.c0b) : (f == 0 ? Q.c1 : Q.c1b); }
// cA: bottom, top, cover, size;  cB: density, detail, type (0 cumulus, 1 sea), stretch
float cden(float3 p, int l, bool fine){
	float4 a = CL(l, 0), b = CL(l, 1); float y = (p.y-a.x)/(a.y-a.x); if (y <= 0 || y >= 1) return 0;
	float3 q = p/a.w; q.x *= b.w;
	if (b.z > .5){ // sea of clouds: rolling surface
		float w = fbm(float3(q.xz*.32, 1.3), 3); float s = .28+.62*w*w*1.6+.34*(billow(q*float3(1,.8,1)+w, fine ? 5 : 3)-.5); float d = (s*a.z-y)*(a.y-a.x);
		return saturate(d/(12+.1*(a.y-a.x)))*b.x;
	}
	float n = fbm(q, fine ? 6 : 3)+(fine ? .22*(billow(q*2.7, 4)-.5) : 0); float g = fbm(float3(q.xz*.21, 4.4), 2);
	float edge = 1-a.z+.35*sq(y)+.28*sq(1-y)*sm(.25, 0, y)-.45*(g-.5); return sm(edge, edge+b.y, n)*b.x;
}
float ctau(float3 p, float3 d, int l, float j){ float4 a = CL(l, 0); float s = 0, dt = (a.y-a.x)*.07; float t = dt*j; for (int k = 0; k < 6; k++){ s += cden(p+d*(t+dt*.5), l, k < 2)*dt; t += dt; dt *= 1.7; } return s; }

struct Hit { bool ok; float t; uint inst, geo, prim; float2 bc; float3x4 o2w; };
bool thru(uint geo, uint prim, float2 bc, inout float3 tint);
Hit trace(float3 o, float3 d, float tmax){
	RayQuery<RAY_FLAG_NONE> q; RayDesc r; r.Origin = o; r.Direction = d; r.TMin = 0; r.TMax = tmax; q.TraceRayInline(tlas, RAY_FLAG_NONE, 255, r);
	while (q.Proceed()) if (q.CandidateType() == CANDIDATE_NON_OPAQUE_TRIANGLE){
		uint g = q.CandidateInstanceID()+q.CandidateGeometryIndex(); if (!(M[G[g].mat].flags&2)) { q.CommitNonOpaqueTriangleHit(); continue; }
		float3 t = 1; if (!thru(g, q.CandidatePrimitiveIndex(), q.CandidateTriangleBarycentrics(), t)) q.CommitNonOpaqueTriangleHit(); }
	Hit h; h.ok = q.CommittedStatus() == COMMITTED_TRIANGLE_HIT; h.t = tmax; h.inst = h.geo = h.prim = 0; h.bc = 0; h.o2w = 0;
	if (h.ok){ h.t = q.CommittedRayT(); h.inst = q.CommittedInstanceIndex(); h.geo = q.CommittedInstanceID()+q.CommittedGeometryIndex(); h.prim = q.CommittedPrimitiveIndex(); h.bc = q.CommittedTriangleBarycentrics(); h.o2w = q.CommittedObjectToWorld3x4(); }
	return h;
}
float3 shadow(float3 o, float3 d, float tmax){
	RayQuery<RAY_FLAG_ACCEPT_FIRST_HIT_AND_END_SEARCH> q; RayDesc r; r.Origin = o; r.Direction = d; r.TMin = 0; r.TMax = tmax; q.TraceRayInline(tlas, RAY_FLAG_NONE, 255, r); float3 t = 1;
	while (q.Proceed()) if (q.CandidateType() == CANDIDATE_NON_OPAQUE_TRIANGLE){ uint g = q.CandidateInstanceID()+q.CandidateGeometryIndex(); if (!thru(g, q.CandidatePrimitiveIndex(), q.CandidateTriangleBarycentrics(), t)) q.CommitNonOpaqueTriangleHit(); }
	return q.CommittedStatus() == COMMITTED_TRIANGLE_HIT ? 0 : t;
}
float3 cone(float3 d, float r){ if (r <= 0) return d; float2 u = rnd2(); float3 t, b; basis(d, t, b); float s = r*sqrt(u.x), a = 2*PI*u.y; return normalize(d+t*s*cos(a)+b*s*sin(a)); }
float fogTau(float3 o, float3 d, float t){ // exponential height fog, closed form
	if (Q.fogD <= 0) return 0; float k = d.y/Q.fogH, a = Q.fogD*exp(-max(-40, (o.y-Q.fogY)/Q.fogH)); return abs(k*t) < 1e-3 ? a*t : a*(1-exp(-clamp(k*t, -40, 40)))/k;
}
float cloudShade(float3 p){ float s = 1; for (int l = 0; l < 2; l++){ float4 a = CL(l, 0); if (CL(l, 1).x <= 0 || p.y > a.y || Q.sunD.y < .02) continue; float y = max(p.y, lerp(a.x, a.y, .15)); float3 q = p+Q.sunD*((y-p.y)/Q.sunD.y); s *= lerp(1, exp(-ctau(q, Q.sunD, l, .5)*1.2), Q.cshade); } return s; }
float3 sunAt(float3 p, bool vol){ // sunlight arriving at p, softened shadow
	if (Q.sunC.x+Q.sunC.y+Q.sunC.z <= 0) return 0; float3 d = cone(Q.sunD, Q.sunR), v = shadow(p, d, 1e5); if (v.x+v.y+v.z <= 0) return 0;
	return Q.sunC*v*exp(-fogTau(p, d, 1e5)*Q.fogSun)*(Q.cshade > 0 ? cloudShade(p) : 1);
}
// clouds along a ray: returns light in rgb, transmittance in a
float4 clouds(float3 o, float3 d, float tmax, bool quick){
	float3 L = 0; float T = 1;
	for (int l = 0; l < 2; l++){
		float4 a = CL(l, 0), b = CL(l, 1); if (b.x <= 0) continue; float t0 = 0, t1 = tmax;
		if (abs(d.y) < 1e-4){ if (o.y < a.x || o.y > a.y) continue; t1 = min(tmax, 6e4); } else { float u = (a.x-o.y)/d.y, w = (a.y-o.y)/d.y; t0 = max(0, min(u, w)); t1 = min(tmax, max(u, w)); }
		t1 = min(t1, Q.cfar); if (t1 <= t0) continue; int n = quick ? 14 : b.z > .5 ? 72 : 44; float j = rnd(), pick = -1, w0 = 0, tau = 0;
		// steps grow with distance, one step is chosen for the light by its weight
		float g = b.z > .5 && t0 < 50 ? 3 : 1, tp = t0;
		for (int k = 0; k < n; k++){ float f0 = pow(float(k)/n, g), f1 = pow(float(k+1)/n, g); float s = lerp(t0, t1, lerp(f0, f1, j)), dt = (t1-t0)*(f1-f0); float r = cden(o+d*s, l, !quick)*dt; if (r > 0){ float w = exp(-tau)*(1-exp(-r)); w0 += w; if (rnd()*w0 < w) pick = s; tau += r; if (tau > 9) break; } }
		if (pick < 0) continue; float3 p = o+d*pick; float mu = dot(d, Q.sunD), ts = ctau(p, Q.sunD, l, rnd());
		float ph = lerp(hg(mu, .75), hg(mu, -.2), .45)*4*PI; float3 sun = 0; float e = 1, q = 1; for (int m = 0; m < 3; m++){ sun += q*exp(-ts*e)*lerp(1, ph, e); e *= .32; q *= .5; }
		if (!quick && b.z > .5) sun *= shadow(p, cone(Q.sunD, .02), 2e4); float y = saturate((p.y-a.x)/(a.y-a.x));
		float3 amb = lerp(Q.cAmbLo, Q.cAmbHi, b.z > .5 ? sq(y) : y); float3 c = Q.cloudC*(Q.sunC*sun*.32+amb);
		float fa = exp(-pick*Q.cfade); c = lerp(air(normalize(float3(d.x, max(d.y, .01), d.z))), c, fa); L += T*w0*c; T *= 1-w0;
	}
	return float4(L, T);
}
float3 skyLook(float3 d){ float u = (atan2(d.x, d.z)/(2*PI)+.5)*SW-.5, v = (acos(clamp(d.y, -1, 1))/PI)*SH-.5; int x = int(floor(u)), y = int(floor(v)); float2 f = float2(u-x, v-y); uint x0 = (x+SW)%SW, x1 = (x+1)%SW, y0 = clamp(y, 0, int(SH)-1), y1 = clamp(y+1, 0, int(SH)-1);
	return lerp(lerp(SK[y0*SW+x0].rgb, SK[y0*SW+x1].rgb, f.x), lerp(SK[y1*SW+x0].rgb, SK[y1*SW+x1].rgb, f.x), f.y); }

// ---------------------------------------------------------------- materials
struct Surf { float3 a; float rough, metal, trans; float3 em; float spec; };
float4 texel(uint t, float2 uv, int o, float4 none){ // table at the start of TX: offset and size of colour, normal and mask per texture
	uint b = TX[t*6+o*2], n = TX[t*6+o*2+1]; if (n == 0) return none; uv = frac(uv)*n-.5; int2 i = int2(floor(uv)); float2 f = uv-i; int m = int(n)-1;
	#define PX(u_, v_) unp(TX[b+((i.y+v_+int(n))&m)*n+((i.x+u_+int(n))&m)])
	return lerp(lerp(PX(0,0), PX(1,0), f.x), lerp(PX(0,1), PX(1,1), f.x), f.y);
}
float3 lin(float3 c){ return pow(c, 2.2); }
bool thru(uint geo, uint prim, float2 bc, inout float3 tint){
	Geom g = G[geo]; Mat m = M[g.mat]; if (m.flags&1){ tint *= m.kind == 8 ? .92 : m.c.rgb; return true; }
	if (m.flags&2){ uint3 t = uint3(I[g.i0+prim*3], I[g.i0+prim*3+1], I[g.i0+prim*3+2]); float2 uv = V[g.v0+t.x].uv*(1-bc.x-bc.y)+V[g.v0+t.y].uv*bc.x+V[g.v0+t.z].uv*bc.y; return texel(m.tex, uv/m.k.y, 0, 1).a < m.scale; }
	return false;
}
float2 tilexy(float3 p, float3 n, float2 uv, float w){ return w > .5 ? uv : abs(n.y) > .6 ? p.xz : abs(n.x) > abs(n.z) ? p.zy : p.xy; }
// facade glyphs that mean nothing
float glyph(float2 q, float2 id){ float2 g = floor(q*float2(4, 5)); float h = h21(id*17+g+.5); float2 f = frac(q*float2(4, 5)); float e = sm(0, .18, min(min(f.x, 1-f.x), min(f.y, 1-f.y))+.12); return (h > .47 && g.x < 3 && g.y < 4.5 && all(q > 0)) ? e : 0; }

float pat(Mat m, float3 p, float3 n, float2 uv, float4 vc, uint seed, float dist, out Surf s){
	float3 A = m.a.rgb, B = m.b.rgb, C3 = m.c.rgb; float S = m.scale; float r1 = hf(seed), r2 = hf(pcg(seed+3)); s.rough = m.a.a; s.metal = m.b.a; s.trans = m.trans; s.em = 0; s.spec = m.spec; s.a = A; float h = 0;
	switch (m.kind){
	case 0: { float f = fbm(p*S+r1*50, 4); s.a = lerp(A, B, saturate((f-.5)*2.2+.5)*m.k.x)*vc.rgb; h = f*.02+vn(p*S*9)*.003; s.em = m.e.rgb*m.e.a; break; }
	case 1: { // masonry, k: width, height, variation, moss
		float2 q = uv+(float2(fbm(float3(uv*1.7, 1), 2), fbm(float3(uv*1.7, 7), 2))-.5)*.045; float row = floor(q.y/m.k.y); float x = q.x/m.k.x+hf(h3(int3(row, 5, seed)))*7; float c = floor(x);
		float j0 = (hf(h3(int3(c, row, 1)))-.5)*.5, j1 = (hf(h3(int3(c+1, row, 1)))-.5)*.5; if (x < c+j0){ c -= 1; j1 = j0; j0 = (hf(h3(int3(c, row, 1)))-.5)*.5; } else if (x > c+1+j1){ c += 1; j0 = j1; j1 = (hf(h3(int3(c+1, row, 1)))-.5)*.5; }
		float dx = min(x-c-j0, c+1+j1-x)*m.k.x, fy = q.y/m.k.y-row, dy = min(fy, 1-fy)*m.k.y, e = min(dx, dy)+(vn(float3(q*22, 2))-.5)*.012; float hb = hf(h3(int3(c, row, 9))), hc = hf(h3(int3(c, row, 13)));
		float f = fbm(float3(q*5, hb*20), 4), mo = sm(.004, .022, e); s.a = lerp(A, B, saturate(hb*m.k.z+(f-.5)*.7))*(.82+.3*hc)*(.75+.5*f); float3 mort = C3*(.8+.4*f); s.a = lerp(mort, s.a, mo);
		float ms = sm(.58, .75, fbm(float3(uv*.9, 3), 4)+m.k.w*.5-.25+.15*n.y)*step(.001, m.k.w); s.a = lerp(s.a, float3(.075,.11,.03)*(.6+f), ms*.85); s.a *= vc.rgb*lerp(1, .72+.5*fbm(float3(uv*.35, 8), 3), .8); h = mo*.03*(.7+.6*hc)+f*.018+ms*.012; s.rough = lerp(s.rough, .95, ms); break; }
	case 2: { // rock: layers, cracks, growth on ledges. k: layer size, layer strength, top threshold, top amount
		float w = fbm(p*S, 5), l = vn(float3(p.y/m.k.x+w*2.2, 1.5, r1*9)), f = fbm(p*S*6+w, 5); float cr = billow(p*S*2.3+w, 3); s.a = lerp(A, B, saturate(lerp(w, l, m.k.y)*1.5-.25+(f-.5)*.7)); s.a *= .62+.75*f; s.a *= lerp(.5, 1, sm(.98, .84, cr));
		float t = sm(m.k.z-.12, m.k.z+.12, n.y+(f-.5)*.55+(w-.5)*.3)*m.k.w; s.a = lerp(s.a, C3*(.65+.7*fbm(p*S*11, 3)), t); s.a *= vc.rgb; s.rough = lerp(s.rough, m.c.a, t); h = (w*.5+f*.16-sm(.84, 1, cr)*.12+l*m.k.y*.12)*m.k.x*(1-t*.65); break; }
	case 3: { // wood: uv.x along the grain. k: plank width, gap
		float pw = max(m.k.x, .01), i = floor(uv.y/pw), hb = hf(h3(int3(i, seed&1023, 3))); float2 q = float2(uv.x+hb*13, uv.y); float g = fbm(float3(q.x*1.6, q.y*38, hb*9), 4), kn = sm(.16, .02, length(float2(frac(q.x*.7+hb)-.5, (frac(uv.y/pw)-.5)*pw*1.6)))*step(.55, hb);
		s.a = lerp(A, B, saturate((g-.5)*1.6+.5))*(.72+.5*hb)*(1-.55*kn)*vc.rgb; float gp = min(frac(uv.y/pw), 1-frac(uv.y/pw))*pw, ga = m.k.y > 0 ? sm(0, m.k.y, gp) : 1; s.a *= lerp(.22, 1, ga); s.a = lerp(s.a, C3*(.6+.8*g), m.k.z*sm(.35, .8, fbm(p*1.3, 4))); h = g*.004+ga*.008+hb*.003; break; }
	case 4: { float f = fbm(p*S, 5), st = fbm(float3(p.x*S*3, p.y*S*.35, p.z*S*3), 4); s.a = lerp(A, B, sm(.42, .8, st)*m.k.x)*(.86+.28*f)*vc.rgb; float pch = sm(m.k.y, m.k.y-.03, fbm(p*S*.8+31, 4))*step(.01, m.k.y); s.a = lerp(s.a, C3*(.7+.6*f), pch); h = f*.016+vn(p*24)*.0035-pch*.012; break; }
	case 5: { // roof tiles: uv.x along the ridge, uv.y down the slope. k: width, height, moss, round
		float2 q = uv+(float2(fbm2(uv*.8, 2), fbm2(uv*.8+9, 2))-.5)*.05; float row = floor(q.y/m.k.y), x = q.x/m.k.x+.5*(row-2*floor(row/2))+.1*(hf(h3(int3(row, 3, 3)))-.5), c = floor(x), fx = x-c-.5, fy = q.y/m.k.y-row; float cut = 1-m.k.w*(.32*(1-sqrt(saturate(1-4*fx*fx)))); bool up = fy > cut; if (up){ row += 1; x = q.x/m.k.x+.5*(row-2*floor(row/2))+.1*(hf(h3(int3(row, 3, 3)))-.5); c = floor(x); fx = x-c-.5; fy -= 1; }
		float hb = hf(h3(int3(c, row, seed&255))), hc = hf(h3(int3(c, row, 77))); float f = fbm(float3(uv*4, hb*7), 3); s.a = lerp(A, B, saturate(hb+(f-.5)*.6))*(.7+.5*hc)*(up ? .8 : 1); float ms = sm(.5, .78, fbm2(uv*.7+r1*30, 4)+m.k.z-.4)*step(.001, m.k.z); s.a = lerp(s.a, C3*(.6+.8*f), ms*.8)*vc.rgb;
		h = (fy+(up ? 0 : 0))*.028+hc*.006-sm(.44, .5, abs(fx))*.02*(up ? 0 : 1)+f*.004+ms*.008; s.a *= 1-.55*sm(.42, .5, abs(fx)); break; }
	case 6: { // ground: vertex colour r grass, g path, b wet, a extra. colours a grass, b earth, c rock, e extra. k: rock from slope, pebble, patch size
		float f = fbm(p*S, 5), g = fbm(p*S*7, 4), big = fbm(p*m.k.z+3, 4); float gr = saturate(sm(.35, .65, vc.r+(f-.5)*.7)), pa = sm(.35, .62, vc.g+(f-.5)*.5), ro = sm(m.k.x+.1, m.k.x-.1, n.y+(g-.5)*.2+(f-.5)*.25), ex = sm(.35, .65, vc.a+(f-.5)*.5);
		float2 id; float3 v = voro(p.xz*(11+9*step(.5, vn(p*.9))), 1, id); float pr = h21(id+.5); float peb = sm(.32, .12, v.x*(.7+pr))*step(.62, pr); float3 dirt = B*(.62+.76*g)*lerp(1, .8+.5*frac(pr*7), peb); float l = vn(float3(p.y*1.3+f*3, 0, 0)), l2 = billow(p*S*2+f, 3); float3 rock = C3*(.5+.65*g+.35*l)*lerp(.55, 1, sm(.99, .86, l2)); float3 gras = A*(.55+.55*g+.45*big)*lerp(float3(1.12,.98,.7), float3(.86,1.05,1), big);
		s.a = lerp(dirt, gras, gr*(1-pa)); s.a = lerp(s.a, rock, ro); s.a = lerp(s.a, m.e.rgb*(.75+.4*g), ex*sm(.35, .6, n.y+.1)); h = lerp(g*.05+peb*.02*m.k.y, f*.35+g*.1+l*.12-sm(.86, 1, l2)*.12, ro)+(gr*(1-pa))*g*.05; s.a *= lerp(1, .45, vc.b); s.rough = lerp(s.rough, .25, vc.b*sm(.3, .7, 1-g)); s.rough = lerp(s.rough, m.e.a, ex); break; }
	case 7: { float v = hf(pcg(seed*7+uint(vc.a*255)*131)); s.a = lerp(A, B, v)*vc.rgb*(.8+.4*r1); s.a = lerp(s.a, C3*vc.rgb, step(1-m.k.x, hf(pcg(seed*3+uint(vc.a*255)*37+9)))); break; } // leaf
	case 8: s.a = A; break;
	case 9: { float f = fbm(p*S, 5), g = fbm(p*S*8, 3); float b = sm(.35, .75, fbm(float3(p.x*S*.7, p.y*S*2.4, p.z*S*.7)+5, 4)); s.a = lerp(A, B, b*m.k.x*saturate(1.35-n.y)); s.a = lerp(s.a, C3, sm(.62, .72, f)*m.k.y); s.a *= vc.rgb; h = f*.3*m.k.z+g*.03; s.rough = lerp(s.rough, .18, b*m.k.x*saturate(1.2-n.y)); break; }
	case 10: { float st = m.k.x > 0 ? step(.5, frac(uv.x/m.k.x)) : 0; float w = .5+.25*(sin(uv.x*m.k.y)+sin(uv.y*m.k.y)); float f = fbm(float3(uv*2.2, r1*9), 4); s.a = lerp(A, B, st)*(.8+.35*f)*vc.rgb; if (m.k.z > 0){ float2 q = frac(uv/m.k.z)-.5; float o = abs(abs(q.x)+abs(q.y)-.34); s.a = lerp(s.a, C3, sm(.05, .03, o)+sm(.12, .1, length(q))); } h = w*.0016+f*.006; break; }
	case 11: { // cobbles. k: size, variation, moss
		float2 q = tilexy(p, n, uv, m.k.w)/m.k.x+(fbm2(p.xz*1.3, 2)-.5)*.5, id; float3 v = voro(q, .75, id); float e = v.y-v.x, hb = h21(id+.5), f = fbm(p*9, 3); float st = sm(.03, .16, e); s.a = lerp(C3, lerp(A, B, saturate(hb*m.k.y+(f-.5)*.4))*(.7+.55*f), st)*vc.rgb; float ms = sm(.5, .7, fbm(p*.55+5, 4)+m.k.z-.35)*step(.001, m.k.z); s.a = lerp(s.a, float3(.06,.09,.025)*(.7+f), ms*(1-.6*st)); h = (st*.6+.4*sqrt(saturate(e)))*.05*m.k.x*5*(.7+.5*hb)+f*.006; s.rough = lerp(.95, s.rough, st); break; }
	case 12: { // facade: k window width, floor height, share lit, frame.  e lamp colour
		float2 q = uv/m.k.xy, id = floor(q), f = q-id; float hb = h21(id+seed%977+.5), hc = h21(id*3+seed%311+.5); float fr = m.k.w; float2 wd = f*m.k.xy; bool win = abs(n.y) < .5 && f.x > fr && f.x < 1-fr && f.y > .24 && f.y < .88;
		float mull = abs(f.x-.5)*m.k.x < .025 || abs(f.y-.72)*m.k.y < .02 ? 1 : 0; s.a = lerp(A, C3, saturate(fbm(p*.7, 4)*1.6-.6)*.5)*(.85+.3*fbm(p*6, 3))*vc.rgb; h = win ? (mull > 0 ? .02 : -.03) : .05;
		if (win && mull < .5){ s.a = B; s.rough = .06; s.spec = 1.6; float lit = step(1-m.k.z, hb); float cur = sm(.0, .02, f.y-.88+.64*hc*hc); s.em = m.e.rgb*m.e.a*lit*(.35+.65*hc)*lerp(1, .5, cur)*lerp(float3(1,1,1), float3(1,.72,.5), hc*.7); s.a = lerp(s.a, float3(.4,.36,.3), cur*.5); } break; }
	case 13: { float w = fbm(p*S, 5); float3 id, v = voro3(p*S*2.6+w*1.5, id); float e = v.y-v.x, f = fbm(p*S*9, 4); float ho = sm(.3, .75, vc.r+(w-.5)*.8); float c = sm(.02+.32*ho, .0, e)+sm(.72, .95, ho+(f-.5)*.35); s.a = lerp(A, B, f); s.em = m.e.rgb*m.e.a*c*(.35+f)*ho; h = sm(0, .3, e)*.14+f*.04; s.rough = .75; break; }
	case 14: { // materials of the game. k: metal, tile, wear, smoothness factor; vertex colour r shade, g wear, a glow
		float2 q = uv/m.k.y; float4 t = 1, g = float4(0,1,.5,.5); if (m.tex < 9999){ t = texel(m.tex, q, 0, 1); g = texel(m.tex, q, 2, float4(0,1,.5,.5)); } s.a = A*lin(t.rgb)*lerp(.6, 1, g.g); s.a = lerp(s.a, B, vc.g*m.k.z*.7); s.rough = clamp(1-g.a*m.k.w, .05, 1); s.metal = max(m.k.x, m.k.x > 0 ? 0 : g.r); s.em = m.e.rgb*m.e.a; if (m.pad&1) s.em *= vc.a; s.a *= lerp(1, vc.r, .3); break; }
	case 25: { // windows of the game's houses. k: share lit, cell width, cell height
		float2 c = floor(tilexy(p, n, uv, 0)/m.k.yz); float hb = h21(c+seed%911+.5), hc = h21(c*3+seed%313+.5); s.a = A*.5; s.rough = .05; s.spec = 1.7; s.em = m.e.rgb*m.e.a*step(1-m.k.x, hb)*(.25+.75*hc)*lerp(float3(1,1,1), float3(1,.7,.45), hc); break; }
	case 15: { // glazed tiles with a star. k: tile size
		float2 q = uv/m.k.x, id = floor(q); q = (q-id-.5)*2; float a = atan2(q.y, q.x), r = length(q); float2 u = abs(q); float s1 = max(u.x, u.y), s2 = (u.x+u.y)*.7071; float star = min(s1, s2), hb = h21(id+.5); float3 c = star < .5 ? A : max(s1, s2) < .72 ? C3 : B; c = star > .47 && star < .53 ? C3 : c; c = r < .2 ? C3 : c; float g = min(1-u.x, 1-u.y); s.a = lerp(c*(.7+.5*hb), .35*float3(.8,.74,.62), sm(.03, .01, g))*(.75+.4*fbm(p*2, 3))*vc.rgb; h = sm(0, .05, g)*.004+hb*.002; s.rough = lerp(s.rough, .6, sm(.4, .8, fbm(p*3+4, 4))); break; }
	case 16: { // sign. uv 0..1 across, k: columns, rows, border, style
		float2 g = float2(m.k.x, m.k.y); float2 q = uv*g, id = floor(q); float2 f = (q-id-.12)/.76; float on = all(f > 0) && all(f < 1) ? glyph(f, id+seed%513) : 0; float2 b = min(uv, 1-uv)*g; float bo = min(b.x, b.y); float fr = sm(.02, .05, bo)*sm(m.k.z+.05, m.k.z, bo)*step(.001, m.k.z); float bar = m.k.w > .5 ? sm(.4, .6, sin(uv.y*6.28*3+uv.x*4+r1*6)*.5+.5)*.35 : 0;
		s.a = B; s.em = m.e.rgb*m.e.a*(on+bar*(1-on)*.5)+C3*m.e.a*fr+B*m.e.a*.12; s.rough = .3; break; }
	case 17: case 19: s.a = A; h = fbm(p*S, 4)*m.k.x; break;
	case 18: { float w = fbm(p*.35, 4), f = fbm(p*S*3, 3); float2 dirw = float2(cos(m.k.y), sin(m.k.y)); float rp = sin(dot(p.xz, dirw)*m.k.x+w*14+vn(p*.8)*3); s.a = lerp(A, B, saturate(w*1.4-.2))*(.86+.22*f)*vc.rgb; s.a *= .95+.07*rp; h = rp*.012*m.k.z+f*.01+vn(p*120)*.0015; float ro = sm(m.k.w+.08, m.k.w-.08, n.y+(f-.5)*.2); s.a = lerp(s.a, C3*(.6+.7*f)*(.75+.5*vn(float3(p.y*2.2+w*3, 0, 0))), ro); h += ro*(f*.2); break; }
	case 20: { float f = fbm(p*S, 5), g = fbm(p*S*5+3, 3); float w = sm(.45, .62, f+(vc.a-.5)*.3)*m.k.x; s.a = lerp(A*(.8+.4*g), B, w)*vc.rgb; s.metal = lerp(1, .1, w); s.rough = lerp(s.rough, .85, w)+(g-.5)*.12; h = f*.006+w*.006+(m.k.y > 0 ? sm(.2, 1, vn(p*m.k.y))*.012 : 0); break; }
	case 22: { s.a = A*(.9+.2*fbm(p*30, 2))*vc.rgb; h = vn(p*300)*.0003; break; }
	case 23: { float f = fbm(float3(uv.x*46, uv.y*2.6, r1*9), 3), ly = frac(uv.y/.42+(vn2(float2(uv.x*2.2, 1))-.5)*.35); s.a = lerp(A, B, f)*(.55+.55*ly)*vc.rgb*(.8+.4*fbm2(uv*.6, 3)); h = f*.03+ly*.05; break; }
	case 24: { float f = fbm(p*S, 4); float gl = m.k.x*sm(.35, .75, fbm(p*S*1.7+9, 4)); s.a = lerp(A, B, f)*vc.rgb; s.em = m.e.rgb*m.e.a*(.3+gl)*vc.a; h = f*.02; break; } // things that glow from inside
	}
	return h;
}

struct Point { float3 p, ng, n; Surf s; uint mat; bool front, li; };
Point fetch(Hit h, float3 o, float3 d, float dist){
	Point r; Geom g = G[h.geo]; Mat m = M[g.mat]; r.mat = g.mat; r.li = g.flags&1; uint3 t = uint3(I[g.i0+h.prim*3], I[g.i0+h.prim*3+1], I[g.i0+h.prim*3+2]); Vtx a = V[g.v0+t.x], b = V[g.v0+t.y], c = V[g.v0+t.z]; float3 w = float3(1-h.bc.x-h.bc.y, h.bc.x, h.bc.y);
	float3 po = a.p*w.x+b.p*w.y+c.p*w.z; float3x3 R = (float3x3)h.o2w; r.p = mul(R, po)+float3(h.o2w[0][3], h.o2w[1][3], h.o2w[2][3]); float3 e1 = mul(R, b.p-a.p), e2 = mul(R, c.p-a.p); float3 cr = cross(e1, e2); float3 ng = normalize(cr); float sc = length(R[1]);
	float3 no = normalize(oct(a.n)*w.x+oct(b.n)*w.y+oct(c.n)*w.z); float3 n = normalize(mul(R, no)); if (dot(ng, n) < 0) ng = -ng; r.front = dot(ng, d) < 0; if (!r.front){ ng = -ng; n = -n; } if (dot(n, d) > -.02) n = normalize(n-d*(dot(n, d)+.03)); r.ng = ng; r.n = n; if (dot(mul(R, no), n) < 0) no = -no;
	float2 uv = a.uv*w.x+b.uv*w.y+c.uv*w.z; float4 vc = unp(a.c)*w.x+unp(b.c)*w.y+unp(c.c)*w.z; uint ic = IC[h.inst]; uint seed = pcg(h.inst*31+7); float4 it = unp(ic); if (m.kind != 14) vc.rgb *= m.kind == 6 || m.kind == 13 ? 1 : it.rgb*2; if (m.kind == 7) vc.a = c.n%251/255.;
	float3 q = po*sc+(h.inst > 0 && (m.kind == 2 || m.kind == 0 || m.kind == 9) ? hf(seed)*37 : 0); if (m.kind == 6 || m.kind == 18 || m.kind == 13) q = r.p;
	float h0 = pat(m, q, no, uv, vc, seed, dist, r.s); if (m.kind == 14) r.s.a *= it.rgb*2;
	if (m.kind == 14){ if (m.tex < 9999 && m.bump > 0){ // tangent space from the triangle
		float2 u1 = b.uv-a.uv, u2 = c.uv-a.uv; float dt = u1.x*u2.y-u2.x*u1.y; if (abs(dt) > 1e-12){ float3 T = normalize((e1*u2.y-e2*u1.y)/dt); float3 Bt = normalize((e2*u1.x-e1*u2.x)/dt); float3 x = texel(m.tex, uv/m.k.y, 1, float4(.5,.5,1,1)).xyz*2-1; r.n = normalize(n*max(x.z, .3)+(T*x.x+Bt*x.y)*m.bump); if (dot(r.n, d) > -.02) r.n = normalize(r.n-d*(dot(r.n, d)+.03)); } } }
	else if (m.bump > 0 && m.kind != 8 && m.kind != 7 && m.kind != 16 && m.kind != 25){
		float ep = clamp(dist*Q.pix*1.2, .0015, 8); float3 T, B; basis(n, T, B); float3x3 iR = transpose(R); float3 To = mul(iR, T)/sc, Bo = mul(iR, B)/sc; Surf x; float2 du = 0, dv = 0; // uv gradient on the triangle
		float3 gu, gv; float dd = dot(cr, cr); float3 nn = cr/max(dd, 1e-20); float3 p1 = cross(e2, nn), p2 = cross(nn, e1); gu = p1*(b.uv.x-a.uv.x)+p2*(c.uv.x-a.uv.x); gv = p1*(b.uv.y-a.uv.y)+p2*(c.uv.y-a.uv.y); du = float2(dot(T, gu), dot(T, gv)); dv = float2(dot(B, gu), dot(B, gv));
		if (m.kind == 6 || m.kind == 18 || m.kind == 13){ To = T; Bo = B; }
		float ha = pat(m, q+To*ep, no, uv+du*ep, vc, seed, dist, x), hb = pat(m, q+Bo*ep, no, uv+dv*ep, vc, seed, dist, x); float2 gr = float2(ha-h0, hb-h0)/ep*m.bump; float gl = length(gr); gr *= min(1, 1.6/max(gl, 1e-5)); r.n = normalize(n-T*gr.x-B*gr.y); if (dot(r.n, d) > -.02) r.n = normalize(r.n-d*(dot(r.n, d)+.03)); if (dot(r.n, ng) < .02) r.n = normalize(r.n+ng*(.03-dot(r.n, ng)));
	}
	return r;
}
float waveH(float2 p){ float s = 0, a = 1; float2 d = Q.waveD.xy; p /= Q.waveS; for (int k = 0; k < 6; k++){ float2 q = p+d*k*3.1; float x = dot(q, d)+.7*vn2(q*.9+k); s += a*(.6*(1-abs(sin(x*2)))+.8*vn2(q*1.7+k*7)); p = p*1.83+3; float c = cos(1.1+k), z = sin(1.1+k); d = lerp(float2(d.x*c-d.y*z, d.x*z+d.y*c), Q.waveD.xy, .45); a *= .52; } return s; }
float3 waveN(float3 p, float dist){ float e = clamp(dist*Q.pix, .01, 1.5); float h = waveH(p.xz); float2 g = float2(waveH(p.xz+float2(e, 0))-h, waveH(p.xz+float2(0, e))-h)/e*Q.waveA; return normalize(float3(-g.x, 1, -g.y)); }
float caustic(float3 p){ float2 q = p.xz*Q.causS+p.y*.3, id; float w = 0; for (int k = 0; k < 2; k++){ float2 u = q*(1+k*.7)+k*3+float2(fbm2(q*.6, 3), fbm2(q*.6+8, 3))*1.6; float3 v = voro(u, 1, id); w += pow(saturate(1-(v.y-v.x)*1.25), 5); } return 1+Q.caus*(w*1.7-.65); }

// ---------------------------------------------------------------- reflection
float3 ggxHalf(float3 n, float a){ float2 u = rnd2(); float c = sqrt((1-u.x)/(1+(a*a-1)*u.x)), s = sqrt(max(0, 1-c*c)), f = 2*PI*u.y; float3 t, b; basis(n, t, b); return normalize(t*s*cos(f)+b*s*sin(f)+n*c); }
float ggxD(float nh, float a){ float d = nh*nh*(a*a-1)+1; return a*a/(PI*d*d); }
float smithV(float nl, float nv, float a){ float k = a*.5; return .25/((nl*(1-k)+k)*(nv*(1-k)+k)); }
float3 brdf(Point p, float3 v, float3 l, float3 F0){ // times cosine
	float nl = dot(p.n, l), nv = max(dot(p.n, v), 1e-3); float3 dif = p.s.a*(1-p.s.metal)/PI; if (nl <= 0) return p.s.trans > 0 ? dif*p.s.trans*-nl : 0; if (dot(p.ng, l) <= 0 && p.s.trans <= 0) return 0;
	float a = max(sq(p.s.rough), .02); float3 h = normalize(v+l); float nh = saturate(dot(p.n, h)), vh = saturate(dot(v, h)); float3 F = F0+(1-F0)*pow(1-vh, 5)*(1-.7*p.s.rough); return (dif*(1-p.s.trans)*(1-F)+F*ggxD(nh, a)*smithV(nl, nv, a))*nl;
}
float3 lamps(Point p, float3 v, float3 F0, bool vol, float3 vd, float g){ // one lamp triangle out of eight, chosen by its share
	if (Q.nLight < 1) return 0; uint n = uint(Q.nLight); float ws = 0, pw = 0; float3 bl = 0, bo = 0; float bd = 0; const int K = 8;
	for (int k = 0; k < K; k++){ uint i = min(uint(rnd()*n), n-1); if (rnd() > LI[i].prob) i = LI[i].alias_; Light L = LI[i]; float2 u = rnd2(); if (u.x+u.y > 1) u = 1-u; float3 x = L.p+L.e1*u.x+L.e2*u.y-p.p; float d2 = max(dot(x, x), .01), dl = sqrt(d2); x /= dl; float cl = abs(dot(normalize(cross(L.e1, L.e2)), x)); float3 f = vol ? hg(dot(vd, x), g).xxx : brdf(p, v, x, F0); f *= L.em*cl/d2*L.area/L.pick; float w = lum(f); ws += w; if (w > 0 && rnd()*ws < w){ bl = f; bo = x; bd = dl; pw = w; } }
	if (pw <= 0) return 0; float3 o = vol ? p.p : p.p+(dot(bo, p.ng) >= 0 ? p.ng : -p.ng)*max(1e-3, 3e-5*length(p.p-Q.camP)); return bl*(ws/(K*pw))*shadow(o, bo, bd*.998-.004)*exp(-fogTau(o, bo, bd));
}

float3 path(float3 o, float3 d, uint px, bool first){
	float3 L = 0, T = 1; bool spec = true, inW = o.y < Q.watY && Q.watOn > .5; float dist = 0; uint nb = uint(Q.bounces); int free_ = 14; float cl = 1e9;
	for (uint b = 0; b < nb; ){
		Hit h = trace(o, d, 1e5); float t = h.t;
		// fog: a real scattering event with the right probability
		if (!inW && Q.fogD > 0 && free_ > 0){
			float a = Q.fogD*exp(-max(-40, (o.y-Q.fogY)/Q.fogH)), k = d.y/Q.fogH, u = -log(max(1e-9, 1-rnd())), s; if (abs(k) < 1e-5) s = u/a; else { float x = 1-u*k/a; s = x > 0 ? -log(x)/k : 1e9; }
			if (s < min(t, Q.fogFar)){ free_--; float3 p = o+d*s; float nz = Q.fogN > 0 ? sm(.5-.5*Q.fogN, .5+.28*Q.fogN, fbm(p*float3(1, 2, 1)/Q.fogS+3, 4)) : 1;
				if (rnd() > nz){ o = p; dist += s; continue; } // nothing here after all
				if (spec){ float4 c = b == 0 ? clouds(o, d, s, false) : float4(0,0,0,1); L += T*c.rgb; T *= c.a; }
				T *= Q.fogC; Point q = (Point)0; q.p = p; float3 e = sunAt(p, true)*hg(dot(d, Q.sunD), Q.fogG)+lamps(q, -d, 0, true, d, .3); L += min(T*e, cl); o = p; dist += s; float g = Q.fogG*.6, x = rnd(), c = abs(g) < .01 ? 1-2*x : (1+g*g-sq((1-g*g)/(1-g+2*g*x)))/(2*g), f = 2*PI*rnd(), z = sqrt(max(0, 1-c*c)); float3 tt, bb; basis(d, tt, bb); d = normalize(tt*z*cos(f)+bb*z*sin(f)+d*c); spec = false; cl = Q.clampV; b++; if (b > 1 && rnd() > .8) return L; else if (b > 1) T /= .8; continue; }
		}
		if (spec && !inW){ float4 c = clouds(o, d, h.ok ? t : 1e5, b > 0); L += T*c.rgb; T *= c.a; if (T.x+T.y+T.z < .003) return L; }
		if (inW){ float3 x = exp(-Q.watA*t); L += min(T*(1-x)*Q.watS, cl); T *= x; }
		if (!h.ok){ if (inW) return L; if (spec) L += T*(air(d)+(stars(d)+aurora(d)+disc(d))); else L += min(T*skyLook(d), cl); return L; }
		dist += t; Point p = fetch(h, o, d, dist); Mat m = M[p.mat]; float eps = max(1e-3, 4e-5*dist);
		if (first && b == 0){ aux[px*2] += float4(m.kind == 8 ? float3(.3,.3,.3) : p.s.a, t); aux[px*2+1] += float4(p.n, 1); }
		if (m.kind == 8){ // water surface
			float3 n = waveN(p.p, dist); if (dot(n, d) > 0) n = -n; bool top = d.y < 0; float eta = inW ? 1.33 : 1/1.33; float c = -dot(d, n); if (c < .02){ n = normalize(n-d*(dot(n, d)+.05)); c = -dot(d, n); } float s2 = eta*eta*(1-c*c); float F = s2 > 1 ? 1 : .02+.98*pow(1-(inW ? sqrt(1-s2) : c), 5);
			float fo = unp(V[G[h.geo].v0+I[G[h.geo].i0+h.prim*3]].c).a; { uint3 tv = uint3(I[G[h.geo].i0+h.prim*3], I[G[h.geo].i0+h.prim*3+1], I[G[h.geo].i0+h.prim*3+2]); fo = unp(V[G[h.geo].v0+tv.x].c).a*(1-h.bc.x-h.bc.y)+unp(V[G[h.geo].v0+tv.y].c).a*h.bc.x+unp(V[G[h.geo].v0+tv.z].c).a*h.bc.y; }
			if (fo > 0 && !inW){ float2 id; float2 q = p.p.xz*m.k.x+fbm2(p.p.xz*m.k.x*.7, 3)*2; float3 v = voro(q, 1, id), v2 = voro(q*2.7, 1, id); float f = sm(.95-fo*.95, 1.15-fo*.6, .62*(1-v.y+v.x)+.38*(1-v2.y+v2.x)+.25*(fbm2(p.p.xz*.9, 3)-.5)); if (rnd() < f*m.k.y){ p.s.a = .82; p.n = normalize(n+float3(0, .6, 0)); p.s.trans = 0; p.s.rough = .8; o = p.p+float3(0, eps, 0); L += min(T*sunAt(o, false)*brdf(p, -d, Q.sunD, .02), cl); T *= p.s.a; d = cosdir(p.n); spec = false; b++; continue; } }
			if (rnd() < F){ if (!inW && Q.sunR > 0){} d = reflect(d, n); if (!inW && d.y < .01) d = normalize(float3(d.x, .02, d.z)); o = p.p+float3(0, inW ? -eps : eps, 0); }
			else { d = normalize(eta*d+(eta*c-sqrt(max(0, 1-s2)))*n); o = p.p+float3(0, inW ? eps : -eps, 0); inW = !inW; T *= inW ? 1 : 1; }
			if (free_-- <= 0) return L; if (spec == false) cl = min(cl, Q.clampV); continue;
		}
		if (m.kind == 17){ float c = abs(dot(d, p.n)), F = saturate(.04+.96*pow(1-c, 5))*m.spec; if (free_-- <= 0) return L; if (rnd() < min(F*1.6, .95)){ d = reflect(d, p.n); o = p.p+p.ng*eps; } else { o = p.p-p.ng*eps; T *= m.c.rgb; } continue; }
		if (m.kind == 19){ // clear stone or ice with depth colour
			if (free_-- <= 0) return L; bool in_ = !p.front; float eta = in_ ? 1.31 : 1/1.31; if (in_) T *= exp(-m.b.rgb*t*m.k.y); float3 n = p.n; float c = -dot(d, n), s2 = eta*eta*(1-c*c), F = s2 > 1 ? 1 : .02+.98*pow(1-(in_ ? sqrt(1-s2) : c), 5);
			if (!in_ && rnd() < m.k.z) { p.s.a = m.a.rgb; p.s.rough = .5; p.s.spec = .5; p.s.trans = .35; } else { if (rnd() < F){ d = reflect(d, n); o = p.p+p.ng*eps; } else { d = normalize(eta*d+(eta*c-sqrt(max(0, 1-s2)))*n); d = normalize(d+m.k.w*(cosdir(d)-d)); o = p.p-p.ng*eps; T *= m.c.rgb; } continue; } }
		if (lum(p.s.em) > 0 && (spec || !p.li)) L += min(T*p.s.em, spec ? 1e9 : cl);
		float3 v = -d, F0 = lerp((.04*p.s.spec).xxx, p.s.a, p.s.metal); float3 op = p.p+p.ng*eps;
		// sun
		{ float3 lo = dot(Q.sunD, p.ng) >= 0 ? op : p.p-p.ng*eps; float3 f = brdf(p, v, Q.sunD, F0); if (lum(f) > 0){ float3 s = sunAt(lo, false); if (Q.watOn > .5 && p.p.y < Q.watY) s *= exp(-Q.watA*(Q.watY-p.p.y)/max(.3, Q.sunD.y))*(Q.caus > 0 ? caustic(p.p) : 1); L += min(T*f*s, cl); } }
		L += min(T*lamps(p, v, F0, false, d, 0), cl);
		// next direction
		float3 F = F0+(1-F0)*pow(1-saturate(dot(p.n, v)), 5)*(1-.7*p.s.rough); float ps = p.s.metal > .5 ? .95 : clamp(lum(F)/(lum(F)+lum(p.s.a)*(1-p.s.metal)+1e-4), .04, .9); if (p.s.spec <= 0) ps = 0;
		if (rnd() < ps){ float a = max(sq(p.s.rough), .0004); float3 hv = ggxHalf(p.n, a); float vh = dot(v, hv); if (vh <= 0) return L; float3 l = reflect(-v, hv); float nl = dot(p.n, l); if (nl <= 0 || dot(l, p.ng) <= 0) return L; float nv = max(dot(p.n, v), 1e-3), nh = saturate(dot(p.n, hv)); float3 Fh = F0+(1-F0)*pow(1-vh, 5)*(1-.7*p.s.rough); T *= Fh*min(smithV(nl, nv, max(a, .02))*4*nl*vh/max(nh, 1e-3), 4)/ps; d = l; o = op; spec = p.s.rough < .28; if (!spec) cl = Q.clampV; }
		else { T *= p.s.a*(1-p.s.metal)/(1-ps); if (p.s.trans > 0 && rnd() < p.s.trans){ d = cosdir(-p.n); o = p.p-p.ng*eps; } else { d = cosdir(p.n); if (dot(d, p.ng) < 0) d = reflect(d, p.ng); o = op; } spec = false; cl = Q.clampV; }
		b++; if (b > 2){ float q = clamp(max(T.x, max(T.y, T.z)), .05, .95); if (rnd() > q) return L; T /= q; }
	}
	return L;
}

[numthreads(8, 8, 1)] void main(uint3 id : SV_DispatchThreadID){
	uint2 x = id.xy+uint2(pc.x0, pc.y0); if (x.x >= pc.x1 || x.y >= pc.y1) return;
	if (pc.mode == 1){ // sky as light source
		if (x.x >= SW || x.y >= SH) return; rs = pcg(x.x+x.y*SW+pc.pass*7919); float u = ((x.x+rnd())/SW-.5)*2*PI, w = (x.y+rnd())/SH*PI; float3 d = float3(sin(w)*sin(u), cos(w), sin(w)*cos(u)); float4 c = clouds(float3(Q.camP.x, max(Q.camP.y, 1), Q.camP.z), d, 1e5, true); float3 s = air(d)+min(stars(d), 1)+aurora(d);
		s = c.rgb+s*c.a; if (d.y < 0) s = lerp(s, Q.gnd, sm(0, .08, -d.y)); SK[x.y*SW+x.x] = lerp(SK[x.y*SW+x.x], float4(s, 1), 1./(pc.pass+1)); return; }
	if (x.x >= pc.w) return; uint px = x.y*pc.w+x.x; rs = pcg(px+pcg(pc.pass*9781+pc.seed)); float3 s = 0;
	for (uint k = 0; k < pc.spp; k++){
		float2 j = rnd2(); float2 u = float2(x)+.5; { float2 r = sqrt(-2*log(max(1e-6, j.x)))*float2(cos(6.2832*j.y), sin(6.2832*j.y))*.42; u += clamp(r, -1.4, 1.4); }
		u = u/float2(pc.w, pc.h)*2-1; float3 d = normalize(Q.camF+Q.camR*(u.x*Q.tanH*Q.asp)+Q.camU*((-u.y+Q.shift)*Q.tanH)), o = Q.camP;
		if (Q.lens > 0){ float2 r = rnd2(); float a = 6.2832*r.y, q = sqrt(r.x)*Q.lens; float3 f = o+d*(Q.focus/dot(d, Q.camF)); o += Q.camR*q*cos(a)+Q.camU*q*sin(a); d = normalize(f-o); }
		float3 c = path(o, d, px, true); if (any(isnan(c)) || any(isinf(c))) c = 0; s += min(c, Q.maxV);
	}
	acc[px] += float4(s, pc.spp);
}
