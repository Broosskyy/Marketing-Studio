// Reflections in puddles and on wet ground: one screen quad that looks for flat wet ground in the depth picture and follows the mirrored ray through it. Only on while something is wet.
Shader "Nexus/Wet"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-60" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha ZWrite Off ZTest Always Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "NexusCommon.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareNormalsTexture.hlsl"
            float4 _WetSteps;   // steps of the ray, metres it reaches
            float4 Vertex(float4 p : POSITION) : SV_POSITION { return float4(p.xy, .5, 1); }

            float Depth(float2 uv) { return LinearEyeDepth(LOAD_TEXTURE2D_LOD(_CameraDepthTexture, uint2(uv*_CameraDepthTexture_TexelSize.zw), 0).r, _ZBufferParams); }
            half4 Fragment(float4 pixel : SV_POSITION) : SV_Target
            {
                float2 uv = GetNormalizedScreenSpaceUV(pixel); float raw = SampleSceneDepth(uv);
                #if UNITY_REVERSED_Z
                if (raw <= 0) return 0;
                #else
                if (raw >= 1) return 0; raw = lerp(UNITY_NEAR_CLIP_VALUE, 1, raw);
                #endif
                float3 n = SampleSceneNormals(uv); if (n.y < .96) return 0;
                float3 p = ComputeWorldSpacePosition(uv, raw, UNITY_MATRIX_I_VP), v = _WorldSpaceCameraPos-p; float away = length(v); v /= away; if (away > 90 || p.y < -4.3) return 0;
                float wet = _NxWeather.x*NxOpenSky(p); if (wet < .05) return 0;
                float puddle = NxPuddle(p.xz)*wet, film = wet*.30; float gloss = max(puddle, film);
                // Water in a puddle lies still, a film on stones breaks the picture up.
                float3 r3 = float3(NxNoise(float3(p.xz*9, 1)), 0, NxNoise(float3(p.xz*9, 6)))-.5; r3.y = 0; float3 m = normalize(float3(0, 1, 0)+r3*lerp(.10, .008, puddle));
                if (_NxWeather.w > .01) { float2 q = NxRipples(p.xz, _NxWeather.w)*saturate(1-away/28)*puddle; m = normalize(m+float3(q.x, 0, q.y)*.12); }
                float3 r = reflect(-v, m); r.y = abs(r.y); float fresnel = .03+.97*pow(1-saturate(dot(m, v)), 5); float strength = saturate(fresnel*lerp(.8, 1.7, puddle))*gloss; if (strength < .004) return 0;
                int steps = min((int)_WetSteps.x, 40); float t = .15+NxIgn(pixel.xy)*.25, grow = 1+3.4/steps, before = 0;
                [loop] for (int k = 0; k < steps; k++)
                {
                    float4 c = TransformWorldToHClip(p+r*t); if (c.w < .1) break; float2 at = c.xy/c.w*.5+.5;
                    #if UNITY_UV_STARTS_AT_TOP
                    at.y = 1-at.y;
                    #endif
                    if (any(at < 0) || any(at > 1)) break;
                    float d = c.w-Depth(at);
                    if (d > 0 && d < .25+t*.30)
                    {
                        // Halve the last step a few times, so upright edges stay straight.
                        float low = before, high = t; for (int j = 0; j < 4; j++) { float mid = (low+high)*.5; float4 e = TransformWorldToHClip(p+r*mid); float2 u = e.xy/e.w*.5+.5;
                            #if UNITY_UV_STARTS_AT_TOP
                            u.y = 1-u.y;
                            #endif
                            if (e.w-Depth(u) > 0) { high = mid; at = u; } else low = mid; }
                        float2 edge = smoothstep(0, .10, at)*smoothstep(0, .06, 1-at); return half4(min(SampleSceneColor(at), 8), strength*edge.x*edge.y*saturate((90-away)/30));
                    }
                    before = t; t = t*grow+.08; if (t > _WetSteps.y) break;
                }
                return 0;
            }
            ENDHLSL
        }
    }
    Fallback Off
}
