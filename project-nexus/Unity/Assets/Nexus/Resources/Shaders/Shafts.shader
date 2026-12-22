// Light shafts: walks along the view ray and asks the sun's shadow map how much light arrives. One quad in front of the camera, before all other transparent things.
Shader "Nexus/Shafts"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-40" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Blend One One ZWrite Off ZTest Always Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "NexusCommon.hlsl"
            float4 _NxShafts;   // strength, steps, length in metres, how much the light looks forward

            struct V2F { float4 positionCS : SV_POSITION; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.positionCS = float4(p.xy, .5, 1); return o; }

            half4 Fragment(V2F i) : SV_Target
            {
                int steps = min((int)_NxShafts.y, 32); if (steps < 1 || _NxShafts.x <= .001) return 0;
                float2 uv = GetNormalizedScreenSpaceUV(i.positionCS); float raw = SampleSceneDepth(uv);
                #if !UNITY_REVERSED_Z
                raw = lerp(UNITY_NEAR_CLIP_VALUE, 1, raw);
                #endif
                float3 at = ComputeWorldSpacePosition(uv, raw, UNITY_MATRIX_I_VP), eye = _WorldSpaceCameraPos, ray = at-eye; float far = length(ray); ray /= max(far, 1e-3); float len = min(far, _NxShafts.z);
                float g = _NxShafts.w, c = dot(ray, _MainLightPosition.xyz), phase = (1-g*g)/pow(max(1+g*g-2*g*c, 1e-3), 1.5)*.25+.10;
                float jitter = NxIgn(i.positionCS.xy), sum = 0, before = 0;
                [loop] for (int k = 0; k < steps; k++)
                {
                    // Steps grow with the distance, so near shafts stay sharp.
                    float t = (k+jitter)/steps; t = t*t*.7+t*.3; float d = t*len, width = d-before; before = d; float3 p = eye+ray*d;
                    float density = _NxFogParams.x*exp(-max(p.y-_NxFogParams.z, -10)*max(_NxFogParams.y, .004)*4)+_NxMist.x*.35*exp(-max(p.y-_NxMist.z, -4)*max(_NxMist.y, .01));
                    float light = MainLightRealtimeShadow(TransformWorldToShadowCoord(p)); sum += light*density*width;
                }
                float3 col = _MainLightColor.rgb*sum*phase*_NxShafts.x*.35; return half4(min(col, .7), 0);
            }
            ENDHLSL
        }
    }
}
