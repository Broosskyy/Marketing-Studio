// Canal and harbour. Depth colour, refraction, foam, reflections from the picture itself with the probe as fallback, lamps, rain rings.
Shader "Nexus/Water"
{
    Properties
    {
        _Color ("Deep", Color) = (.05,.24,.26,1)
        _Shallow ("Shallow", Color) = (.16,.52,.48,1)
        _Wave ("Height, scale, speed, foam", Vector) = (.9,.55,1,1)
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-50" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite On
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #include "NexusCommon.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Color, _Shallow, _Wave;
            CBUFFER_END

            struct V2F { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION)
            {
                V2F o; float3 w = TransformObjectToWorld(p.xyz); w.y += (sin(_Time.y*.9+w.x*.13)+sin(_Time.y*.7+w.z*.17))*.05*(1+_NxWeather.y); o.positionWS = w; o.positionCS = TransformWorldToHClip(w); return o;
            }

            float Height(float2 p)
            {
                // Every octave is turned against the last one, otherwise the grid of the noise shows in the reflections.
                float t = _Time.y*_Wave.z; p += float2(sin(p.y*.31+t*.3), sin(p.x*.27-t*.25))*.35; float2 a = float2(p.x*.80-p.y*.60, p.x*.60+p.y*.80)*_Wave.y, b = float2(p.x*.39+p.y*.92, p.y*.39-p.x*.92)*_Wave.y*2.9, c = float2(p.x*.96-p.y*.28, p.x*.28+p.y*.96)*_Wave.y*8.7;
                float h = NxNoise(float3(a+t*.25, t*.35))*.55+NxNoise(float3(b-t*.35, t*.5+5))*.30; if (_NxQuality.z > .5) h += NxNoise(float3(c+t*.5, t*.8))*.10; return h;
            }

            // Looks for the mirror image in the picture that is already drawn. w is how far to trust it.
            float4 Mirror(float3 p, float3 r, float2 pixel)
            {
                int steps = min((int)_NxQuality.y, 40); if (steps < 1 || _NxQuality.x < .5) return 0;
                float2 dim = _CameraDepthTexture_TexelSize.zw; float t = .35+NxIgn(pixel)*.3, grow = 1+3.2/steps;
                [loop] for (int k = 0; k < steps; k++)
                {
                    float3 q = p+r*t; float4 c = TransformWorldToHClip(q); if (c.w < .1) break; float2 uv = c.xy/c.w*.5+.5;
                    #if UNITY_UV_STARTS_AT_TOP
                    uv.y = 1-uv.y;
                    #endif
                    if (any(uv < 0) || any(uv > 1)) break;
                    float scene = LinearEyeDepth(LOAD_TEXTURE2D_LOD(_CameraDepthTexture, uint2(uv*dim), 0).r, _ZBufferParams), d = c.w-scene;
                    if (d > 0 && d < .4+t*.35) { float2 e = smoothstep(0, .12, uv)*smoothstep(0, .12, 1-uv); return float4(SampleSceneColor(uv), e.x*e.y); }
                    t = t*grow+.12;
                }
                return 0;
            }

            half4 Fragment(V2F i) : SV_Target
            {
                float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); float2 p = i.positionWS.xz, uv = GetNormalizedScreenSpaceUV(i.positionCS); float away = distance(_WorldSpaceCameraPos, i.positionWS), far = saturate(1-away/400);
                float e = .12, h = Height(p), power = _Wave.x*(.7+_NxWeather.y*.8)*far; float3 n = float3((h-Height(p+float2(e, 0)))*power, e*1.6, (h-Height(p+float2(0, e)))*power);
                if (_NxQuality.z > .5 && _NxWeather.w > .01 && away < 40) { float2 r = NxRipples(p, _NxWeather.w)*(1-away/40); n.xz += r*.05; }
                n = normalize(n); float self = LinearEyeDepth(i.positionCS.z, _ZBufferParams), deep = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams)-self; float2 ruv = uv+n.xz*.05*saturate(deep)/(1+away*.05); float scene = LinearEyeDepth(SampleSceneDepth(ruv), _ZBufferParams);
                if (scene < self) { ruv = uv; scene = deep+self; }
                float depth = max(scene-self, 0); Light sun = GetMainLight(TransformWorldToShadowCoord(i.positionWS)); sun.shadowAttenuation *= NxCloudShade(i.positionWS);
                NxAmbient ambient = NxAmbientAt(i.positionWS, float3(0, 1, 0));
                // Red dies first in water, so the ground turns green before it disappears.
                float3 light = ambient.light*.55+sun.color*.22*sun.shadowAttenuation, body = lerp(_Shallow.rgb, _Color.rgb, saturate(depth*.22))*light, through = exp(-depth*float3(.95, .42, .36));
                float3 under = _NxQuality.x > .5 ? SampleSceneColor(ruv) : _Shallow.rgb*light*.7; float3 col = under*through+body*(1-through);
                float crest = saturate((h-.52)*3)*saturate(dot(-v, _NxSunDir.xyz)*.5+.5); col += _Shallow.rgb*sun.color*crest*.10*sun.shadowAttenuation;
                float fr = .02+.98*pow(1-saturate(dot(n, v)), 5); float3 r = reflect(-v, n); r.y = abs(r.y); float3 refl = GlossyEnvironmentReflection(r, i.positionWS, .04, 1, uv)*ambient.mirror; float4 mirror = Mirror(i.positionWS, r, i.positionCS.xy); refl = lerp(refl, mirror.rgb, mirror.w); col = lerp(col, refl, fr);
                float3 half_ = normalize(v+sun.direction); col += sun.color*pow(saturate(dot(n, half_)), 900)*14*sun.shadowAttenuation;
                #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = NxInputData(i.positionWS, i.positionCS, n, v); uint count = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(count)
                    Light lamp = GetAdditionalLight(lightIndex, i.positionWS); float3 g = normalize(v+lamp.direction); col += lamp.color*lamp.distanceAttenuation*(pow(saturate(dot(n, g)), 260)*3+_Shallow.rgb*.04);
                LIGHT_LOOP_END
                #endif
                // Foam: a lace at the banks that breathes with the waves, and white caps in a storm.
                float lace = NxNoise(float3(p*3+h*2, _Time.y*.6))*.6+NxNoise(float3(p*8-h, _Time.y*.4+4))*.4, edge = saturate(1-depth/(.45+.25*sin(_Time.y*.8+h*6))), foam = smoothstep(1-edge*.75, 1.12-edge*.75, lace+.18)*saturate(depth*30);
                foam = max(foam, smoothstep(.70, .80, h+lace*.12)*_NxWeather.y*.7*far)*_Wave.w; col = lerp(col, .85*(light*1.6+sun.color*.12*sun.shadowAttenuation), saturate(foam)*.8);
                float3 em = 0; float me = 0, sm = 0; NxApplyAnomaly(i.positionWS, float3(0, 1, 0), col, me, sm, em); return half4(NxFog(col+em, i.positionWS), 1);
            }
            ENDHLSL
        }
    }
}
