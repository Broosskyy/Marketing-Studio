Shader "Nexus/Hair"
{
    Properties
    {
        _Color ("Tint", Color) = (1,1,1,1)
        _BaseMap ("Albedo, alpha", 2D) = "white" {}
        [Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _MaskMap ("Metallic, occlusion, root to tip, smoothness", 2D) = "white" {}
        _Surface ("Metallic, smoothness, bump, 1/tile", Vector) = (0,.5,1,1)
        _RootColor ("Root colour", Color) = (.10,.05,.03,1)
        _TipColor ("Tip colour", Color) = (.42,.22,.12,1)
        _GlintColor ("Second highlight", Color) = (.85,.55,.35,1)
        _Params ("Shift, highlight, glow through, gradient source", Vector) = (.08,1,.6,0)
        _Strand ("Strand direction in uv xy, noise, variation", Vector) = (0,1,.6,.25)
        [HDR] _RevealColor ("Reveal and energy", Color) = (.3,2.4,2,1)
        _State ("Reveal, hit, energy, heat", Vector) = (1,0,0,0)
        _Dissolve ("Dissolve", Range(0,1)) = 0
        _Cutoff ("Alpha cutoff", Range(0,1)) = .4
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest" }
        HLSLINCLUDE
        #define NX_CUTOUT
        #include "NexusCommon.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _Surface, _RootColor, _TipColor, _GlintColor;
        float4 _Params;   // highlight shift, highlight strength, transmission, gradient source: 0 mask map blue, 1 uv y, 2 none
        float4 _Strand;   // strand direction in uv space xy, shift noise, colour variation per strand
            float4 _Color, _RevealColor, _State;
            float _Dissolve, _Cutoff, _Cull;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
        TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
        float NxCharAlpha(float2 uv) { return SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv*_Surface.w).a*_Color.a; }
        #include "NexusCharacter.hlsl"
        struct HairSurface
        {
            float3 albedo, normal, view, t1, t2;
            float gloss1, gloss2, occlusion;
        };

        // Kajiya and Kay: the highlight of a thin cylinder depends on the angle to the strand, not to the surface.
        float StrandLobe(float3 t, float3 h, float power)
        {
            float th = dot(t, h);
            float s = sqrt(saturate(1-th*th));
            return smoothstep(-1, 0, th)*pow(s, power)*(power+8)*.02;
        }

        float3 HairLight(HairSurface s, Light l)
        {
            float3 h = normalize(l.direction+s.view);
            float ndl = dot(s.normal, l.direction);
            float shadow = l.shadowAttenuation;
            float lit = saturate(ndl*.62+.38);
            float3 col = s.albedo*lit*lit*shadow;
            // R lobe keeps the light colour, TRT lobe has crossed the strand and takes its colour, both fade behind the head
            float front = saturate(ndl*1.4+.35)*shadow*_Params.y;
            col += (StrandLobe(s.t1, h, s.gloss1)*.10+StrandLobe(s.t2, h, s.gloss2)*_GlintColor.rgb*s.albedo*1.6)*front;
            // TT lobe: light from behind glows through thin strands
            float back = pow(saturate(dot(-s.view, l.direction)), 6)*saturate(1-abs(dot(s.normal, s.view))*.7);
            col += s.albedo*back*_Params.z*2.2*lerp(.25, 1, shadow);
            return col*l.color*l.distanceAttenuation*lerp(.45, 1, s.occlusion);
        }

        half4 HairForward(NxCharVaryings i, bool front : SV_IsFrontFace) : SV_Target
        {
            UNITY_SETUP_INSTANCE_ID(i);
            float edge;
            NxCharReveal(i.positionOS, edge);
            NxCharClip(i.uv, i.positionCS.xy);
            float2 uv = i.uv*_Surface.w;
            float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS);
            NxFrame f = NxCharFrame(i, front);
            float4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv);
            float4 mask = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, uv);
            float3 bump = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv), _Surface.z);
            float2 dir = normalize(_Strand.xy+1e-5);
            float along = dot(uv, dir), across = dot(uv, float2(dir.y, -dir.x));
            float strand = NxHash(float2(floor(across*180), 3)), wave = NxNoise(float3(across*90, along*3, 1))-.5;
            float tip = _Params.w < .5 ? mask.b : _Params.w < 1.5 ? saturate(i.uv.y) : 0;

            HairSurface s;
            s.view = v;
            s.normal = NxToWorld(f, bump);
            float wet = _NxWeather.x*.8;
            s.albedo = tex.rgb*_Color.rgb*lerp(_RootColor.rgb, _TipColor.rgb, smoothstep(.05, .95, tip+(strand-.5)*.25))*lerp(1-_Strand.w, 1+_Strand.w, strand)*(1-.4*wet);
            s.occlusion = i.color.r*mask.g;
            float3 t = normalize(f.t*dir.x+f.b*dir.y);
            float shift = wave*_Strand.z*.35;
            s.t1 = normalize(t+s.normal*(shift-_Params.x));
            s.t2 = normalize(t+s.normal*(shift+_Params.x*1.5));
            float gloss = saturate(lerp(_Surface.y*mask.a, .85, wet));
            s.gloss1 = exp2(3+gloss*7);
            s.gloss2 = exp2(2+gloss*5);

            InputData inputData = NxInputData(i.positionWS, i.positionCS, s.normal, v);
            AmbientOcclusionFactor ao = CreateAmbientOcclusionFactor(inputData.normalizedScreenSpaceUV, s.occlusion);
            float3 col = s.albedo*inputData.bakedGI*ao.indirectAmbientOcclusion;
            // environment highlight along the strands: mirror around the normal closest to the viewer
            float3 bent = normalize(lerp(s.normal, normalize(cross(cross(s.t1, v), s.t1)), .6));
            col += GlossyEnvironmentReflection(reflect(-v, bent), i.positionWS, saturate(1.05-gloss*.7), ao.indirectAmbientOcclusion, inputData.normalizedScreenSpaceUV)*lerp(.03, s.albedo, .35)*.55*_Params.y;
            #define SHADE_HAIR(L) col += HairLight(s, L);
            NX_ALL_LIGHTS(SHADE_HAIR)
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
            #pragma fragment HairForward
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
