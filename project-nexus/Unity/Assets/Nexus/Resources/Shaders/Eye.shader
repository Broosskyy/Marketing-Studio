Shader "Nexus/Eye"
{
    Properties
    {
        _Color ("Tint", Color) = (1,1,1,1)
        _BaseMap ("Albedo, alpha", 2D) = "white" {}
        [Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _MaskMap ("Metallic, occlusion, free, smoothness", 2D) = "white" {}
        _Surface ("Metallic, smoothness, bump, 1/tile", Vector) = (0,.5,1,1)
        _IrisColor ("Iris", Color) = (.16,.42,.40,1)
        _IrisEdgeColor ("Iris outer ring", Color) = (.05,.12,.14,1)
        _ScleraColor ("White of the eye", Color) = (.86,.83,.80,1)
        [HDR] _GlowColor ("Iris glow", Color) = (0,0,0,1)
        _Params ("Iris radius in uv, depth, pupil 0..1, limbal width", Vector) = (.16,.35,.34,.16)
        _Center ("Iris centre in uv xy, veins, painted iris texture 0 or 1", Vector) = (.5,.5,.35,0)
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
        float4 _Surface, _IrisColor, _IrisEdgeColor, _ScleraColor, _GlowColor;
        float4 _Params;   // iris radius in uv, iris depth relative to the radius, pupil size, width of the dark ring
        float4 _Center;   // iris centre in uv, veins, 1 = the texture already contains the iris
            float4 _Color, _RevealColor, _State;
            float _Dissolve, _Cutoff, _Cull;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
        TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
        float NxCharAlpha(float2 uv) { return 1; }
        #include "NexusCharacter.hlsl"
        struct EyeSurface
        {
            float3 albedo, cornea, iris, view, radial;
            float inside, gloss, occlusion;
        };

        float3 EyeLight(EyeSurface s, Light l)
        {
            float3 h = normalize(l.direction+s.view), radiance = l.color*l.distanceAttenuation*l.shadowAttenuation;
            float ndl = saturate(dot(s.cornea, l.direction)), ndv = saturate(dot(s.cornea, s.view));
            float white = saturate((dot(s.cornea, l.direction)+.22)/1.49);
            // The cornea focuses light on the far side of the iris, that is the glow opposite the highlight.
            float caustic = saturate(dot(-s.radial, l.direction)*.5+.5);
            float iris = saturate(dot(s.iris, l.direction)*.7+.3)*(.45+1.5*caustic*caustic*caustic);
            float3 col = s.albedo*lerp(white, iris, s.inside)*lerp(.4, 1, s.occlusion);
            float spec = NxLobe(saturate(dot(s.cornea, h)), ndl, ndv, 1-s.gloss)*F_Schlick(.03, saturate(dot(l.direction, h)));
            col += min(spec, 60)*ndl;
            return col*radiance;
        }

        half4 EyeForward(NxCharVaryings i, bool front : SV_IsFrontFace) : SV_Target
        {
            UNITY_SETUP_INSTANCE_ID(i);
            float edge;
            NxCharReveal(i.positionOS, edge);
            float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS);
            NxFrame f = NxCharFrame(i, front);
            float radius = max(_Params.x, .01);
            float2 c = (i.uv-_Center.xy)/radius;
            float r0 = length(c);

            // Refraction at the cornea, then a step down to the flat iris behind it.
            float3 vTS = float3(dot(v, f.t), dot(v, f.b), max(dot(v, f.n), .15));
            float3 inner = refract(-vTS, float3(0, 0, 1), .752);
            float dome = saturate(1-r0*r0);
            float2 p = c+inner.xy/max(-inner.z, .3)*_Params.y*sqrt(dome);
            float r = length(p), a = atan2(p.y, p.x);
            float inside = smoothstep(1.03, .95, r0);

            float4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, lerp(i.uv, _Center.xy+p*radius, inside));
            float4 mask = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, i.uv);
            float fibre = NxNoise(float3(a*14, r*2.2, 0))*.6+NxNoise(float3(a*37, r*5, 4))*.4;
            float collar = smoothstep(.10, 0, abs(r-(_Params.z+.16+.05*sin(a*9))));
            float3 iris = lerp(_IrisColor.rgb, _IrisEdgeColor.rgb, smoothstep(.55, 1, r+fibre*.18));
            iris *= .45+fibre*1.15;
            iris = lerp(iris, _IrisColor.rgb*1.5+.05, collar*.45);
            iris = lerp(iris, tex.rgb, saturate(_Center.w));
            float pupil = smoothstep(_Params.z-.04, _Params.z+.05, r);
            iris *= lerp(pupil, 1, saturate(_Center.w));
            float limbal = smoothstep(1-_Params.w*1.8, 1, r0)*smoothstep(1+_Params.w, 1, r0);

            float vein = smoothstep(.055, 0, abs(NxFbm(float3(c*2.2, 2))-.5))*smoothstep(1.3, 3.2, r0)*_Center.z;
            float3 sclera = _ScleraColor.rgb*tex.rgb;
            sclera = lerp(sclera, sclera*float3(.80, .28, .22), vein*.6);
            sclera *= lerp(1, float3(.92, .74, .70), smoothstep(1.6, 4.5, r0));

            EyeSurface s;
            s.view = v;
            s.inside = inside;
            s.albedo = lerp(sclera, iris, inside)*_Color.rgb*(1-limbal*.72);
            s.occlusion = i.color.r*mask.g;
            s.gloss = saturate(_Surface.y*mask.a);
            float3 bump = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, i.uv), _Surface.z);
            // the cornea bulges: its normal leans outward toward the ring
            s.cornea = NxToWorld(f, normalize(float3(bump.xy*(1-inside)+c*.34*inside*smoothstep(0, .8, r0), 1)));
            s.radial = normalize(f.t*p.x+f.b*p.y+f.n*.25+1e-4);
            s.iris = normalize(f.n-(f.t*p.x+f.b*p.y)*.35);

            InputData inputData = NxInputData(i.positionWS, i.positionCS, f.n, v);
            AmbientOcclusionFactor ao = CreateAmbientOcclusionFactor(inputData.normalizedScreenSpaceUV, s.occlusion);
            float3 col = s.albedo*inputData.bakedGI*ao.indirectAmbientOcclusion;
            float ndv = saturate(dot(s.cornea, v));
            float2 env = NxEnvBrdf(1-s.gloss, ndv);
            col += GlossyEnvironmentReflection(reflect(-v, s.cornea), i.positionWS, 1-s.gloss, ao.indirectAmbientOcclusion, inputData.normalizedScreenSpaceUV)*(.03*env.x+env.y);
            #define SHADE_EYE(L) col += EyeLight(s, L);
            NX_ALL_LIGHTS(SHADE_EYE)
            col += _GlowColor.rgb*inside*pupil*(.4+fibre);
            NxCharState(i, s.cornea, v, edge, col);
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
            #pragma fragment EyeForward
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
