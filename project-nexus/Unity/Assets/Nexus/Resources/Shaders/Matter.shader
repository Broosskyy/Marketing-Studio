Shader "Nexus/Matter"
{
    Properties
    {
        _Color ("Colour", Color) = (1,1,1,1)
        _MainTex ("Albedo", 2D) = "white" {}
        [Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _MaskMap ("Metal, occlusion, height, smoothness", 2D) = "linearGrey" {}
        _GrassA ("Grass", 2D) = "white" {}
        [Normal] _GrassN ("Grass normal", 2D) = "bump" {}
        _EarthA ("Earth", 2D) = "white" {}
        [Normal] _EarthN ("Earth normal", 2D) = "bump" {}
        _RockA ("Rock", 2D) = "white" {}
        [Normal] _RockN ("Rock normal", 2D) = "bump" {}
        _BrickA ("Masonry", 2D) = "white" {}
        [Normal] _BrickN ("Masonry normal", 2D) = "bump" {}
        _WoodA ("Timber", 2D) = "white" {}
        [Normal] _WoodN ("Timber normal", 2D) = "bump" {}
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
            TEXTURE2D(_GrassA); TEXTURE2D(_GrassN); TEXTURE2D(_EarthA); TEXTURE2D(_EarthN); TEXTURE2D(_RockA); TEXTURE2D(_RockN); TEXTURE2D(_BrickA); TEXTURE2D(_BrickN); TEXTURE2D(_WoodA); TEXTURE2D(_WoodN); SAMPLER(sampler_GrassA); SAMPLER(sampler_GrassN);
            struct Three { float3 p, dx, dy, w; };
            // One picture from three sides. Sides that hardly count are left out.
            float3 Tint3(TEXTURE2D(t), Three q, float f)
            {
                float3 c = 0; q.p *= f; q.dx *= f; q.dy *= f;
                [branch] if (q.w.x > .02) c += q.w.x*SAMPLE_TEXTURE2D_GRAD(t, sampler_GrassA, q.p.zy, q.dx.zy, q.dy.zy).rgb;
                [branch] if (q.w.y > .02) c += q.w.y*SAMPLE_TEXTURE2D_GRAD(t, sampler_GrassA, q.p.xz, q.dx.xz, q.dy.xz).rgb;
                [branch] if (q.w.z > .02) c += q.w.z*SAMPLE_TEXTURE2D_GRAD(t, sampler_GrassA, q.p.xy, q.dx.xy, q.dy.xy).rgb;
                return c;
            }
            float3 Bump3(TEXTURE2D(t), Three q, float f)
            {
                float3 c = 0; q.p *= f; q.dx *= f; q.dy *= f;
                [branch] if (q.w.x > .02) { float2 n = UnpackNormal(SAMPLE_TEXTURE2D_GRAD(t, sampler_GrassN, q.p.zy, q.dx.zy, q.dy.zy)).xy; c += q.w.x*float3(0, n.y, n.x); }
                [branch] if (q.w.y > .02) { float2 n = UnpackNormal(SAMPLE_TEXTURE2D_GRAD(t, sampler_GrassN, q.p.xz, q.dx.xz, q.dy.xz)).xy; c += q.w.y*float3(n.x, 0, n.y); }
                [branch] if (q.w.z > .02) { float2 n = UnpackNormal(SAMPLE_TEXTURE2D_GRAD(t, sampler_GrassN, q.p.xy, q.dx.xy, q.dy.xy)).xy; c += q.w.z*float3(n.x, n.y, 0); }
                return c;
            }
            half4 Ground(NxVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); float edge; NxClipReveal(i.positionOS, edge); float3 no = NxUnit(TransformWorldToObjectDir(NxUnit(i.normalWS)));
                // uv.x names the chunk (see MatterMesh.Smooth), so everything runs on across its border. uv.y is the grain, vertex colour the tint and in alpha the glow.
                float code = round(i.uv.x), k = i.uv.y; Three q; q.p = i.positionOS+16*(float3(fmod(code, 64), fmod(floor(code/64), 64), floor(code/4096))-32); q.dx = ddx(i.positionOS); q.dy = ddy(i.positionOS);
                float3 w = abs(no); w *= w; w *= w; q.w = w/(w.x+w.y+w.z); float3 tint = pow(abs(i.color.rgb), 2.2), tex, bump = 0; bool fine = _NxQuality.w > .5; float gloss = .15, metal = 0;
                float near = saturate(1.25-length(_WorldSpaceCameraPos-i.positionWS)/16), broad = NxNoise(q.p*.09), spots = NxNoise(q.p*.31+9)*.6+NxNoise(q.p*1.7)*.4;
                [branch] if (k > 1.5)
                {
                    // Worked matter: masonry in courses, timber in boards, the rest even.
                    [branch] if (k < 2.5) { tex = Tint3(_BrickA, q, .5); if (fine) bump = Bump3(_BrickN, q, .5); gloss = .22; }
                    else if (k > 4.5) { tex = Tint3(_WoodA, q, .5); if (fine) bump = Bump3(_WoodN, q, .5); gloss = .3; }
                    else { tex = .62*lerp(.92, 1.06, spots); gloss = k > 3.5 ? .55 : .8; metal = k > 3.5 ? .85 : 0; }
                }
                else
                {
                    // Natural ground: grass, earth and rock change over in a ragged line and not in a soft gradient.
                    float r = k+(NxNoise(q.p*2.3)-.5)*.55; float grass = smoothstep(.38, .58, -r), rock = smoothstep(.38, .58, r), earth = 1-grass-rock; tex = 0;
                    [branch] if (grass > .01) { tex += grass*Tint3(_GrassA, q, .25); if (fine) bump += grass*Bump3(_GrassN, q, .25); }
                    [branch] if (earth > .01) { tex += earth*Tint3(_EarthA, q, .25); if (fine) bump += earth*Bump3(_EarthN, q, .25); }
                    // The large pattern of the rock only as a soft tone, its cracks small: as large ones they look like a puzzle.
                    [branch] if (rock > .01) { Three o = q; o.dx *= 9; o.dy *= 9; tex += rock*lerp(Tint3(_RockA, o, .1667), Tint3(_RockA, q, .53), .55); if (fine) bump += rock*(.5*Bump3(_RockN, o, .1667)+.65*Bump3(_RockN, q, .53)); }
                    // Close to the eye a second, finer layer. Divided by the mean of the texture, so that the colour stays.
                    [branch] if (near > .01 && rock < .9) tex *= lerp(1, grass > earth ? Tint3(_GrassA, q, 1.13)/float3(.67, .65, .46) : Tint3(_EarthA, q, 1.13)/.6, near*.55);
                    tint *= lerp(1, lerp(float3(1.08, 1.01, .92), float3(.90, .98, .97), smoothstep(.25, .75, broad)), .35+.65*grass); gloss = lerp(.14, .25, rock);
                }
                NxSurface s; s.albedo = tex*tint*lerp(.86, 1.06, spots); s.metallic = metal; s.smoothness = gloss; s.occlusion = 1; s.alpha = 1; s.coat = 0;
                s.normalWS = normalize(TransformObjectToWorldDir(normalize(no+bump*.9), false)); s.emission = tint*i.color.a*(1.15+.35*sin(_Time.y*1.3+q.p.x*.4+q.p.z*.3))*(.7+.6*spots);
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
