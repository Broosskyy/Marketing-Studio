Shader "Nexus/Skin"
{
    Properties
    {
        _Color ("Tint", Color) = (1,1,1,1)
        _BaseMap ("Albedo, alpha", 2D) = "white" {}
        [Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _MaskMap ("Metallic, occlusion, thinness, smoothness", 2D) = "white" {}
        _Surface ("Metallic, smoothness, bump, 1/tile", Vector) = (0,.5,1,1)
        _DetailMap ("Pore normal, tiled", 2D) = "bump" {}
        _RegionMap ("Blush, wetness, dirt", 2D) = "white" {}
        _ScatterColor ("Scatter colour", Color) = (.86,.50,.40,1)
        _BlushColor ("Blush", Color) = (.78,.22,.20,1)
        _DirtColor ("Dirt", Color) = (.20,.15,.11,1)
        _Params ("Scatter, translucency, pore strength, pore tiles", Vector) = (1,1,.45,14)
        _Region ("Blush, wetness, dirt, second lobe", Vector) = (0,0,0,.18)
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
        float4 _Surface, _ScatterColor, _BlushColor, _DirtColor;
        float4 _Params;   // scatter strength, translucency, pore strength, pore tiles per uv
        float4 _Region;   // blush, wetness, dirt amount, share of the sharp second lobe
            float4 _Color, _RevealColor, _State;
            float _Dissolve, _Cutoff, _Cull;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
        TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
        TEXTURE2D(_DetailMap); SAMPLER(sampler_DetailMap);
        TEXTURE2D(_RegionMap); SAMPLER(sampler_RegionMap);
        float NxCharAlpha(float2 uv) { return 1; }
        #include "NexusCharacter.hlsl"
        struct SkinSurface
        {
            float3 albedo, normal, soft, view, wrap;
            float gloss1, gloss2, share, thin, occlusion, f0, wet;
        };

        // Wrapped diffuse per channel: red light travels furthest under the skin, so it wraps furthest around the terminator.
        // Dividing by (1+w)^2 keeps the total energy of a sphere unchanged.
        float3 SkinDiffuse(float ndlSharp, float ndlSoft, float3 wrap)
        {
            float3 ndl = lerp(ndlSharp.xxx, ndlSoft.xxx, saturate(wrap*2));
            return saturate((ndl+wrap)/((1+wrap)*(1+wrap)));
        }

        float3 SkinLight(SkinSurface s, Light l)
        {
            float3 h = normalize(l.direction+s.view);
            float ndl = dot(s.normal, l.direction), soft = dot(s.soft, l.direction);
            float ndv = saturate(dot(s.normal, s.view)), ndh = saturate(dot(s.normal, h)), ldh = saturate(dot(l.direction, h));
            float shadow = l.shadowAttenuation;
            float3 radiance = l.color*l.distanceAttenuation;
            float3 col = s.albedo*SkinDiffuse(ndl, soft, s.wrap)*pow(max(shadow, 1e-4), 1/(1+s.wrap*2));
            float spec = lerp(NxLobe(ndh, saturate(ndl), ndv, 1-s.gloss1), NxLobe(ndh, saturate(ndl), ndv, 1-s.gloss2), s.share);
            col += F_Schlick(s.f0, ldh)*spec*saturate(ndl)*shadow;
            // light through ears, nostrils and fingers
            float back = pow(saturate(dot(s.view, -normalize(l.direction+s.soft*.35))), 5)*1.4+saturate(-soft*.7+.15)*.35;
            col += s.albedo*_ScatterColor.rgb*back*s.thin*lerp(.45, 1, shadow);
            // fine hair on the outline
            col += .035*pow(1-ndv, 4)*saturate(soft*.6+.4)*shadow*(1-s.wet);
            return col*radiance;
        }

        half4 SkinForward(NxCharVaryings i, bool front : SV_IsFrontFace) : SV_Target
        {
            UNITY_SETUP_INSTANCE_ID(i);
            float edge;
            NxCharReveal(i.positionOS, edge);
            float2 uv = i.uv*_Surface.w;
            float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS);
            NxFrame f = NxCharFrame(i, front);
            float4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv);
            float4 mask = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, uv);
            float3 region = SAMPLE_TEXTURE2D(_RegionMap, sampler_RegionMap, uv).rgb*_Region.rgb;
            float3 bump = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv), _Surface.z);
            float3 pore = UnpackNormalScale(SAMPLE_TEXTURE2D(_DetailMap, sampler_DetailMap, i.uv*_Params.w), _Params.z);
            float rain = _NxWeather.x*saturate(.35+f.n.y)*.7;
            float wet = saturate(region.g+rain);
            float cavity = saturate(pore.z);

            SkinSurface s;
            s.view = v;
            s.soft = NxToWorld(f, float3(bump.xy*.35, bump.z));
            s.normal = NxToWorld(f, float3(bump.xy+pore.xy*(1-wet*.7), bump.z));
            s.albedo = tex.rgb*_Color.rgb*lerp(.90, 1, cavity);
            s.albedo = lerp(s.albedo, s.albedo*lerp(1, _BlushColor.rgb/max(_BlushColor.r, .05), .62)*1.04, region.r);
            s.albedo = lerp(s.albedo, _DirtColor.rgb, region.b*(.55+.45*NxNoise(i.positionOS*70)));
            s.albedo *= 1-.18*wet;
            s.occlusion = i.color.r*mask.g;
            s.wrap = _ScatterColor.rgb*.30*_Params.x*(1-region.b*.6);
            float gloss = saturate(_Surface.y*mask.a)*lerp(.82, 1, cavity)*(1-region.b*.5);
            s.gloss1 = lerp(gloss, .86, wet);
            s.gloss2 = lerp(saturate(gloss+.22), .94, wet);
            s.share = lerp(_Region.w, .6, wet);
            s.thin = _Params.y*(1-mask.b);
            s.f0 = lerp(.028, .5, _Surface.x*mask.r);
            s.wet = wet;

            InputData inputData = NxInputData(i.positionWS, i.positionCS, s.soft, v);
            AmbientOcclusionFactor ao = CreateAmbientOcclusionFactor(inputData.normalizedScreenSpaceUV, s.occlusion);
            // occluded skin turns red instead of grey, the light that is left has bounced inside
            float3 warmAo = pow(max(ao.indirectAmbientOcclusion, 1e-3), 1-_ScatterColor.rgb*.45*saturate(_Params.x));
            float ndv = saturate(dot(s.normal, v)), rough = 1-s.gloss1;
            float2 env = NxEnvBrdf(rough, ndv);
            float3 col = s.albedo*inputData.bakedGI*warmAo;
            col += GlossyEnvironmentReflection(reflect(-v, s.normal), i.positionWS, rough, ao.indirectAmbientOcclusion, inputData.normalizedScreenSpaceUV)*(s.f0*env.x+env.y);
            #define SHADE_SKIN(L) col += SkinLight(s, L);
            NX_ALL_LIGHTS(SHADE_SKIN)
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
            #pragma fragment SkinForward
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
