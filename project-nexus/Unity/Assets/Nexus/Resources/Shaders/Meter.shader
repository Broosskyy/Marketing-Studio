// Shrinks the picture before grading to a few pixels with the logarithm of their brightness. Look reads them back and opens or closes the lens a little.
Shader "Nexus/Meter"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        ZTest Always ZWrite Off Cull Off
        Pass
        {
            Name "Meter"
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Fragment
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            float4 _Cells;   // 1/width, 1/height of the target
            half4 Fragment(Varyings i) : SV_Target
            {
                float sum = 0;
                [unroll] for (int y = 0; y < 4; y++) [unroll] for (int x = 0; x < 4; x++)
                {
                    float3 c = SAMPLE_TEXTURE2D_X_LOD(_BlitTexture, sampler_LinearClamp, i.texcoord+(float2(x, y)-1.5)*.25*_Cells.xy, 0).rgb; sum += log2(clamp(dot(c, float3(.2126, .7152, .0722)), 1e-4, 64));
                }
                return sum/16;
            }
            ENDHLSL
        }
    }
}
