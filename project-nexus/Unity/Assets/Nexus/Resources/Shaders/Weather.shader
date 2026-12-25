// Everything that falls or drifts, without a particle system: every quad of one mesh finds its own place in a box that moves with the camera and wraps around.
// _Mode.x: 0 rain, 1 splashes on the ground, 2 leaves, 3 pollen and dust, 4 snow, 5 fireflies, 6 sparks. Nothing falls below a roof, see the roof map of Weather.cs.
Shader "Nexus/Weather"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-5" "RenderPipeline"="UniversalPipeline" "IgnoreProjector"="True" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "NexusCommon.hlsl"
            float4 _Mode;                           // kind, share of the quads that are shown, size, clock of the fall
            float4 _Box;                            // size of the box, w height of its middle over the camera
            float4 _Way;                            // where everything has moved to, metres
            float4 _Slant;                          // velocity, for the direction of the streaks
            float4 _TintA, _TintB;

            struct V2F { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; half4 colour : TEXCOORD1; float eye : TEXCOORD2; };

            V2F Vertex(float3 at : POSITION)
            {
                V2F o = (V2F)0; o.positionCS = float4(2, 2, 2, 1); int mode = (int)_Mode.x; float id = at.z; float3 h = float3(NxHash(float2(id*.0137, 3.1)), NxHash(float2(id*.0291, 7.7)), NxHash(float2(id*.0173, 11.3))); float pick = NxHash(float2(id*.0071, 23.9)); if (pick > _Mode.y) return o;
                float3 eye = _WorldSpaceCameraPos, middle = eye+float3(0, _Box.w, 0), p = h*_Box.xyz+_Way.xyz*(mode == 0 ? .85+.15*floor(h.x*2.999) : 1);
                float beat = 0;
                if (mode == 1)
                {
                    // A drop hits a new spot in every beat, on whatever lies on top there.
                    float clock = _Time.y*(1.7+h.y)+h.x*17; float turn = floor(clock); beat = frac(clock); p.xz = float2(NxHash(float2(id*.013+turn*.71, 5.3)), NxHash(float2(id*.027-turn*.37, 9.1)))*_Box.xz+eye.xz-_Box.xz*.5; p.y = NxRoofAt(p.xz); if (p.y < -9000 || abs(p.y-eye.y) > 26) return o; p.y += .015;
                }
                else p = middle+(frac((p-middle)/_Box.xyz+.5)-.5)*_Box.xyz;
                float3 to = p-eye; float d = length(to); float3 v = -to/max(d, 1e-3); if (d < .45) return o; float edge = saturate((.5-max(abs(p.x-middle.x)/_Box.x, abs(p.z-middle.z)/_Box.z))*8);
                if (mode != 1 && _NxRoofAt.z > .5 && p.y < NxRoofAt(p.xz)+(mode == 0 ? 0 : -.2)) return o;
                float3 side, up; float size = _Mode.z, fade = edge, a = _MainLightShadowParams.x;
                NxAmbient air = NxAmbientAt(p, float3(0, 1, 0)); if (air.sun < .5 && mode != 1) fade *= air.sun*2;
                float lit = SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, TransformWorldToShadowCoord(p).xyz); lit = lerp(1, lit, step(1e-4, a)); float forward = pow(saturate(dot(-v, _MainLightPosition.xyz)), 6);
                float3 light = air.light; float3 sun = _MainLightColor.rgb*lit;
                if (mode == 0)
                {
                    up = normalize(_Slant.xyz); side = normalize(cross(up, v)); float len = lerp(.35, .75, h.y); p += up*at.y*len*.5+side*at.x*max(size, d*.0011); fade *= saturate(d*.45-.9)*lerp(.55, .22, saturate(d/22));
                    o.colour = half4((light*1.1+_NxFogColor.rgb+sun*(.10+forward*.8))*.55, fade);
                }
                else if (mode == 1)
                {
                    // Even ones are rings that lie on the ground, odd ones crowns that jump up.
                    bool ring = frac(id*.5) < .25; float r = size*lerp(.25, 1, beat); fade *= (1-beat)*(1-beat);
                    if (ring) { side = float3(1, 0, 0); up = float3(0, 0, 1); p += (side*at.x+up*at.y)*r; o.uv.x = 0; }
                    else { side = normalize(cross(float3(0, 1, 0), v)); p += side*at.x*r*.7+float3(0, 1, 0)*(at.y*.5+.5)*size*1.5*sin(min(beat*1.7, 1)*3.14); }
                    fade *= saturate(1.2-d/18); o.colour = half4((light*1.2+sun*.25)*.8, fade*(ring ? .5 : .75)); at.z = ring ? 0 : 1;
                }
                else if (mode == 2)
                {
                    // Only where trees stand: the coarse level of the map knows them in a circle of about ten metres.
                    float t = _Time.y; float2 tree = _NxDriftAt.w > .5 && eye.z < 1000 ? NxDrift(p.xz, 3.4)*3.2 : .5; if (frac(pick*977) > tree.x+tree.y) return o; bool petal = h.z*(tree.x+tree.y) < tree.x; p.xz += float2(sin(t*.9+h.x*40), cos(t*.7+h.y*40))*.35; float3 axis = normalize(h-.5+.01); float turn = t*(1.5+h.z*2.5)+h.x*20, c = cos(turn), s = sin(turn);
                    side = float3(c, s*axis.y, s*axis.x); up = normalize(cross(side, axis)); side = normalize(side); p += (side*at.x*.6+up*at.y)*size*(petal ? .38 : .75)*lerp(.8, 1.2, h.y); float3 n = normalize(cross(side, up)); float face = abs(dot(n, _MainLightPosition.xyz));
                    o.colour = half4((petal ? _TintB.rgb : _TintA.rgb)*lerp(.75, 1.2, h.x)*(light+sun*(face*.8+forward*.6)), fade*saturate(d*.7-.3));
                }
                else
                {
                    float t = _Time.y; p += float3(sin(t*.5+h.x*50), sin(t*.37+h.y*50), cos(t*.43+h.z*50))*.4; side = normalize(cross(float3(0, 1, 0), v)); up = cross(v, side); float r = max(size*lerp(.6, 1.4, h.y), d*.0009); p += (side*at.x+up*at.y)*r;
                    if (mode == 6) { float glow = .55+.45*sin(t*(3+h.x*5)+h.y*60); o.colour = half4(lerp(_TintB.rgb, float3(2.2, 1.5, 2.6), step(.8, h.z))*glow, fade*glow*saturate(d*.6-.4)); } else if (mode == 5) { float glow = pow(saturate(sin(t*(.9+h.x)+h.y*60)), 5); o.colour = half4(_TintB.rgb*glow, fade*glow*.9); } else if (mode == 4) o.colour = half4((light*1.2+sun*.5), fade*.9); else o.colour = half4(_TintA.rgb*(light*.35+sun*(.25+forward*3)), fade*saturate(d*.5-.2)*lerp(.25, .8, forward));
                }
                o.uv = at.xy; o.eye = mode == 1 ? at.z : 2; o.positionCS = TransformWorldToHClip(p); float3 none = NxFog(0, p); o.colour.rgb = o.colour.rgb*(NxFog(1, p)-none)+none; return o;
            }

            half4 Fragment(V2F i) : SV_Target
            {
                int mode = (int)_Mode.x; float a = 1, r = dot(i.uv, i.uv);
                if (mode == 0) a = (1-abs(i.uv.x))*(1-i.uv.y*i.uv.y);
                else if (mode == 1) a = i.eye < .5 ? smoothstep(.45, .8, r)*smoothstep(1, .85, r) : saturate(1-abs(i.uv.x)*1.4)*saturate(.2+frac(i.uv.x*3.5+.5))*(1-saturate(i.uv.y));
                else if (mode == 2) { float w = 1-i.uv.y*i.uv.y; clip(w-abs(i.uv.x)); }
                else a = saturate(1-r)*saturate(1-r);
                a *= i.colour.a; return half4(i.colour.rgb*a, a);
            }
            ENDHLSL
        }
    }
    Fallback Off
}
