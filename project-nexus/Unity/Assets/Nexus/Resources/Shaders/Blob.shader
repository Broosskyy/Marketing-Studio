// Body of a liquid being: up to twelve drops that melt into each other, found by a ray through their box. Thickness decides colour, so the middle is dark and the
// rims are bright. What is behind and inside is seen refracted. Costs about as many steps per pixel as the reflections of the canal, only on the pixels of its box.
Shader "Nexus/Blob"
{
    Properties
    {
        _Deep ("Deep", Color) = (.035,.17,.20,1)
        _Thin ("Thin", Color) = (.38,.74,.70,1)
        _Melt ("Melt in metres", Float) = .17
        _Glow ("Light inside, w strength", Vector) = (0,0,0,0)
        _Low ("Box low", Vector) = (0,0,0,0)
        _High ("Box high", Vector) = (0,0,0,0)
        _State ("Reveal, hit, energy, heat", Vector) = (1,0,0,0)
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-40" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite Off ZTest Always Cull Front Blend One Zero
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "NexusCommon.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Deep, _Thin, _Glow, _Low, _High, _State; float _Melt;
            CBUFFER_END
            float4 _Blobs[12]; float4 _Rings[3];

            struct V2F { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.positionWS = TransformObjectToWorld(p.xyz); o.positionCS = TransformWorldToHClip(o.positionWS); return o; }

            float Map(float3 p)
            {
                float d = 1e3; [unroll] for (int k = 0; k < 12; k++) { float s = length(p-_Blobs[k].xyz)-_Blobs[k].w, h = max(_Melt-abs(d-s), 0)/_Melt; d = min(d, s)-h*h*_Melt*.25; }
                return d;
            }
            // Fine waves and the rings of a hit lie on the surface, they never change the way of the ray.
            float Skin(float3 p)
            {
                float k = _Melt/.17, h = NxNoise(p*(7/k)+float3(0, -_Time.y*.8, 0))*.010*k+NxNoise(p*(17/k)-float3(_Time.y*.6, 0, 0))*.0035*k;
                [unroll] for (int i = 0; i < 3; i++) if (_Rings[i].w > 0) { float r = length(p-_Rings[i].xyz), t = 1-_Rings[i].w; h += sin((r-t*1.5*k)*42/k)*exp(-abs(r-t*1.5*k)*7/k)*_Rings[i].w*.022*k; }
                return Map(p)-h;
            }
            float3 Normal(float3 p) { float2 e = float2(.006*_Melt/.17, 0); return NxUnit(float3(Skin(p+e.xyy)-Skin(p-e.xyy), Skin(p+e.yxy)-Skin(p-e.yxy), Skin(p+e.yyx)-Skin(p-e.yyx))); }

            half4 Fragment(V2F i) : SV_Target
            {
                float3 o = _WorldSpaceCameraPos, d = normalize(i.positionWS-o); float3 a = (_Low.xyz-o)/d, b = (_High.xyz-o)/d, lo = min(a, b), hi = max(a, b); float t = max(max(lo.x, max(lo.y, lo.z)), .01), far = min(hi.x, min(hi.y, hi.z));
                float2 uv = GetNormalizedScreenSpaceUV(i.positionCS); float forward = dot(d, -UNITY_MATRIX_V[2].xyz), scene = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams)/max(forward, .01); float s = 1; bool hit = false;
                [loop] for (int k = 0; k < 44; k++) { s = Map(o+d*t); if (s < .0012*t) { hit = true; break; } t += s*.92; if (t > far) break; }
                if (!hit) discard;
                float3 p = o+d*t;
                // Something solid in front of the body hides it, something solid inside is seen through it.
                if (scene < t-.004) discard;
                float3 n = Normal(p), v = -d; float eta = saturate(dot(n, v));
                // How much water lies behind this point.
                float thick = 0, stride = _Melt*.62; float3 inn = refract(d, n, 1/1.25); if (dot(inn, inn) < .1) inn = d; [loop] for (int q = 1; q <= 9; q++) { float3 at = p+inn*stride*q; if (Map(at) < 0) thick += stride; else if (q > 1) break; }
                float solid = scene-t; thick = min(thick, max(solid, 0)+.02);
                float2 bend = mul((float3x3)UNITY_MATRIX_V, n).xy*-.055*saturate(thick*4)/max(1, t*.35); float2 ruv = uv+bend*float2(1, -1); float back = LinearEyeDepth(SampleSceneDepth(ruv), _ZBufferParams)/max(forward, .01); if (back < t) ruv = uv;
                Light sun = GetMainLight(TransformWorldToShadowCoord(p+n*.05)); float shadow = sun.shadowAttenuation*NxCloudShade(p); float3 sky = SampleSH(float3(0, 1, 0)), light = sky*.75+sun.color*(.20+.30*saturate(dot(n, sun.direction)))*shadow; float k1 = _Melt/.17;
                float3 through = exp(-thick/k1*float3(4.6, 1.9, 1.7)), body = lerp(_Thin.rgb, _Deep.rgb, saturate(thick/k1*1.7))*light; float3 under = _NxQuality.x > .5 ? SampleSceneColor(ruv) : body; float3 col = under*through+body*(1-through);
                // Light from inside: it reaches the skin the better the closer it is.
                float3 g = _Glow.xyz-p; float gd = length(g)/k1; col += float3(1, .62, .26)*_Glow.w*exp(-gd*5.5)*(.35+.65*saturate(1-dot(n, v)));
                // Sun through a thin rim.
                float rim = pow(1-eta, 3); col += _Thin.rgb*sun.color*rim*saturate(dot(d, sun.direction)*.6+.55)*.30*shadow+_Thin.rgb*sky*rim*.35;
                float fr = .025+.975*pow(1-eta, 5); col = lerp(col, GlossyEnvironmentReflection(reflect(d, n), p, .06, 1, uv), fr*.85); float3 h = normalize(v+sun.direction); col += sun.color*(pow(saturate(dot(n, h)), 420)*7+pow(saturate(dot(n, h)), 60)*.12)*shadow; col += _State.y*.25*_Thin.rgb;
                float3 em = 0; float me = 0, sm = 0; NxApplyAnomaly(p, n, col, me, sm, em); return half4(NxFog(col+em, p), 1);
            }
            ENDHLSL
        }
    }
}
