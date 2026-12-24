Shader "Nexus/Matter"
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
            #pragma fragment Ground
            #include "Nexus.hlsl"
            half4 Ground(NxVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); float edge; NxClipReveal(i.positionOS, edge); float3 nw = NxUnit(i.normalWS);
                // uv.x names the chunk (see MatterMesh.Smooth), so the grain runs on across its border. uv.y is one where the matter was worked and keeps its edges.
                float code = round(i.uv.x); float3 p = i.positionOS+16*(float3(fmod(code, 64), fmod(floor(code/64), 64), floor(code/4096))-32);
                float worked = smoothstep(.5, .95, i.uv.y); float3 fn = normalize(cross(ddy(i.positionWS), ddx(i.positionWS))+1e-9); fn *= dot(fn, nw) < 0 ? -1 : 1; nw = normalize(lerp(nw, fn, worked));
                // Vertex colour carries the kinds of matter blended by amount, alpha is glow. Everything finer comes from noise in the space of the realm.
                float far = saturate(distance(i.positionWS, _WorldSpaceCameraPos)/70); float big = NxFbm(p*.11), mid = NxFbm(p*1.3+big*2), fine = NxNoise(p*float3(13, 5, 13));
                float layers = NxNoise(float3(p.x*.12, p.y*1.6+big*2, p.z*.12));
                float3 tint = pow(abs(i.color.rgb), 2.2); tint = lerp(dot(tint, float3(.30, .59, .11)).xxx, tint, .70); float3 hue = lerp(float3(.84, .96, 1.10), float3(1.18, 1.02, .82), smoothstep(.25, .75, big));
                // Courses of stones on worked faces: every second row is shifted by half a stone.
                float3 on = abs(TransformWorldToObjectDir(fn)); float2 q = (on.y > .6 ? p.xz : on.x > on.z ? p.zy : p.xy)*float2(1, 2); q.x += frac(floor(q.y)*.5); float2 f = abs(frac(q)-.5); float joint = smoothstep(.455, .485, max(f.x, f.y*.985))*worked*(1-far*far); float stone = NxNoise(float3(floor(q)*3.7, 1));
                float grain = lerp(lerp(.80, 1.20, mid)*lerp(.90, 1.10, layers)*lerp(1, lerp(.78, 1.22, fine), 1-far), lerp(.84, 1.14, stone)*lerp(.92, 1.08, fine)*(1-.42*joint), worked);
                NxSurface s; s.albedo = tint*hue*grain; s.metallic = 0; s.smoothness = lerp(.12, .34, 1-mid); s.occlusion = lerp(.8, 1, mid)*(1-.3*joint); s.alpha = 1; s.coat = 0;
                float3 e = float3(.09, 0, 0); float3 b0 = p*1.3+big*2; float h0 = NxFbm(b0); float3 g = float3(NxFbm(b0+e.xyy)-h0, NxFbm(b0+e.yxy)-h0, NxFbm(b0+e.yyx)-h0)/.09; s.normalWS = normalize(nw-TransformObjectToWorldDir(g+1e-5, false)*.30*(1-.7*far)*(1-.8*worked));
                s.emission = tint*i.color.a*(1.15+.35*sin(_Time.y*1.3+p.x*.4+p.z*.3))*(.7+.6*mid);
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
