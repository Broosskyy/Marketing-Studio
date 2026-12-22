Shader "Nexus/Foliage"
{
    Properties
    {
        _Color ("Colour", Color) = (1,1,1,1)
        _MainTex ("Albedo", 2D) = "white" {}
        [Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _MaskMap ("Metal, occlusion, height, smoothness", 2D) = "linearGrey" {}
        _WearColor ("Edge wear", Color) = (1,1,1,1)
        [HDR] _Emission ("Emission", Color) = (0,0,0,0)
        [HDR] _ShinyA ("Shiny A", Color) = (1,1,1,1)
        [HDR] _ShinyB ("Shiny B", Color) = (1,1,1,1)
        [HDR] _RevealColor ("Reveal and energy", Color) = (.3,2.4,2,1)
        _Surface ("Metallic, smoothness, bump, 1/tile", Vector) = (0,.4,1,1)
        _Detail ("Wear, coat, wind, cutoff", Vector) = (0,0,0,.4)
        _Scroll ("Scroll, alpha, shiny family", Vector) = (0,0,1,0)
        _State ("Reveal, hit, energy, heat", Vector) = (1,0,0,0)
    }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #pragma vertex NxVertex
            #pragma fragment Leaves
            #define NX_WORLD
            #define NX_FOLIAGE
            #define NX_CUTOUT
            #include "Nexus.hlsl"
            half4 Leaves(NxVaryings i, bool front : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); if (!front) i.normalWS = -i.normalWS;
                NxSurface s = NxEvaluate(i, v); clip(s.alpha-_Detail.w); s.normalWS = normalize(lerp(s.normalWS, float3(0, 1, 0), .35));
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.positionWS)); float back = pow(saturate(dot(-v, normalize(sun.direction+s.normalWS*.35))), 3)*1.4+saturate(-dot(s.normalWS, sun.direction))*.35;
                s.emission += s.albedo*sun.color*back*sun.shadowAttenuation*float3(1.05, 1.1, .5)*s.occlusion;
                half4 c = NxLight(i, s, v); c.rgb = NxFog(c.rgb, i.positionWS); return c;
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxShadowVertex
            #pragma fragment NxDepthFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #define NX_WORLD
            #define NX_FOLIAGE
            #define NX_CUTOUT
            #include "Nexus.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxVertex
            #pragma fragment NxDepthFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #define NX_WORLD
            #define NX_FOLIAGE
            #define NX_CUTOUT
            #include "Nexus.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" }
            ZWrite On Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxVertex
            #pragma fragment NxDepthNormalsFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #define NX_WORLD
            #define NX_FOLIAGE
            #define NX_CUTOUT
            #include "Nexus.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "MotionVectors" Tags { "LightMode"="MotionVectors" }
            ColorMask RG Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxMotionVertex
            #pragma fragment NxMotionFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #define NX_WORLD
            #define NX_FOLIAGE
            #define NX_CUTOUT
            #include "Nexus.hlsl"
            ENDHLSL
        }
    }
    Fallback Off
}
