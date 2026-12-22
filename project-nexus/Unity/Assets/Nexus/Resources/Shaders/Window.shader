Shader "Nexus/Window"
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
            #pragma fragment Rooms
            #define NX_WORLD
            #include "Nexus.hlsl"
            // One UV unit is one room. The view ray is intersected with the box behind the pane.
            half4 Rooms(NxVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); float3 n = normalize(i.normalWS);
                float3 t = normalize(i.tangentWS.xyz), b = cross(n, t)*i.tangentWS.w; float2 id = floor(i.uv), f = frac(i.uv); float rnd = NxHash(id+floor(i.positionWS.xz*.02)), rnd2 = NxHash(id*1.7+9);
                float3 d = float3(-dot(v, t), -dot(v, b), -dot(v, n)); d.z = min(d.z, -1e-3); d.xy /= float2(4, 3.5); d.z /= 4; // room is 4 x 3.5 x 4 m, the ray enters along -n
                d.z = -d.z; float3 o = float3(f, 0), inv = 1/(abs(d) < 1e-4 ? 1e-4 : d); float3 k = max((0-o)*inv, (1-o)*inv); float dist = min(k.x, min(k.y, k.z)); float3 h = o+d*dist;
                float3 wall = lerp(float3(.62, .52, .42), lerp(float3(.45, .55, .52), float3(.66, .42, .32), step(.5, rnd2)), step(.4, rnd));
                float3 col; if (dist == k.z) { col = wall; float2 q = h.xy; float pic = step(abs(q.x-.5), .22)*step(abs(q.y-.58), .16); col = lerp(col, float3(.18, .13, .10)+rnd*.3, pic); col = lerp(col, float3(.22, .16, .12), step(q.y, .28)*step(abs(q.x-.3-rnd*.4), .22)); }
                else if (dist == k.y) col = h.y > .5 ? float3(.8, .76, .7) : float3(.30, .20, .13)*(.8+.2*step(.5, frac(h.x*8))); else col = wall*.8;
                float lampOn = step(lerp(.72, .35, _NxWeather.z), rnd); float3 lampP = float3(.5, .92, .5); float lamp = lampOn/(1+14*dot(h-lampP, h-lampP)); col *= .05+lamp*float3(1.5, 1.05, .62)*lerp(.8, 2.4, _NxWeather.z)+.16*(1-_NxWeather.z)*(1-h.z)*saturate(_NxSunDir.y+.3);
                float curtain = step(.62, rnd2)*step(abs(f.x-.5), .5)*step(.36*rnd+.10, abs(f.x-.5)); col = lerp(col, float3(.72, .62, .48)*(.10+.12*(1-_NxWeather.z)+lampOn*.25)*(.8+.2*sin(f.x*90)), curtain*.9);
                NxSurface s; s.albedo = float3(.02, .025, .028); s.metallic = 0; s.smoothness = .96; s.occlusion = i.color.r; s.alpha = 1; s.coat = 0; s.emission = col; s.normalWS = normalize(n+(NxNoise(i.positionWS*.8)-.5)*.018);
                float fr = pow(1-saturate(dot(n, v)), 4); s.emission *= 1-fr; s.metallic = .10+fr*.5; s.albedo = lerp(s.albedo, float3(.55, .62, .66), s.metallic);
                NxApplyAnomaly(i.positionWS, n, s.albedo, s.metallic, s.smoothness, s.emission);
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
            #define NX_WORLD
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
            #define NX_WORLD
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
            #define NX_WORLD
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
