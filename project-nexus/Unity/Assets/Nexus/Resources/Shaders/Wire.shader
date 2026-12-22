// Shows the triangles of a model in the showroom. Needs geometry shaders (desktop); the button is hidden elsewhere.
Shader "Nexus/Wire"
{
    Properties { _Color ("Line", Color) = (1, .69, .29, 1) _Fill ("Fill", Color) = (.055, .075, .095, 1) _Checker ("Checker", Float) = 0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Cull Off
            HLSLPROGRAM
            #pragma target 4.0
            #pragma require geometry
            #pragma vertex Vertex
            #pragma geometry Geometry
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Color, _Fill;
            float _Checker;
            CBUFFER_END
            struct A2V { float3 positionOS : POSITION; float3 normalOS : NORMAL; float2 uv : TEXCOORD0; };
            struct V2G { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; float2 uv : TEXCOORD1; };
            struct G2F { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; float2 uv : TEXCOORD1; float3 bary : TEXCOORD2; };
            V2G Vertex(A2V v)
            {
                V2G o;
                o.positionCS = TransformObjectToHClip(v.positionOS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = v.uv;
                return o;
            }
            [maxvertexcount(3)]
            void Geometry(triangle V2G i[3], inout TriangleStream<G2F> s)
            {
                for (int k = 0; k < 3; k++)
                {
                    G2F o;
                    o.positionCS = i[k].positionCS;
                    o.normalWS = i[k].normalWS;
                    o.uv = i[k].uv;
                    o.bary = float3(k == 0, k == 1, k == 2);
                    s.Append(o);
                }
                s.RestartStrip();
            }
            half4 Fragment(G2F i) : SV_Target
            {
                half3 n = normalize(i.normalWS);
                half light = .55+.45*saturate(dot(n, normalize(half3(-.4, .7, -.6))));
                if (_Checker > .5)
                {
                    float2 c = floor(i.uv*24);
                    half k = frac((c.x+c.y)*.5)*2;
                    return half4(lerp(half3(.12, .16, .19), half3(.86, .82, .74), k)*light, 1);
                }
                float3 w = fwidth(i.bary);
                float3 e = smoothstep(0, w*1.15, i.bary);
                half edge = 1-min(e.x, min(e.y, e.z));
                // Very small triangles turn into a flat tone instead of noise.
                half dense = saturate(max(w.x, max(w.y, w.z))*1.6-.35);
                return half4(lerp(_Fill.rgb*light, _Color.rgb, lerp(edge, .55, dense)), 1);
            }
            ENDHLSL
        }
    }
}
