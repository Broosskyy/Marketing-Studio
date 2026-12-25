// Ground of Harrenmark. A map over the whole land says how far it is to the edge of a path, a cobbled street, a wheat field or bare earth,
// so the borders stay sharp although the map is coarse. Slopes turn to rock, projected from the sides. Vertex colour: R shade, G forest floor, B dryness, A mountains.
Shader "Nexus/Ground"
{
    Properties
    {
        _Color ("Colour", Color) = (1,1,1,1)
        _MainTex ("Map: path, cobble, wheat, earth", 2D) = "black" {}
        _BumpMap ("unused", 2D) = "bump" {}
        _MaskMap ("unused", 2D) = "linearGrey" {}
        _GrassA ("Meadow, height in alpha", 2D) = "grey" {}
        [Normal] _GrassN ("Meadow normal", 2D) = "bump" {}
        _PathA ("Path", 2D) = "grey" {}
        [Normal] _PathN ("Path normal", 2D) = "bump" {}
        _CobbleA ("Cobbles", 2D) = "grey" {}
        [Normal] _CobbleN ("Cobbles normal", 2D) = "bump" {}
        _RockA ("Rock", 2D) = "grey" {}
        [Normal] _RockN ("Rock normal", 2D) = "bump" {}
        _FieldA ("Field", 2D) = "grey" {}
        [Normal] _FieldN ("Field normal", 2D) = "bump" {}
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
            #pragma fragment Land
            #define NX_WORLD
            #include "Nexus.hlsl"
            TEXTURE2D(_GrassA); TEXTURE2D(_GrassN); TEXTURE2D(_PathA); TEXTURE2D(_PathN); TEXTURE2D(_CobbleA); TEXTURE2D(_CobbleN); TEXTURE2D(_RockA); TEXTURE2D(_RockN); TEXTURE2D(_FieldA); TEXTURE2D(_FieldN);
            #define TAP(t, uv) SAMPLE_TEXTURE2D(t, sampler_MainTex, uv)
            // Weight of a layer from the distance in the map. The heights of both textures decide the last hand's breadth, so grass grows between the stones.
            float Edge(float map, float h, float under, float soft) { return smoothstep(-soft, soft, (map-.5)*8+(h-.5)*.9-(under-.5)*.6); }
            half4 Land(NxVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS), n = NxUnit(i.normalWS), p = i.positionWS; p.z -= 4000; float2 q = p.xz; float away = distance(_WorldSpaceCameraPos, i.positionWS);
                float inside = step(0, i.uv.x)*step(i.uv.x, 1)*step(0, i.uv.y)*step(i.uv.y, 1); float4 map = TAP(_MainTex, i.uv)*inside; float wood = i.color.g, dry = i.color.b, far = i.color.a;
                // Meadow: two sizes against the repetition, large patches of another green.
                float4 g = TAP(_GrassA, q*.21), g2 = TAP(_GrassA, q.yx*.037+.3); float big = NxNoise(float3(q*.021, 2)), mid = NxNoise(float3(q*.13, 5));
                float3 lush = float3(.080, .140, .034), hay = float3(.185, .180, .068), floor_ = float3(.110, .092, .045);
                float3 col = lerp(lush, hay, saturate(dry*.9+big*.8-.75+mid*.25)); col = lerp(col, floor_*(.8+.5*mid), saturate(wood*1.5-.25+(mid-.5)*.5)*.85); col *= g.rgb*1.25*lerp(1, g2.rgb*1.3, .6)*lerp(.82, 1.1, mid);
                float h = g.a, smooth_ = .16; float3 t = UnpackNormalScale(TAP(_GrassN, q*.21), .55*saturate(1.4-away/90));
                // Clover and earth, wheat
                float2 fq = float2(q.x*.8776+q.y*.4794, -q.x*.4794+q.y*.8776); float4 f = TAP(_FieldA, fq*.25); float fw = Edge(map.a, f.a, h, .35); col = lerp(col, float3(.21, .135, .075)*f.rgb*1.3, fw); h = lerp(h, f.a, fw); t = lerp(t, UnpackNormalScale(TAP(_FieldN, fq*.25), 1), fw);
                float ww = Edge(map.b, f.a, h, .45); float wave = NxNoise(float3(fq.x*.9, fq.y*.12, 3))*.5+NxNoise(float3(q*.35, 7))*.5; float3 corn = lerp(float3(.40, .265, .075), float3(.60, .43, .15), wave)*lerp(1, f.rgb*1.25, .6); col = lerp(col, corn, ww); h = lerp(h, f.a, ww);
                float4 d = TAP(_PathA, q*.29); float dw = Edge(map.r, d.a, h, .30); col = lerp(col, float3(.25, .18, .108)*d.rgb*1.25*lerp(.8, 1.12, mid), dw); h = lerp(h, d.a, dw); t = lerp(t, UnpackNormalScale(TAP(_PathN, q*.29), 1), dw);
                float4 c = TAP(_CobbleA, q*.50); float cw = Edge(map.g, c.a, h, .22); float grime = smoothstep(.55, .8, NxNoise(float3(q*.45, 9))*.6+mid*.5); float3 stone = float3(.265, .238, .20)*c.rgb*1.25*lerp(.82, 1.1, NxNoise(float3(q*.8, 11))); stone = lerp(stone, float3(.13, .16, .055), grime*saturate(1.1-c.a*1.5)*.9); col = lerp(col, stone, cw); h = lerp(h, c.a, cw); t = lerp(t, UnpackNormalScale(TAP(_CobbleN, q*.50), 1.1), cw); smooth_ = lerp(smooth_, .30+.15*c.a, cw);
                // Banks: wet sand and silt just above the water, dark below.
                float level = i.positionWS.y+(mid-.5)*.5; float bank = smoothstep(1.05, .45, level)*(1-far)*saturate(1-cw); col = lerp(col, float3(.25, .20, .125)*d.rgb*1.2, bank*.85); float wet = smoothstep(.40, .02, level)*(1-far); col *= lerp(1, .55, wet); smooth_ = lerp(smooth_, .62, wet*.8);
                float3 N = normalize(float3(n.xz+t.xy*n.y, n.y*max(t.z, .1)).xzy);
                // Rock where nothing holds on
                float slope = 1-n.y; float rw = smoothstep(.27-.17*far, .42-.20*far, slope+(NxNoise(p*.35)-.5)*.16+(1-h)*.04)*saturate(1-cw-dw*.8);
                if (rw > .004)
                {
                    float3 b = pow(abs(n), 4); b /= b.x+b.y+b.z; float s = .11; float4 rx = TAP(_RockA, p.zy*s), ry = TAP(_RockA, p.xz*s), rz = TAP(_RockA, p.xy*s); float4 r = rx*b.x+ry*b.y+rz*b.z; float3 a = UnpackNormalScale(TAP(_RockN, p.zy*s), 1.3), k = UnpackNormalScale(TAP(_RockN, p.xy*s), 1.3), o = UnpackNormalScale(TAP(_RockN, p.xz*s), 1.3);
                    float3 rn = normalize(float3(0, a.y, a.x)*b.x+float3(o.x, 0, o.y)*b.y+float3(k.x, k.y, 0)*b.z+n); float band = NxNoise(float3(p.xz*.03, p.y*.55)); float3 gray = lerp(float3(.26, .235, .19), float3(.42, .385, .31), band)*r.rgb*1.3; float moss = smoothstep(.45, .75, n.y+(mid-.5)*.5+(.5-r.a)*.3); gray = lerp(gray, col*.8, moss*.75*(1-far)); gray = lerp(gray, float3(.20, .205, .215)*r.rgb*1.5*lerp(.75, 1.15, band), far);
                    col = lerp(col, gray, rw); N = normalize(lerp(N, rn, rw)); smooth_ = lerp(smooth_, .22, rw); h = lerp(h, r.a, rw);
                }
                float drift = NxNoise(float3(q*.034, 4))*.6+NxNoise(float3(q*.11, 6))*.4; float snow = far*smoothstep(235, 330, i.positionWS.y+(big-.5)*90+(drift-.5)*150+n.y*60)*smoothstep(.58, .80, n.y+(drift-.5)*.22); col = lerp(col, float3(.80, .85, .92), snow); col = lerp(col, float3(.13, .16, .10), far*(1-snow)*(1-rw)*.55);
                NxSurface s; s.albedo = col*lerp(.62, 1, i.color.r)*_Color.rgb; s.metallic = 0; s.smoothness = smooth_; s.occlusion = i.color.r*lerp(.55, 1, saturate(h*1.6))*lerp(1, .8, wood); s.alpha = 1; s.coat = 0; s.emission = 0; s.normalWS = N;
                float wetness = _NxWeather.x*saturate(.35+n.y); if (wetness > .001) { float lv = NxNoise(float3(q*.35, 3))*.75+NxNoise(float3(q*1.3, 8))*.25, puddle = smoothstep(.70-.16*_NxWeather.x, .78-.16*_NxWeather.x, lv+(.5-h)*.1)*step(.96, n.y)*max(cw, dw); s.albedo *= 1-.4*wetness; s.smoothness = lerp(s.smoothness, lerp(.55, .97, puddle), wetness*lerp(.6, 1, puddle)); s.normalWS = normalize(lerp(s.normalWS, n, puddle*wetness)); }
                NxApplyAnomaly(i.positionWS, n, s.albedo, s.metallic, s.smoothness, s.emission);
                half4 o4 = NxLight(i, s, v); o4.rgb = NxFog(o4.rgb, i.positionWS); return o4;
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
            #pragma fragment LandNormals
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #define NX_WORLD
            #include "Nexus.hlsl"
            half4 LandNormals(NxVaryings i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); return half4(NxUnit(i.normalWS), 0); }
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
