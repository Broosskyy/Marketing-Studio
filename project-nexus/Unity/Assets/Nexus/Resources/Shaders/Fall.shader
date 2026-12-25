// Falling water, the mist at its foot and the veil in a ring gate. Vertex colour: R foam, G kind (0 water, .5 mist, 1 veil), B random, A opacity. UV in metres, v grows downwards.
Shader "Nexus/Fall"
{
    Properties
    {
        _Color ("Water", Color) = (.62,.80,.86,1)
        [HDR] _Emission ("Veil", Color) = (1,.62,.26,1)
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-20" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite Off Cull Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "NexusCommon.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Color, _Emission;
            CBUFFER_END
            struct A2V { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; float4 c : COLOR; };
            struct V2F { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; float2 uv : TEXCOORD1; float4 c : COLOR; float3 n : TEXCOORD2; };
            V2F Vertex(A2V a)
            {
                V2F o; float3 w = TransformObjectToWorld(a.p.xyz); o.n = TransformObjectToWorldDir(a.n); float t = _Time.y;
                if (a.c.g < .25) w += o.n*sin(a.uv.y*.9-t*5+a.uv.x*2)*.10*saturate(a.uv.y*.2);
                o.positionWS = w; o.positionCS = TransformWorldToHClip(w); o.uv = a.uv; o.c = a.c; return o;
            }
            half4 Fragment(V2F i) : SV_Target
            {
                float t = _Time.y, self = LinearEyeDepth(i.positionCS.z, _ZBufferParams), deep = LinearEyeDepth(SampleSceneDepth(GetNormalizedScreenSpaceUV(i.positionCS)), _ZBufferParams)-self;
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.positionWS)); float3 light = NxAmbientAt(i.positionWS, float3(0, 1, 0)).light*.75+sun.color*.30*lerp(.25, 1, sun.shadowAttenuation*NxCloudShade(i.positionWS)); float3 col; float a;
                if (i.c.g < .25)
                {
                    // Streaks of three widths that fall faster the further they are down.
                    float v = i.uv.y, run = t*5.5+i.c.b*9; float2 q = float2(i.uv.x+sin(v*.35+t)*.12, sqrt(max(v, 0)+1)*3.2-run*.62);
                    float s = NxNoise(float3(q.x*2.4, q.y*.55, i.c.b*7))*.5+NxNoise(float3(q.x*6.5, q.y*1.1, 3+t*.2))*.32+NxNoise(float3(q.x*17, q.y*2.3, 8))*.18;
                    float foam = smoothstep(.42-.22*i.c.r, .74-.18*i.c.r, s); col = lerp(_Color.rgb*float3(.36, .62, .74), 1, foam)*light*1.25;
                    a = lerp(.55, .98, foam)*i.c.a; a *= smoothstep(.0, .25, i.c.a+s*.6-.25);
                }
                else if (i.c.g < .75)
                {
                    float m = NxNoise(float3(i.positionWS.x*.35, i.positionWS.y*.30-t*.45, i.positionWS.z*.35+t*.12))*.6+NxNoise(float3(i.positionWS.xz*.9, i.positionWS.y*.8-t*.9).xzy)*.4; float2 e = i.uv-.5;
                    a = smoothstep(.30, .75, m)*smoothstep(.5, .12, length(e))*i.c.a*saturate(deep*.5)*saturate((self-1)*.4); col = light*1.35;
                }
                else
                {
                    float2 e = i.uv; float r = length(e), g = atan2(e.y, e.x); float s = NxNoise(float3(cos(g+r*2.6-t*.25)*2.6, sin(g+r*2.6-t*.25)*2.6, r*3-t*.5))*.62+NxNoise(float3(cos(g-r*1.5+t*.15)*6, sin(g-r*1.5+t*.15)*6, r*6-t))*.38;
                    float rim = smoothstep(.55, 1, r), thread = smoothstep(.56, .78, s); col = _Emission.rgb*(thread*1.5+rim*1.4); a = saturate(thread*.40+rim*.55)*i.c.a; col *= i.c.a; return half4(lerp(NxFog(0, i.positionWS)*a, 0, .4)+col, a*.6);
                }
                col = NxFog(col, i.positionWS); return half4(col*a, a);
            }
            ENDHLSL
        }
    }
}
