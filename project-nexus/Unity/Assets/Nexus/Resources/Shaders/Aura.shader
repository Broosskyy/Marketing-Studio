// Light that belongs to a body, all of it premultiplied so that one shader can glow and darken. Mode 0: an edge of light around a ball. 1: a soft ball of light. 2: a disc of night
// with spiral arms and stars that a star system carries around itself. 3: a path of light, brightest right behind the world that draws it. 4: a circle of signs on the ground.
Shader "Nexus/Aura"
{
    Properties { [HDR] _A ("Light", Color) = (1,1,1,1) [HDR] _B ("Second light", Color) = (1,1,1,1) _Dark ("What it covers, a = how much", Color) = (0,0,0,0) _Mode ("Mode", Float) = 0 _Power ("0..1", Float) = 1 _Sharp ("Falloff", Float) = 3 _Turn ("Turn", Float) = 0 _Cull ("Cull", Float) = 2 _Test ("ZTest", Float) = 4 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite Off ZTest [_Test] Cull [_Cull] Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "NexusCommon.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _A, _B, _Dark; float _Mode, _Power, _Sharp, _Turn, _Cull, _Test;
            CBUFFER_END
            struct V2F { float4 positionCS : SV_POSITION; float3 p : TEXCOORD0; float3 n : TEXCOORD1; float3 w : TEXCOORD2; float2 uv : TEXCOORD3; };
            V2F Vertex(float4 p : POSITION, float3 n : NORMAL, float2 uv : TEXCOORD0) { V2F o; o.w = TransformObjectToWorld(p.xyz); o.positionCS = TransformWorldToHClip(o.w); o.p = p.xyz; o.n = TransformObjectToWorldNormal(n); o.uv = uv; return o; }
            half4 Glow(V2F i)
            {
                float3 v = normalize(_WorldSpaceCameraPos-i.w); float f = abs(dot(normalize(i.n), v));
                if (_Mode < .5) { float r = pow(1-f, _Sharp); return half4(_A.rgb*r*_Power, _Dark.a*r*_Power); }
                if (_Mode < 1.5) { float r = pow(f, _Sharp); return half4(lerp(_B.rgb, _A.rgb, r*r)*r*_Power, _Dark.a*r*_Power); }
                float2 q = i.p.xz; float r = length(q), a = atan2(q.y, q.x);
                if (_Mode < 2.5)
                {
                    // arms: logarithmic spirals that turn slower outside, torn by noise
                    float t = _Turn; float n = NxFbm(float3(q*3.1, t*.05)); float s = cos(2*(a+log(r+.06)*2.3-t)+n*2.6); float arm = pow(saturate(s*.5+.5), 2.6)*smoothstep(.12, .32, r)*smoothstep(1, .62, r)*(.35+1.1*n);
                    float2 rq = float2(cos(-t*.35)*q.x-sin(-t*.35)*q.y, sin(-t*.35)*q.x+cos(-t*.35)*q.y)*21; float2 c = floor(rq); float h = NxHash3(float3(c, 3)); float star = h > .80 ? smoothstep(.16, .02, length(frac(rq)-.5-(float2(NxHash3(float3(c, 5)), NxHash3(float3(c, 7)))-.5)*.6))*(.4+2.6*frac(h*37)) : 0;
                    float veil = smoothstep(1, .55, r+(n-.5)*.35)*smoothstep(.05, .20, r); float3 light = lerp(_A.rgb, _B.rgb, smoothstep(.2, .85, r))*arm*1.25+star*smoothstep(1, .8, r)*1.7+_A.rgb*exp(-r*7)*.7;
                    float k = saturate(veil*(_Dark.a+.25*arm)); return half4((_Dark.rgb*k+light*veil)*_Power, k*_Power);
                }
                if (_Mode < 3.5) { float side = 1-abs(i.uv.y*2-1); float e = exp(-i.uv.x*_Sharp); float line_ = smoothstep(0, .55, side); float core = smoothstep(.45, 1, side); return half4((_A.rgb*(.30+2.2*e)*line_*.55+_B.rgb*core*(.25+3*e))*_Power, saturate(_Dark.a*line_)*_Power); }
                // circle of signs: two rings, twelve marks between them, a net of chords inside, drawn along with _Power
                float d = fwidth(r)*1.2+.002, g = 0; float turn = a+_Turn; float reach = smoothstep(0, .05, _Power*1.05-frac((a+3.14159)/6.28318)); 
                g += smoothstep(.012+d, .012, abs(r-.955))+smoothstep(.006+d, .006, abs(r-.80))+smoothstep(.006+d, .004, abs(r-.42)); float cell = frac(turn/6.28318*12), id = floor(turn/6.28318*12); float2 u = float2((cell-.5)*r*.52, r-.877); float mark = min(abs(length(u-float2(0, .018))-.022), max(abs(abs(u.x)-(.018-u.y)*.32), abs(u.y+.018)-.028)); g += smoothstep(.004+d, .003, mark)*step(.80, r)*step(r, .95);
                float chord = 9; for (int k = 0; k < 6; k++) { float b = k*1.047198-_Turn*.6; float2 o = float2(cos(b), sin(b)); chord = min(chord, abs(dot(q, o)-.40)+step(.80, r)); } g += smoothstep(.005+d, .003, chord)*.7;
                float wash = smoothstep(.2, 1, r)*step(r, .955)*.16; float pulse = .8+.2*sin(_Time.y*5-r*9); return half4((_A.rgb*g*pulse+_B.rgb*(wash+g*.15))*reach*step(r, .99), _Dark.a*saturate(g+wash)*reach*step(r, .99));
            }
            // Right in front of the camera light would only be a white wall: it fades and may not get brighter than white, so the bodies behind it stay readable.
            half4 Fragment(V2F i) : SV_Target { half4 c = Glow(i); if (_Mode > 3.5) return c; float n = smoothstep(.6, 4.6, distance(_WorldSpaceCameraPos, i.w)); float m = max(c.r, max(c.g, c.b)); c.rgb *= lerp(1/max(1, m*1.4), 1, n); return c*lerp(.22, 1, n); }
            ENDHLSL
        }
    }
}
