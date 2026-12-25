// Crystal that glows from inside: a cloudy core, bright veins at several depths, light that gathers in the edges. For stones, growth on rocks, hearts of beings.
// Vertex colour g (edge wear) and a (mask) make edges and marked places brighter, _State.w is heat or charge.
Shader "Nexus/Crystal"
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
            #pragma fragment CrystalForward
            #include "Nexus.hlsl"
            float Veins(float3 p, float w) { float a = abs(NxNoise(p)-.5), b = abs(NxNoise(p*1.9+5)-.5); return smoothstep(w, 0, a)*.7+smoothstep(w*.8, 0, b)*.5; }
            half4 CrystalForward(NxVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); NxPeek(i.positionWS, i.positionCS.xy); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); NxSurface s = NxEvaluate(i, v); float3 n = s.normalWS;
                // Look into the stone: the ray is bent at the surface, then read at three depths in its own space, in metres, so size does not stretch the pattern.
                float3 size = float3(length(UNITY_MATRIX_M._m00_m10_m20), length(UNITY_MATRIX_M._m01_m11_m21), length(UNITY_MATRIX_M._m02_m12_m22)), p = i.positionOS*size, into = refract(-v, n, .64), dir = normalize(mul((float3x3)UNITY_MATRIX_I_M, into)*size);
                float t = _Time.y, beat = .82+.18*sin(t*1.1+dot(i.positionWS, .37)), deep = 0, vein = 0, near = saturate(1-distance(i.positionWS, _WorldSpaceCameraPos)/45);
                [unroll] for (int k = 0; k < 3; k++) { float3 q = p+dir*(.05+.13*k); deep += NxNoise(q*2.6+float3(0, -t*.05, k*3))*(.5-.12*k); vein += Veins(q*(3.4-k*.7)+float3(0, -t*.06, k*7), .035+.02*k)*(1-.28*k); }
                vein *= lerp(.5, 1, near); float f = pow(1-saturate(dot(n, v)), 2.4), through = pow(saturate(dot(-v, _MainLightPosition.xyz)*.6+.4), 3), inner = saturate(deep*1.5-.42), facet = saturate(dot(n, normalize(float3(.45, .62, -.38)))*.5+.5); facet *= facet;
                float3 glow = _Emission.rgb, hot = lerp(glow, dot(glow, .333)*1.6+glow*.4, .55); s.albedo = s.albedo*(.10+.75*facet); s.emission = max(s.emission-glow-(_State.w > 0 ? float3(4, 1.12, .2)*_State.w*_State.w : 0), 0);   // the common part has added the plain glow and the heat, the stone draws its own
                s.metallic = 0; s.smoothness = max(s.smoothness, .90); s.occlusion = lerp(1, s.occlusion, .5);
                s.emission += ((glow*(.10+inner*inner*.85)+hot*vein*.42)*lerp(.22, 1.25, facet)+glow*(f*.50+i.color.g*step(i.color.g, .98)*.4*near))*beat*(1+_State.w*2.5)*_Scroll.z; s.emission += _Color.rgb*_MainLightColor.rgb*through*.12; s.emission += glow*.25*sin(f*9+float3(0, 2.1, 4.2))*f;
                half4 c = NxLight(i, s, v); c.rgb = NxFog(c.rgb, i.positionWS); return half4(c.rgb, 1);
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
