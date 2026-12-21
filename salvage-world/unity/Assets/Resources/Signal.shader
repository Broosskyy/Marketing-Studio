Shader "Salvage/Signal"
{
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct V { float4 pos:SV_POSITION; half4 col:COLOR; };
            V vert(float4 p:POSITION,half4 c:COLOR) {
                V o;
                o.pos=TransformObjectToHClip(p.xyz);
                o.col=c;
                return o;
            }
            half4 frag(V i):SV_Target { return i.col; }
            ENDHLSL
        }
    }
}
