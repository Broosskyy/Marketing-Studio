Shader "Nexus/Pixel"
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
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            Cull Back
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
            #pragma fragment Cubes
            #define NX_FIGURE
            #include "Nexus.hlsl"
            half4 Cubes(NxVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); NxPeek(i.positionWS, i.positionCS.xy); NxOwnBody(i.positionCS.xy); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); float edge; NxClipReveal(i.positionOS, edge); float3 n = NxUnit(i.normalWS);
                float cell = NxHash3(floor(i.positionOS*4+i.normalWS*.01)); float beat = .75+.25*sin(_Time.y*5+floor(i.positionOS.y*3)*.9);
                NxSurface s; s.albedo = _Color.rgb*lerp(.78, 1.12, cell); s.metallic = 0; s.smoothness = .55; s.occlusion = i.color.r; s.alpha = 1; s.coat = 0; s.normalWS = n;
                s.emission = _Emission.rgb*beat*lerp(.55, 1.15, cell)*i.color.r+_Emission.rgb*pow(1-saturate(dot(n, v)), 3)*.5; float scan = step(.93, frac(i.positionWS.y*.7-_Time.y*.9)); s.emission += _Emission.rgb*scan*.7;
                s.emission += edge*edge*float3(.4, 3, 3.6); s.emission += (s.albedo*1.5+.05+pow(1-saturate(dot(n, v)), 2)*float3(1.3, 1.35, 1.4))*saturate(_State.y);
                half4 c = NxLight(i, s, v); c.rgb = NxFog(c.rgb, i.positionWS); return c;
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0 Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxShadowVertex
            #pragma fragment NxDepthFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Nexus.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxVertex
            #pragma fragment NxDepthFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #include "Nexus.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" }
            ZWrite On Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxVertex
            #pragma fragment NxDepthNormalsFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #include "Nexus.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "MotionVectors" Tags { "LightMode"="MotionVectors" }
            ColorMask RG Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxMotionVertex
            #pragma fragment NxMotionFragment
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #include "Nexus.hlsl"
            ENDHLSL
        }
    }
    Fallback Off
}
