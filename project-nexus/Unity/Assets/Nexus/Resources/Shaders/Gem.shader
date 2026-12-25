// A ball of clear matter: glass or amber. Light is bent at the surface, loses colour on its way through and gathers on the far side, which is what tells a clear ball from a
// see-through one. What stands inside (an insect, a cord) is an ordinary opaque mesh and is seen bent as well. One layer, no steps, about the price of a window pane.
Shader "Nexus/Gem"
{
    Properties
    {
        _Take ("Taken away per radius, r g b", Vector) = (.10,.42,1.6,0)
        _Body ("Own colour, w how milky", Color) = (.95,.55,.12,.12)
        [HDR] _Inner ("Light inside", Color) = (0,0,0,1)
        _Gem ("Bend, reflection, gather, waves", Vector) = (.66,1,1,.4)
        _State ("Reveal, hit, energy, heat", Vector) = (1,0,0,0)
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-30" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite On ZTest LEqual Cull Back Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "NexusCommon.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Take, _Body, _Inner, _Gem, _State;
            CBUFFER_END
            struct V2F { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; float3 normalWS : TEXCOORD1; float3 positionOS : TEXCOORD2; };
            V2F Vertex(float4 p : POSITION, float3 n : NORMAL) { V2F o; o.positionWS = TransformObjectToWorld(p.xyz); o.positionCS = TransformWorldToHClip(o.positionWS); o.normalWS = TransformObjectToWorldNormal(n); o.positionOS = p.xyz; return o; }

            half4 Fragment(V2F i) : SV_Target
            {
                NxOwnBody(i.positionCS.xy); float rev = _State.x; if (rev < .999) clip(rev*1.05-NxNoise(i.positionOS*30)-.001);
                float3 n = NxUnit(i.normalWS), v = GetWorldSpaceNormalizeViewDir(i.positionWS), p = i.positionWS; float r = max(length(TransformObjectToWorldDir(float3(1, 0, 0), false)), .01);
                // Waves of the melt: nothing blown or grown by hand is a perfect ball.
                float3 q = i.positionOS*5; float w = NxNoise(q)-.5, w2 = NxNoise(q.zxy*1.7+4)-.5; n = normalize(n+(float3(w, w2, -w)-n*dot(float3(w, w2, -w), n))*.12*_Gem.w);
                float eta = saturate(dot(n, v)), fr = .04+.96*pow(1-eta, 5); float2 uv = GetNormalizedScreenSpaceUV(i.positionCS);
                // The ray inside, where it leaves again, and how far it went: 2 cos of the inner angle, in radii.
                float3 inn = refract(-v, n, _Gem.x); float far = 2*saturate(-dot(inn, n)); float3 back = normalize(n+inn*far), leave = normalize(lerp(-v, inn, 1.6));
                float3 through = exp(-_Take.rgb*far*(.92+.3*w)); Light sun = GetMainLight(TransformWorldToShadowCoord(p+n*.05)); float shadow = lerp(.25, 1, sun.shadowAttenuation)*NxCloudShade(p); NxAmbient a = NxAmbientAt(p, n), b = NxAmbientAt(p, leave);
                // A ball turns the picture upside down. The screen only knows what is behind, so the middle shows that and the rim shows the surroundings.
                float3 around = GlossyEnvironmentReflection(leave, p, .12, 1, uv)*b.mirror; float3 seen = around;
                if (_NxQuality.x > .5)
                {
                    float2 off = mul((float3x3)UNITY_MATRIX_V, n).xy*(1-eta*.35); off.x *= _ScreenParams.y/_ScreenParams.x; float2 ruv = uv-off*r*.62/max(i.positionCS.w, .3);
                    float scene = LinearEyeDepth(SampleSceneDepth(ruv), _ZBufferParams); if (scene < i.positionCS.w-r*.2) ruv = uv; seen = lerp(around, SampleSceneColor(saturate(ruv)), smoothstep(.10, .55, eta));
                }
                float3 col = seen*through;
                float3 light = a.light+sun.color*shadow*a.sun*(.25+.35*saturate(dot(n, sun.direction)*.5+.5)); col = lerp(col, _Body.rgb*light, saturate(_Body.a*(.5+.5*far)));
                // Sunlight gathered on the side away from the sun, seen through the ball, and a bright line along the rim there.
                float g = saturate(dot(back, -sun.direction)), away = saturate(dot(n, -sun.direction)*.5+.5); col += sun.color*shadow*a.sun*through*(pow(g, 7)*.85+pow(g, 60)*3+pow(1-eta, 2.5)*away*.55)*_Gem.z;
                col += _Inner.rgb*(.25+pow(eta, 3))*(.75+.5*NxNoise(i.positionOS*4+_Time.y*.5));
                float3 refl = GlossyEnvironmentReflection(reflect(-v, n), p, .04, 1, uv)*a.mirror; col = lerp(col, refl, fr*_Gem.y); float3 h = normalize(v+sun.direction); col += sun.color*shadow*a.sun*(pow(saturate(dot(n, h)), 700)*9+pow(saturate(dot(n, h)), 80)*.10);
                float en = _State.z; if (en > .001) col += _Body.rgb*en*(pow(1-eta, 2)*2.4+.25);
                col += (_Body.rgb*.9+.25)*saturate(_State.y)*(.3+pow(1-eta, 2)*1.6); float3 em = 0; float me = 0, sm = 0; NxApplyAnomaly(p, n, col, me, sm, em); float alpha = _NxQuality.x > .5 ? 1 : saturate(.42+fr+_Body.a);
                return half4(NxFog(col+em, p)*alpha, alpha);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ZWrite On ZTest LEqual ColorMask 0 Cull Back
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "NexusCommon.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Take, _Body, _Inner, _Gem, _State;
            CBUFFER_END
            // Every second point lets the light through, so clear matter throws half a shadow.
            float4 Vertex(float4 p : POSITION, float3 n : NORMAL) : SV_POSITION { return NxShadowClip(TransformObjectToWorld(p.xyz), TransformObjectToWorldNormal(n)); }
            half4 Fragment(float4 c : SV_POSITION) : SV_Target { clip(frac((floor(c.x)+floor(c.y))*.5)-.25); return 0; }
            ENDHLSL
        }
    }
    Fallback Off
}
