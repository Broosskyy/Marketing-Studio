Shader "Nexus/Cloth"
{
    Properties
    {
        _Color ("Tint", Color) = (1,1,1,1)
        _BaseMap ("Albedo, alpha", 2D) = "white" {}
        [Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _MaskMap ("Metallic, occlusion, fuzz, smoothness", 2D) = "white" {}
        _Surface ("Metallic, smoothness, bump, 1/tile", Vector) = (0,.5,1,1)
        _DetailMap ("Weave normal, tiled", 2D) = "bump" {}
        _TintMap ("Areas for colour A, B, C", 2D) = "black" {}
        _ColorA ("Colour A", Color) = (1,1,1,1)
        _ColorB ("Colour B", Color) = (1,1,1,1)
        _ColorC ("Colour C", Color) = (1,1,1,1)
        _SheenColor ("Fuzz colour", Color) = (.9,.9,.9,1)
        [HDR] _Emission ("Emission", Color) = (0,0,0,0)
        _Params ("Fuzz, fuzz roughness, weave strength, weave tiles", Vector) = (.35,.45,.6,12)
        [HDR] _RevealColor ("Reveal and energy", Color) = (.3,2.4,2,1)
        _State ("Reveal, hit, energy, heat", Vector) = (1,0,0,0)
        _Dissolve ("Dissolve", Range(0,1)) = 0
        _Cutoff ("Alpha cutoff", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "NexusCommon.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _Surface, _ColorA, _ColorB, _ColorC, _SheenColor, _Emission;
        float4 _Params;   // fuzz strength, fuzz roughness, weave strength, weave tiles per uv
            float4 _Color, _RevealColor, _State;
            float _Dissolve, _Cutoff, _Cull;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
        TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
        TEXTURE2D(_DetailMap); SAMPLER(sampler_DetailMap);
        TEXTURE2D(_TintMap); SAMPLER(sampler_TintMap);
        float NxCharAlpha(float2 uv) { return 1; }
        #include "NexusCharacter.hlsl"
        struct ClothSurface
        {
            float3 albedo, f0, normal, view, sheen;
            float gloss, sheenRough, occlusion;
        };

        float3 ClothLight(ClothSurface s, Light l)
        {
            float3 h = normalize(l.direction+s.view);
            float raw = dot(s.normal, l.direction), ndl = saturate(raw), ndv = saturate(dot(s.normal, s.view)), ndh = saturate(dot(s.normal, h));
            float3 col = s.albedo*saturate((raw+.12)/1.2544);
            col += F_Schlick(s.f0, saturate(dot(l.direction, h)))*NxLobe(ndh, ndl, ndv, 1-s.gloss)*ndl;
            // fibres that stand up catch grazing light (Charlie distribution, Ashikhmin visibility)
            col += s.sheen*D_Charlie(ndh, s.sheenRough)*V_Ashikhmin(max(ndl, .02), max(ndv, .02))*PI*ndl;
            return col*l.color*(l.distanceAttenuation*l.shadowAttenuation);
        }

        half4 ClothForward(NxCharVaryings i, bool front : SV_IsFrontFace) : SV_Target
        {
            UNITY_SETUP_INSTANCE_ID(i);
            float edge;
            NxCharReveal(i.positionOS, edge);
            float2 uv = i.uv*_Surface.w;
            float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS);
            NxFrame f = NxCharFrame(i, front);
            float4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv);
            float4 mask = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, uv);
            float3 area = SAMPLE_TEXTURE2D(_TintMap, sampler_TintMap, uv).rgb;
            float3 bump = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv), _Surface.z);
            float3 weave = UnpackNormalScale(SAMPLE_TEXTURE2D(_DetailMap, sampler_DetailMap, i.uv*_Params.w), _Params.z);
            float3 tint = lerp(lerp(lerp(1, _ColorA.rgb, area.r), _ColorB.rgb, area.g), _ColorC.rgb, area.b);
            float wet = _NxWeather.x*saturate(.45+f.n.y*.55);
            float metal = _Surface.x*mask.r, groove = saturate(weave.z), wear = i.color.g;

            ClothSurface s;
            s.view = v;
            s.normal = NxToWorld(f, float3(bump.xy+weave.xy, bump.z));
            float3 base = tex.rgb*_Color.rgb*tint*lerp(.78, 1, groove)*lerp(.95, 1.05, i.color.b);
            base = lerp(base, base*1.18+.015, saturate(wear-.4)*.6)*(1-.42*wet);
            s.albedo = base*(1-metal);
            s.f0 = lerp(.04, base, metal);
            s.occlusion = i.color.r*mask.g;
            s.gloss = lerp(saturate(_Surface.y*mask.a)*lerp(.8, 1, groove), .62, wet*.8);
            s.sheenRough = clamp(_Params.y, .12, 1);
            s.sheen = _SheenColor.rgb*lerp(1, base*2, .5)*_Params.x*lerp(.55, 1, mask.b)*(1-metal)*(1-wet)*.35;

            InputData inputData = NxInputData(i.positionWS, i.positionCS, s.normal, v);
            AmbientOcclusionFactor ao = CreateAmbientOcclusionFactor(inputData.normalizedScreenSpaceUV, s.occlusion);
            float ndv = saturate(dot(s.normal, v)), rough = 1-s.gloss;
            float2 env = NxEnvBrdf(rough, ndv);
            float3 col = s.albedo*inputData.bakedGI*ao.indirectAmbientOcclusion;
            col += inputData.bakedGI*s.sheen*pow(1-ndv, 3)*2*ao.indirectAmbientOcclusion;
            col += GlossyEnvironmentReflection(reflect(-v, s.normal), i.positionWS, rough, ao.indirectAmbientOcclusion, inputData.normalizedScreenSpaceUV)*(s.f0*env.x+env.y*(1-rough*.6));
            #define SHADE_CLOTH(L) col += ClothLight(s, L);
            NX_ALL_LIGHTS(SHADE_CLOTH)
            col += _Emission.rgb;
            NxCharState(i, s.normal, v, edge, col);
            return half4(NxFog(col, i.positionWS), 1);
        }
        ENDHLSL

        Pass
        {
            Name "Forward"
            Tags { "LightMode"="UniversalForward" }
            Cull [_Cull]
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxCharVertex
            #pragma fragment ClothForward
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            Cull [_Cull]
            ZWrite On
            ZTest LEqual
            ColorMask 0
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxCharShadowVertex
            #pragma fragment NxCharDepth
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            Cull [_Cull]
            ZWrite On
            ColorMask R
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxCharVertex
            #pragma fragment NxCharDepth
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode"="DepthNormals" }
            Cull [_Cull]
            ZWrite On
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxCharVertex
            #pragma fragment NxCharDepthNormals
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            ENDHLSL
        }
        Pass
        {
            Name "MotionVectors"
            Tags { "LightMode"="MotionVectors" }
            Cull [_Cull]
            ColorMask RG
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex NxMotionVertex
            #pragma fragment NxCharMotion
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            ENDHLSL
        }
    }
    Fallback Off
}
