// One shader for all effects. _Mode selects the pattern, blending is premultiplied: colour adds, alpha covers.
Shader "Nexus/Fx"
{
    Properties
    {
        [HDR] _ColorA ("A", Color) = (1,1,1,1) [HDR] _ColorB ("B", Color) = (1,.3,.1,1)
        _Mode ("0 soft 1 smoke 2 fire 3 spark 4 ring 5 beam 6 shell 7 portal 8 hologram 9 glass 10 decal 11 trail 12 pixel 13 bolt 14 distortion 15 scorch 16 flame cone 17 shield 18 sheath 19 frost 20 gravity lens 21 tear 22 plasma ball 23 pressure wave 24 muzzle star 25 bullet mark 26 sign of an attack 27 hit on a shield 28 guard that holds 29 needle of ice", Float) = 0
        _P ("Params", Vector) = (1,1,0,0) _Life ("Life", Range(0,1)) = 0 _Soft ("Soft distance", Float) = .6
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 0 [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest ("ZTest", Float) = 4
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull [_Cull] ZTest [_ZTest]
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_instancing
            #include "NexusCommon.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _ColorA, _ColorB, _P; float _Mode, _Life, _Soft, _Cull, _ZTest;
            CBUFFER_END
            struct App { float4 positionOS : POSITION; float3 normalOS : NORMAL; float4 uv : TEXCOORD0; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V2F { float4 positionCS : SV_POSITION; float4 uv : TEXCOORD0; float4 color : TEXCOORD1; float3 positionWS : TEXCOORD2; float3 normalWS : TEXCOORD3; float3 positionOS : TEXCOORD4; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float H(float2 p) { p = frac(p*float2(123.34, 456.21)); p += dot(p, p+45.32); return frac(p.x*p.y); }
            float N(float2 x) { float2 i = floor(x), f = frac(x); f = f*f*(3-2*f); return lerp(lerp(H(i), H(i+float2(1,0)), f.x), lerp(H(i+float2(0,1)), H(i+float2(1,1)), f.x), f.y); }
            float F(float2 p) { return N(p)*.5+N(p*2.1+3.1)*.27+N(p*4.3+1.7)*.15+N(p*8.7)*.08; }
            float3 GlossyFake(float3 d) { return lerp(float3(.55, .45, .34), float3(.22, .36, .52), saturate(d.y*1.4+.2))*(.6+.4*F(d.xz*3)); }
            // Smoke and dust take their light from the scene, about 1 at noon, and stay readable at night.
            float3 SceneLight(float3 p, float lit) { NxAmbient a = NxAmbientAt(p, float3(0, 1, 0)); return max(_MainLightColor.rgb*.30*(.35+.65*lit)*a.sun+a.light*.75, .07); }
            // Distance to the border of the nearest cell on a plane, and a number for the cell.
            float2 Cells(float2 p)
            {
                float2 id = floor(p), f = p-id; float d1 = 9, d2 = 9, n = 0;
                [unroll] for (int x = -1; x <= 1; x++) [unroll] for (int y = -1; y <= 1; y++) { float2 c = float2(x, y), h = float2(H(id+c), H(id+c+31)), r = c+.1+h*.8-f; float d = dot(r, r); if (d < d1) { d2 = d1; d1 = d; n = h.x; } else if (d < d2) d2 = d; }
                return float2(sqrt(d2)-sqrt(d1), n);
            }
            // The picture behind the effect. Low levels have no copy of it, they get nothing and show only the bright parts.
            float3 Behind(float2 uv) { return _NxQuality.x > .5 ? SampleSceneColor(uv) : 0; }
            V2F Vertex(App i)
            {
                V2F o = (V2F)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); float3 p = i.positionOS.xyz; int m = (int)round(_Mode); float3 n = i.normalOS;
                if (m == 17) p += n*.012*sin(_Time.y*3+p.y*9); if (m == 6) p += n*_P.x*(.4+.6*N(p.xy*7+float2(0, -_Time.y*2.2)))*saturate(.35+n.y*.65+.4);
                o.positionWS = TransformObjectToWorld(p); o.positionCS = TransformWorldToHClip(o.positionWS); o.normalWS = TransformObjectToWorldNormal(n); o.uv = i.uv; o.color = i.color; o.positionOS = i.positionOS.xyz; return o;
            }
            half4 Fragment(V2F i, bool front : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); int m = (int)round(_Mode); float2 uv = i.uv.xy, c = uv*2-1; float r = length(c), t = _Time.y, seed = i.uv.z*17.3, age = saturate(i.uv.w+_Life); float4 vc = i.color; float3 A = _ColorA.rgb*vc.rgb, B = _ColorB.rgb*vc.rgb; float3 col = 0; float a = 0;
                float2 suv = GetNormalizedScreenSpaceUV(i.positionCS); float self = LinearEyeDepth(i.positionCS.z, _ZBufferParams), scene = LinearEyeDepth(SampleSceneDepth(suv), _ZBufferParams); float soft = saturate((scene-self)/max(_Soft, .01)); float near = saturate((self-.25)*1.5);
                float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS), n = normalize(i.normalWS)*(front ? 1 : -1); float fr = 1-saturate(dot(n, v));
                if (m == 0) { float g = saturate(1-r); col = A*g*g*g*3+B*g*.5; }
                else if (m == 1) { float2 q = c*1.4+seed; float d = F(q*1.6+t*.12)+.35*F(q*4-t*.2); float body = saturate(1-r*r)*1.5; a = saturate((d*body-age*.75-.10)*2.4); float2 ax = normalize(ddx(c)+1e-7), ay = normalize(ddy(c)*_ProjectionParams.x+1e-7); float3 ball = float3(dot(c, ax), dot(c, ay), sqrt(saturate(1-r*r))), toSun = TransformWorldToViewDir(_NxSunDir.xyz); float shade = F(q*1.6+t*.12+dot(toSun.xy, ax)*.22);
                    float lit = saturate(.42+dot(ball, toSun)*.45+(d-shade)*1.6); float rim = pow(saturate(dot(-v, _NxSunDir.xyz)), 4)*saturate(1.2-a); col = lerp(B, A, lit)*SceneLight(i.positionWS, lit)*(1+rim*1.5)*a; float hot = saturate(.35-age)*3*saturate(d*body-.45); col += float3(5, 1.5, .3)*hot*_P.x; }
                else if (m == 2) { float2 q = c+seed; float d = F(q*2.2+float2(0, -t*.9))+.4*F(q*5-t*.6); float body = saturate(1-r*(.95+.1*sin(seed))); float k = saturate(d*body*2.6-age*1.15); float hot = saturate(k*1.3-.45); a = saturate(k*2.2)*saturate(1.2-age); col = lerp(B*float3(1, .8, .7), A, hot)*(k*1.5)*(.55+.9*F(q*3.1-t))+A*pow(hot, 3)*2.2; a *= .65*(1-hot); }
                else if (m == 3) { float g = saturate(1-abs(c.x))*saturate(1-abs(c.y)); col = A*pow(g, 2)*6+B*pow(g, .7); }
                else if (m == 4) { float w = max(_P.x, .01); float d = abs(r-(1-w))/w; float g = saturate(1-d); g *= g; float br = .6+.4*F(float2(atan2(c.y, c.x)*4, t*3+seed)); col = (A*pow(g, 3)*3+B*g)*br; }
                else if (m == 5) { float y = abs(c.y); float flow = F(float2(uv.x*_P.x-t*9, uv.y*3)); float core = smoothstep(.34+.10*flow, .02, y), glow = pow(saturate(1-y), 2.5); col = A*core*4+B*glow*(.7+.9*flow); a = core*.4; }
                else if (m == 6) { float f = F(float2(i.positionOS.x*6+i.positionOS.z*5, i.positionOS.y*5-t*2.6)); float e = pow(fr, 1.6)*smoothstep(.28, .75, f+.25*fr); col = lerp(B, A, f)*e*2.6; }
                else if (m == 7) { float ang = atan2(c.y, c.x); float sw = F(float2(ang*1.6+r*5-t*.7, r*4-t*1.3)); float2 px = floor((c*(1+.25*sw)+t*.05)*26); float cell = H(px+floor(t*2+H(px)*5)); float inside = saturate((1-r)*7); col = lerp(B*.10, B, sw)*inside+A*step(.88, cell)*inside*1.6+A*pow(saturate(1-abs(r-.93)*9), 2)*4; a = inside*.94; }
                else if (m == 8) { float scan = .72+.28*sin(i.positionWS.y*160-t*10), line_ = step(.965, frac(i.positionWS.y*.45-t*.22)); float g = step(.97, frac(uv.x*12))+step(.97, frac(uv.y*12)); float flick = .92+.08*step(.4, H(floor(t*18).xx)); col = (B*.35+A*(pow(fr, 2)+.18*g+line_*.8+.12))*scan*flick; a = .18; }
                else if (m == 9) { float f = .04+.96*pow(fr, 5); float3 refl = GlossyFake(reflect(-v, n)); a = saturate(_P.x+f*.7); col = refl*f+B*_P.x*.4; float s = pow(saturate(dot(reflect(-v, n), _NxSunDir.xyz)), 300); col += s*6; }
                else if (m == 10) { float g = saturate(1-r); a = saturate(g*3)*_P.x; col = A*a*(.5+.5*F(c*4+seed)); }
                else if (m == 11) { float y = abs(c.y); float k = 1; float f = F(float2(uv.x*6-t*4, uv.y*2+seed)); col = (A*pow(saturate(1-y*1.6), 3)*3+B*saturate(1-y))*k*(.55+.8*f); if (_P.x > 1.5) col *= smoothstep(3, 8, self)*lerp(1, .45, uv.x); }   // flight trails end before the camera, otherwise they stand across the whole picture
                else if (m == 12) { float e = step(max(abs(c.x), abs(c.y)), .92); col = lerp(A, B, step(.5, H(floor(uv*2)+seed)))*e*1.6; a = e*.6; }
                else if (m == 13) { float y = c.y+ (F(float2(uv.x*9+seed, floor(t*28)))-.5)*1.5*sin(uv.x*3.14159); float g = saturate(1-abs(y)*7); col = A*pow(g, 2)*7+B*saturate(1-abs(y)*2.2); }
                else if (m == 14) { float w = saturate(1-abs(r-.72)*3.4); float2 o = c/max(r, .01)*w*w*_P.x*vc.a*saturate(1-age); a = saturate(w*3)*vc.a; if (_NxQuality.x < .5) a = 0; return half4(Behind(suv-o)*a+A*w*w*.025*vc.a, a)*near; }
                else if (m == 15) { float k = F(c*3+seed)*.7+saturate(1-r)*.9; a = smoothstep(.55, .95, k)*(1-age); float crack = smoothstep(.06, 0, abs(F(c*5+seed+9)-.5))*saturate(1-r); col = float3(.02, .018, .016)*a+A*crack*pow(saturate(1-age*2.2), 2)*4; }
                else if (m == 16) { float y = uv.y; float f = F(float2(uv.x*5+seed, y*2.5-t*8)); float k = saturate((1-y)*(1.1-abs(c.x)*.4)-f*y*1.1); col = lerp(B, A, k*k)*k*k*4; }
                else if (m == 17) { /* The half towards the camera is only hinted at and nights are dark: a shield is for whoever stands in it, who still has to see the enemy. Blows on it stay bright. */ float2 hx = i.positionOS.xy*6; float2 g = abs(frac(float2(hx.x+hx.y*.577, hx.y*1.1547))-.5); float cell = smoothstep(.40, .5, max(g.x, g.y)); float hit = _P.y; float wave = exp(-abs(length(i.positionOS-float3(0, 0, .5))-_P.z)*6)*hit; float hush = (front ? .30 : .62)*lerp(.5, 1, saturate(dot(SceneLight(i.positionWS, 1), .45))); col = hush*(B*(pow(fr, 2)*1.4+.06)+A*(cell*(.10+fr*.6)+pow(fr, 5)*2))+A*cell*wave*3; float contact = saturate(1-(scene-self)/.35); col += A*contact*hush*1.6; soft = 1; a = .05; }
                else if (m == 18) // two strands of energy wind around a beam
                {
                    float y = c.y, x = uv.x*_P.x, w1 = sin(x*7-t*16)*.55, w2 = sin(x*7-t*16+3.14159)*.55; float front1 = .55+.45*cos(x*7-t*16), s1 = pow(saturate(1-abs(y-w1)*6), 2)*front1, s2 = pow(saturate(1-abs(y-w2)*6), 2)*(1.1-front1);
                    float haze = pow(saturate(1-abs(y)), 3)*(.35+.65*F(float2(x*3-t*7, y*2))); col = A*(s1+s2)*2.2+B*haze*.9;
                }
                else if (m == 19) // frost grows from the middle: needles and clear plates
                {
                    float2 q = c*4+seed; float2 k = Cells(q+(F(c*7+seed)-.5)*.9); float grown = 1.15-r*1.05+(F(c*5+seed)-.5)*.55-(1-saturate(_P.x)); float body = smoothstep(0, .12, grown)*(1-smoothstep(.75, 1, age));
                    float needle = smoothstep(.10, 0, k.x), fine = smoothstep(.07, 0, Cells(q*2.7+5).x); float shine = pow(saturate(1-abs(frac(k.y*5+dot(v.xz, float2(3, 2)))-.5)*3), 6); a = body*saturate(.30+needle*.6+fine*.25);
                    col = lerp(B, A, saturate(needle+fine*.5+.2))*a*SceneLight(i.positionWS, 1)+A*(shine*.8+needle*.25)*body;
                }
                else if (m == 20) // light bends around a dark heart
                {
                    float core = .30, bend = _P.x*core*core/max(r*r, .02); float2 o = c/max(r, .01)*bend; float shadow = smoothstep(core*1.02, core*.86, r), inside = smoothstep(1, .70, r); float ring = exp(-pow((r-core*1.12)*22, 2)); float swirl = F(float2(atan2(c.y, c.x)*2+r*9-t*3, r*7-t));
                    float disk = exp(-pow((r-core*1.75)*5.5, 2))*swirl*smoothstep(core*.9, core*1.2, r)*(.65+.35*sin(atan2(c.y, c.x)+t)); a = max(shadow, _NxQuality.x > .5 ? inside : inside*.35); col = Behind(suv-o*.12*inside)*a*(1-shadow)+A*ring*3+B*disk*3;
                }
                else if (m == 21) // a rip in the world: another sky inside, burning squares at the rim
                {
                    float open = saturate(_P.x), yy = c.y, jag = (F(float2(yy*2.2+seed, seed))-.5)*.55+(H(float2(floor(yy*13), seed))-.5)*.16; float2 px = floor(c*30)/30; float w = open*.42*pow(saturate(1-yy*yy), .7); float dist = abs(lerp(c.x, px.x, .6)+jag*.5)-w; float ends = smoothstep(1, .9, abs(yy))*step(.001, open);
                    float in_ = step(dist, 0)*ends, rim = exp(-abs(dist)*26)*ends; float2 q = c*2+v.xy*1.6; float neb = F(q*2+t*.08); float star = step(.982, H(floor(q*24)+seed)); float block = step(.90, H(px*7+floor(t*7)))*exp(-max(dist, 0)*9)*ends;
                    float3 deep = B*(.04+pow(neb, 3)*.9)+star*1.6; col = deep*in_+(A*3+.6)*rim+NxPalette[(int)(H(px+3)*5)]*block*1.3; a = max(in_, block*.6);
                }
                else if (m == 22) // ball of plasma: arcs crawl over a glass skin
                {
                    float3 o = i.positionOS*3; float w = NxNoise(o*1.6+float3(0, t*1.1, seed))*.65+NxNoise(o*4+float3(t*1.7, 0, 0))*.35; float arc = pow(saturate(1-abs(w-.5)*8), 3), hot = pow(saturate(1-abs(w-.5)*20), 2); float centre = pow(1-fr, 6); col = B*(arc*2.2+pow(fr, 2.5)*1.6+centre*.35)+A*(hot*4+centre*centre*1.6); a = .15;
                }
                else if (m == 23) // pressure wave: the air itself, only the edge catches light
                {
                    float edge = pow(fr, 3)*(1-pow(fr, 14)); float3 nv = TransformWorldToViewDir(n); a = _NxQuality.x > .5 ? saturate(edge*4) : 0; float2 o = nv.xy*edge*_P.x; col = Behind(suv+o*float2(1, _ProjectionParams.x < 0 ? -1 : 1))*a*1.04+A*edge*edge*.8+B*edge*.12;
                }
                else if (m == 24) // muzzle star: _P.x spikes, _P.y how long they are, _P.z core
                {
                    float ang = atan2(c.y, c.x)+seed; float spikes = max(_P.x, 1); float sp = pow(abs(cos(ang*spikes*.5)), 9); float len = lerp(.30, .30+.70*saturate(_P.y), sp*(.7+.3*H(float2(floor(ang*spikes/6.2832+.5), seed)))); float g = saturate(1-r/max(len, .01)); float core = saturate(1-r/max(_P.z, .05));
                    col = A*(g*g*3+core*core*7)+B*pow(saturate(1-r), 3)*.8;
                }
                else if (m == 25) // bullet mark: hole, chipped rim, _P.x cracks (glass 1), _P.y glow of hot metal
                {
                    float rough = F(c*5+seed); float hole = smoothstep(.20, .14, r+(rough-.5)*.08), chip = smoothstep(.55, .28, r+(rough-.5)*.45); float ang = atan2(c.y, c.x), ray = pow(abs(sin(ang*3.5+seed+rough*1.4)), 40)*smoothstep(1, .1, r); float ringed = smoothstep(.03, 0, abs(r-.45-.1*rough))*.6; float cracks = (ray+ringed)*_P.x*(1-hole);
                    a = saturate(hole+chip*.45*(1-_P.x*.6)+cracks*.8)*(1-smoothstep(.8, 1, age)); float edge = saturate((F(c*5+seed+_NxSunDir.xz*.25)-rough)*4+.5); col = lerp(B*edge, .012, hole)*a*SceneLight(i.positionWS, 1)+cracks*.35*a+A*_P.y*smoothstep(.34, .15, r)*pow(saturate(1-age*7), 2)*4;
                }
                else if (m == 26) // sign of an attack: _P.x kind (0 melee star, 1 ranged eye, 2 area on the ground, 3 heavy cross, 4 grab, 5 lane on the ground), _P.y how far it has come, _P.z width of the rim or number of chevrons. The shapes differ, so colour is not needed to read them.
                {
                    float p = saturate(_P.y), kind = _P.x, ang = atan2(c.y, c.x), s = 0, fill = 0, back = 0, px = max(fwidth(r), .004); soft = 1;
                    if (kind < .5) { float2 q = abs(c)/(.55+.40*p); float star = 1-pow(q.x, .55)-pow(q.y, .55); s = smoothstep(-.02, .06, star)+smoothstep(.05+px, .02, abs(r-(.30+.62*p)))*(1-p)*.8; back = smoothstep(1, .1, r)*.45; }
                    else if (kind < 1.5) { float rr = lerp(.92, .30, p); s = smoothstep(.075+px, .04, abs(r-rr))+smoothstep(.15+px, .11, r); back = smoothstep(1, .3, r)*.4; }
                    else if (kind < 2.5) { float w = max(_P.z, .01); s = smoothstep(w+px, w*.5, abs(r-(1-w))); float hatch = smoothstep(.36, .5, abs(frac((i.positionWS.x+i.positionWS.z)*1.1)-.5)*1.0+.16); float inside = step(r, 1-w); fill = inside*(step(r, p)*(.20+.22*hatch)+smoothstep(w*1.6+px, 0, abs(r-p))*.7+.05); back = inside*.12; }
                    else if (kind < 3.5) { float2 q = abs(float2(c.x+c.y, c.x-c.y))*.7071; float lo = min(q.x, q.y), hi = max(q.x, q.y); float bar = smoothstep(.15+px, .11, lo)*smoothstep(.90, .84, hi)*smoothstep(.20, .26, hi); s = bar*(.75+.25*sin(t*38))+smoothstep(.06+px, .03, abs(r-.94))*step(ang/6.2832+.5, p); back = smoothstep(1, .2, r)*.5; }
                    else if (kind < 4.5) { float rr = lerp(.90, .34, p), claw = pow(abs(cos(ang*2)), 6); s = smoothstep(.07+px, .035, abs(r-rr))*(1-claw*.0)+smoothstep(.0, .5, claw)*step(rr-.26, r)*step(r, rr); back = smoothstep(1, .3, r)*.4; }
                    else { float e = abs(c.y); s = smoothstep(.90-px, .95, e); float ch = frac(uv.x*max(_P.z, 1)-(1-e)*.45-t*1.6); fill = (smoothstep(.60, .66, ch)*smoothstep(.98, .92, ch)*.55+.05)*lerp(.35, 1, step(uv.x, p))*(1-.6*uv.x); s *= 1-.6*uv.x; back = .10; }
                    col = A*saturate(s)+B*fill; a = saturate(back+s*.35);
                }
                else if (m == 27) // a hit on a shield: cells light up around the point, _P.y runs outward
                {
                    float2 hx = c*4.2; float2 g = abs(frac(float2(hx.x+hx.y*.577, hx.y*1.1547))-.5); float cell = smoothstep(.36, .49, max(g.x, g.y)); float run = exp(-abs(r-age*1.1)*5), edge = saturate(1-r);
                    col = A*cell*run*edge*2.2+B*run*edge*.5; soft = 1;
                }
                else if (m == 28) // a guard that holds: brackets left and right, _P.x 1 with a gap in the middle
                {
                    float ang = abs(atan2(c.y, abs(c.x))), rr = lerp(.72, .90, sqrt(age)), px = max(fwidth(r), .004);
                    float bar = smoothstep(.055+px, .02, abs(r-rr))*smoothstep(.78, .70, ang), tip = smoothstep(.05+px, .02, abs(ang-.72)*r)*step(rr-.13, r)*step(r, rr+.02);
                    if (_P.x > .5) bar *= smoothstep(.16, .24, ang);
                    float echo = smoothstep(.03+px, .0, abs(r-rr+.14))*smoothstep(.55, .40, ang)*.5;
                    col = A*(bar+tip)+B*echo; a = saturate(bar+tip+echo)*.3; soft = 1; col *= 1-age*age; a *= 1-age*age;
                }
                else if (m == 29) // needle of clear ice, lit by the scene. Only its outside is drawn, or the back shows through.
                {
                    if (!front) return 0;
                    float z = i.positionOS.z, sun = saturate(dot(n, _NxSunDir.xyz)*.5+.5), melt = smoothstep(.72, 1, age); float crack = smoothstep(.44, .5, abs(frac(z*2.6+n.x*1.7+n.y*2.3)-.5));
                    a = lerp(.86, .60, z)*(1-melt); col = (lerp(B, A, saturate(.15+.75*sun*sun+fr*.4))*SceneLight(i.positionWS, 1)*1.4+A*crack*.12)*a; col += A*(pow(saturate(dot(reflect(-v, n), _NxSunDir.xyz)), 40)*1.6+pow(fr, 4)*.30)*(1-melt);
                }
                float k = vc.a*soft*near*_ColorA.a; float fog = exp(-_NxFogParams.x*self*.6); return half4(col*k*fog, a*k);
            }
            ENDHLSL
        }
    }
}
