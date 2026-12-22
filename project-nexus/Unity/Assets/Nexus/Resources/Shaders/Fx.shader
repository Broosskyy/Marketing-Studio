// One shader for all effects. _Mode selects the pattern, blending is premultiplied: colour adds, alpha covers.
Shader "Nexus/Fx"
{
    Properties
    {
        [HDR] _ColorA ("A", Color) = (1,1,1,1) [HDR] _ColorB ("B", Color) = (1,.3,.1,1)
        _Mode ("0 soft 1 smoke 2 fire 3 spark 4 ring 5 beam 6 shell 7 portal 8 hologram 9 glass 10 decal 11 trail 12 pixel 13 bolt 14 distortion 15 scorch 16 flame cone 17 shield", Float) = 0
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _ColorA, _ColorB, _P; float _Mode, _Life, _Soft, _Cull, _ZTest;
            CBUFFER_END
            float4 _NxFogColor, _NxFogParams, _NxSunDir;
            struct App { float4 positionOS : POSITION; float3 normalOS : NORMAL; float4 uv : TEXCOORD0; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V2F { float4 positionCS : SV_POSITION; float4 uv : TEXCOORD0; float4 color : TEXCOORD1; float3 positionWS : TEXCOORD2; float3 normalWS : TEXCOORD3; float3 positionOS : TEXCOORD4; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float H(float2 p) { p = frac(p*float2(123.34, 456.21)); p += dot(p, p+45.32); return frac(p.x*p.y); }
            float N(float2 x) { float2 i = floor(x), f = frac(x); f = f*f*(3-2*f); return lerp(lerp(H(i), H(i+float2(1,0)), f.x), lerp(H(i+float2(0,1)), H(i+float2(1,1)), f.x), f.y); }
            float F(float2 p) { return N(p)*.5+N(p*2.1+3.1)*.27+N(p*4.3+1.7)*.15+N(p*8.7)*.08; }
            float3 GlossyFake(float3 d) { return lerp(float3(.55, .45, .34), float3(.22, .36, .52), saturate(d.y*1.4+.2))*(.6+.4*F(d.xz*3)); }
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
                else if (m == 1) { float2 q = c*1.4+seed; float d = F(q*1.6+t*.12)+.35*F(q*4-t*.2); float body = saturate(1-r*r)*1.5; a = saturate((d*body-age*.75-.10)*2.4); float lit = saturate(.55+(d-F(q*1.6+t*.12+_NxSunDir.xz*.18))*3+c.y*.25); col = lerp(B, A, lit)*(.35+.65*lit); float hot = saturate(.35-age)*3*saturate(d*body-.45); col += float3(5, 1.5, .3)*hot*_P.x; }
                else if (m == 2) { float2 q = c+seed; float d = F(q*2.2+float2(0, -t*.9))+.4*F(q*5-t*.6); float body = saturate(1-r*(.95+.1*sin(seed))); float k = saturate(d*body*2.6-age*1.15); float hot = saturate(k*1.6-.35); a = saturate(k*2.2)*saturate(1.2-age); col = lerp(B, A, hot)*(k*2.2)+A*pow(hot, 4)*4; a *= .65*(1-hot); }
                else if (m == 3) { float g = saturate(1-abs(c.x))*saturate(1-abs(c.y)); col = A*pow(g, 2)*6+B*pow(g, .7); }
                else if (m == 4) { float w = max(_P.x, .01); float d = abs(r-(1-w))/w; float g = saturate(1-d); g *= g; float br = .6+.4*F(float2(atan2(c.y, c.x)*4, t*3+seed)); col = (A*pow(g, 3)*3+B*g)*br; }
                else if (m == 5) { float y = abs(c.y); float flow = F(float2(uv.x*_P.x-t*9, uv.y*3)); float core = smoothstep(.34+.10*flow, .02, y), glow = pow(saturate(1-y), 2.5); col = A*core*4+B*glow*(.7+.9*flow); a = core*.4; }
                else if (m == 6) { float f = F(float2(i.positionOS.x*6+i.positionOS.z*5, i.positionOS.y*5-t*2.6)); float e = pow(fr, 1.6)*smoothstep(.28, .75, f+.25*fr); col = lerp(B, A, f)*e*2.6; }
                else if (m == 7) { float ang = atan2(c.y, c.x); float sw = F(float2(ang*1.6+r*5-t*.7, r*4-t*1.3)); float2 px = floor((c*(1+.25*sw)+t*.05)*26); float cell = H(px+floor(t*2+H(px)*5)); float inside = saturate((1-r)*7); col = lerp(B*.10, B, sw)*inside+A*step(.88, cell)*inside*1.6+A*pow(saturate(1-abs(r-.93)*9), 2)*4; a = inside*.94; }
                else if (m == 8) { float scan = .72+.28*sin(i.positionWS.y*160-t*10), line_ = step(.965, frac(i.positionWS.y*.45-t*.22)); float g = step(.97, frac(uv.x*12))+step(.97, frac(uv.y*12)); float flick = .92+.08*step(.4, H(floor(t*18).xx)); col = (B*.35+A*(pow(fr, 2)+.18*g+line_*.8+.12))*scan*flick; a = .18; }
                else if (m == 9) { float f = .04+.96*pow(fr, 5); float3 refl = GlossyFake(reflect(-v, n)); a = saturate(_P.x+f*.7); col = refl*f+B*_P.x*.4; float s = pow(saturate(dot(reflect(-v, n), _NxSunDir.xyz)), 300); col += s*6; }
                else if (m == 10) { float g = saturate(1-r); a = saturate(g*3)*_P.x; col = A*a*(.5+.5*F(c*4+seed)); }
                else if (m == 11) { float y = abs(c.y); float k = 1-uv.x; float f = F(float2(uv.x*6-t*4, uv.y*2+seed)); col = (A*pow(saturate(1-y*1.6), 3)*3+B*saturate(1-y))*k*(.55+.8*f); }
                else if (m == 12) { float e = step(max(abs(c.x), abs(c.y)), .92); col = lerp(A, B, step(.5, H(floor(uv*2)+seed)))*e*1.6; a = e*.6; }
                else if (m == 13) { float y = c.y+ (F(float2(uv.x*9+seed, floor(t*28)))-.5)*1.5*sin(uv.x*3.14159); float g = saturate(1-abs(y)*7); col = A*pow(g, 2)*7+B*saturate(1-abs(y)*2.2); }
                else if (m == 14) { float w = saturate(1-abs(r-.72)*3.4); float2 o = c/max(r, .01)*w*w*_P.x*vc.a*saturate(1-age); a = saturate(w*3)*vc.a; return half4(SampleSceneColor(suv-o)*a+A*w*w*.10*vc.a, a)*near; }
                else if (m == 15) { float k = F(c*3+seed)*.7+saturate(1-r)*.9; a = smoothstep(.55, .95, k)*(1-age); float crack = smoothstep(.06, 0, abs(F(c*5+seed+9)-.5))*saturate(1-r); col = float3(.02, .018, .016)*a+A*crack*pow(saturate(1-age*2.2), 2)*4; }
                else if (m == 16) { float y = uv.y; float f = F(float2(uv.x*5+seed, y*2.5-t*8)); float k = saturate((1-y)*(1.1-abs(c.x)*.4)-f*y*1.1); col = lerp(B, A, k*k)*k*k*4; }
                else { float2 hx = i.positionOS.xy*6; float2 g = abs(frac(float2(hx.x+hx.y*.577, hx.y*1.1547))-.5); float cell = smoothstep(.40, .5, max(g.x, g.y)); float hit = _P.y; float wave = exp(-abs(length(i.positionOS-float3(0, 0, .5))-_P.z)*6)*hit; col = B*(pow(fr, 2)*1.4+.06)+A*(cell*(.10+fr*.6+wave*3)+pow(fr, 5)*2); float contact = saturate(1-(scene-self)/.35); col += A*contact*1.5; soft = 1; a = .05; }
                float k = vc.a*soft*near*_ColorA.a; float fog = exp(-_NxFogParams.x*self*.6); return half4(col*k*fog, a*k);
            }
            ENDHLSL
        }
    }
}
