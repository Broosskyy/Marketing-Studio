// Lines on top of everything, for the test bench of the Atelier: bones, contacts, foot tracks.
Shader "Nexus/Overlay"
{
    Properties { [Enum(UnityEngine.Rendering.CompareFunction)] _Test ("Depth test", Float) = 8 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Overlay" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Cull Off ZWrite Off ZTest [_Test] Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float _Test;
            CBUFFER_END
            struct A2V { float3 positionOS : POSITION; half4 color : COLOR; };
            struct V2F { float4 positionCS : SV_POSITION; half4 color : COLOR; };
            V2F Vertex(A2V v) { V2F o; o.positionCS = TransformObjectToHClip(v.positionOS); o.color = v.color; return o; }
            half4 Fragment(V2F i) : SV_Target { return i.color; }
            ENDHLSL
        }
    }
}
