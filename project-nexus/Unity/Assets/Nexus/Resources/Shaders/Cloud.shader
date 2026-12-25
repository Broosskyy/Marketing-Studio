// A small cloud with a body. The fragment walks a ray through ten soft balls that melt into each other and are eaten away by noise, so it has depth, a sunlit crown, a dark belly and
// torn edges from every side. One layer over what stands behind it; what stands in it (the eyes) hides the vapour behind. Outside the balls the ray takes long steps.
Shader "Nexus/Cloud"
{
    Properties
    {
        [HDR] _Lit ("Sunny side", Color) = (1,.96,.9,1) _Shade ("Shaded side", Color) = (.30,.32,.52,1) _Storm ("Inside of the hood", Color) = (.05,.03,.12,1)
        [HDR] _Bolt ("Light inside", Color) = (0,0,0,1) [HDR] _Rim ("Edge", Color) = (.5,.6,1,1) _Face ("Hood: xyz, radius", Vector) = (0,0,0,.4) _Heart ("Light inside: xyz, reach", Vector) = (0,0,0,1)
        _Puff ("Density, tear, size of tear, sink", Vector) = (9,.16,3.4,0) _State ("Reveal, hit, energy, heat", Vector) = (1,0,0,0) _Cull ("Cull", Float) = 1 _Test ("Test", Float) = 8
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-5" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite Off ZTest [_Test] Cull [_Cull] Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "NexusCommon.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Lit, _Shade, _Storm, _Bolt, _Rim, _Face, _Heart, _Puff, _State; float _Cull, _Test;
            CBUFFER_END
            float4 _Ball[10];
            struct V2F { float4 positionCS : SV_POSITION; float3 w : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.w = TransformObjectToWorld(p.xyz); o.positionCS = TransformWorldToHClip(o.w); return o; }

            float Body(float3 p) { float d = 9; for (int i = 0; i < 10; i++) { float e = length(p-_Ball[i].xyz)-_Ball[i].w, k = .10, h = max(k-abs(d-e), 0)/k; d = min(d, e)-h*h*k*.25; } return d; }
            float Tear(float3 p) { float3 q = (p-_Heart.xyz)*_Puff.z; q.y -= _Time.y*.16; return NxNoise(q)*.62+NxNoise(q*2.3+5.1)*.38; }

            // The skin with its billows: small round heads on the large puffs.
            float Skin(float3 p) { float3 q = (p-_Heart.xyz)*_Puff.z*1.7; q.y -= _Time.y*.16; return Body(p)-abs(NxNoise(q)-.5)*.17-abs(NxNoise(q*2.1+3.3)-.5)*.08; }
            half4 Fragment(V2F i) : SV_Target
            {
                float3 o = _WorldSpaceCameraPos, dir = i.w-o; float far = length(dir); dir /= far;
                // Where the ray meets the ball around the whole figure (centre and size stand in the matrix).
                float3 c = TransformObjectToWorld(float3(0, 0, 0)), oc = o-c; float R = length(TransformObjectToWorldDir(float3(1, 0, 0), false)), b = dot(oc, dir), disc = b*b-dot(oc, oc)+R*R; if (disc <= 0) discard; disc = sqrt(disc); float t = max(-b-disc, .05), end = -b+disc;
                float2 uv = GetNormalizedScreenSpaceUV(i.positionCS); if (_Test > 7) { float scene = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams)/max(dot(dir, -UNITY_MATRIX_V[2].xyz), .1); end = min(end, scene); } if (end <= t) discard;
                Light sun = GetMainLight(); float3 L = sun.direction; NxAmbient up = NxAmbientAt(c, float3(0, 1, 0)), side = NxAmbientAt(c, -dir), down = NxAmbientAt(c, float3(0, -1, 0));
                t += NxHash(i.positionCS.xy+_NxDither.y)*.03; float cover = 0, rev = saturate(_State.x); float3 col = 0; float forward = pow(saturate(dot(dir, L)), 6); int most = _NxQuality.w > .5 ? 34 : 20; float first = 0; float3 hit = 0;
                [loop] for (int s = 0; s < most; s++)
                {
                    if (t >= end || cover > .985) break; float3 p = o+dir*t; float d = Body(p); if (d > .12) { t += d-.06; continue; }
                    float n = Tear(p), edge = d+(n-.30)*_Puff.y*1.7+(1-rev)*(.25+n*.75); float dens = saturate(-edge*18); float walk = clamp(abs(edge)*.6, .028, .10);
                    if (dens > .002)
                    {
                        // The sun has to come through what lies between: one look toward it is enough.
                        float ds = Body(p+L*.24)+(n-.5)*_Puff.y, lit = saturate(.42+ds*2.6)*saturate(.62+.38*L.y+(p.y-c.y)*.45/R+.3); lit *= lit*(3-2*lit); float deep = saturate(-d*4.5);
                        float3 amb = lerp(down.light, up.light, saturate((p.y-c.y)/R*.9+.5)); float3 e = lerp(_Shade.rgb, _Lit.rgb, lit)*(sun.color*sun.distanceAttenuation*side.sun*lit*.78+amb*1.05)+_Shade.rgb*amb*.25;
                        // The hood: storm inside, fair weather outside.
                        float hood = smoothstep(1.12, .62, length((p-_Face.xyz)*float3(1, 1.18, 1))/max(_Face.w, .01)); e = lerp(e, _Storm.rgb*(amb*1.4+.12)+_Bolt.rgb*.05, hood*.96);
                        float thin = 1-deep; e += _Rim.rgb*thin*thin*(.20+1.5*forward)*(1-hood); float g = length(p-_Heart.xyz)/max(_Heart.w, .01); e += _Bolt.rgb*exp(-g*g*2.2)*(.35+1.3*n*n); e += (_Lit.rgb*.8+.2)*saturate(_State.y);
                        // A small storm lives in it: every now and then one jagged thread of light runs through the vapour.
                        float beat = _Time.y*.8, on = saturate(1-frac(beat)*3.2); float3 z = (p-_Heart.xyz)*2.1+floor(beat*(on > .5 ? 6 : 1))*3.71; float vein = smoothstep(.017, .002, abs(NxNoise(z)-.5+(NxNoise(z*4.3+1.7)-.5)*.30)); e += float3(3.2, 4.4, 8.5)*vein*deep*(on*1.5+dot(_Bolt.rgb, .16));
                        float a = 1-exp(-dens*_Puff.x*walk*2.2); col += e*a*(1-cover); if (first <= 0) first = t; cover += a*(1-cover); if (cover > .30 && hit.x == 0) hit = p;
                    }
                    t += walk;
                }
                if (cover < .004) discard;
                // Form: one normal where the eye meets it. It rounds the puffs, darkens the folds between them and draws a fine bright line along the outline.
                if (hit.x != 0)
                {
                    const float2 h = float2(.040, 0); float d0 = Skin(hit); float3 N = normalize(float3(Skin(hit+h.xyy), Skin(hit+h.yxy), Skin(hit+h.yyx))-d0+1e-5); float open = saturate(Body(hit+N*.20)/.17); float wrap = saturate(dot(N, L)*.62+.38); float edge = pow(1-saturate(dot(N, -dir)), 3.2);
                    float hood = smoothstep(1.12, .62, length((hit-_Face.xyz)*float3(1, 1.18, 1))/max(_Face.w, .01)); col = lerp(col*lerp(float3(.52, .56, .80), 1.18, wrap)*lerp(float3(.50, .50, .72), 1, open), col, hood); col += (_Lit.rgb*(sun.color*side.sun*.55+up.light*.9)+_Rim.rgb*.35)*edge*.75*cover*open;
                }
                col = NxFog(col/max(cover, 1e-3), o+dir*max(first, .1))*cover; return half4(col, cover);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
