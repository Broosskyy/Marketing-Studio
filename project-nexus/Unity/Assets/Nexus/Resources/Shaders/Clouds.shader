// Cumulus clouds, walked through ray by ray into a picture of the dome of the sky. A strip per frame, so the whole costs little; Sky.shader shows two such pictures and fades from one to the next.
// The picture: x the direction around, y the square root of the height above the horizon. R sunlight that arrives, G light of the sky, B distance, A how dense.
Shader "Nexus/Clouds"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            ZWrite Off ZTest Always Cull Off Blend Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "NexusCommon.hlsl"
            TEXTURE3D(_NxCloudVol); SAMPLER(sampler_NxCloudVol);   // R shape, G edges
            float4 _DomeSize;                       // width and height in pixels, steps of the ray, height of the towers in metres
            float4 _DomeShift;                      // offset of the pattern while this picture is made, z 1/size of the pattern
            float4 _DomeAt;                         // the point this picture is seen from, xz

            float4 Vertex(uint id : SV_VertexID) : SV_POSITION { return float4(id == 1 ? 3 : -1, id == 2 ? 3 : -1, .5, 1); }

            float Density(float3 p, bool fine)
            {
                float h = (p.y-NX_CLOUD_HEIGHT)/_DomeSize.w; if (h <= 0 || h >= 1) return 0;
                // Flat below, domes above: the higher, the deeper inside a cloud a point has to lie. Round shapes eat into that from all sides, small ones only at the skin.
                float2 uv = p.xz*_DomeShift.z+_DomeShift.xy; float d = NxCloudField(uv, 0)+.25-.36*h-.12*saturate((length(p.xz-_DomeAt.xy)-3000)/9000); if (d <= 0) return 0;
                float3 q = float3(uv.x, p.y*_DomeShift.z, uv.y); d -= (1-SAMPLE_TEXTURE3D_LOD(_NxCloudVol, sampler_NxCloudVol, q*3+float3(0, .3, 0), 0).r)*.50; if (d <= 0) return 0;
                if (fine) d -= (1-SAMPLE_TEXTURE3D_LOD(_NxCloudVol, sampler_NxCloudVol, q*11, 0).g)*.20*saturate(1-d*2.5)*clamp(h*4, .2, 1);
                return saturate(d/.07)*smoothstep(0, .10, h);
            }

            half4 Fragment(float4 at : SV_POSITION) : SV_Target
            {
                float2 uv = at.xy/_DomeSize.xy; float a = uv.x*6.2831853, y = max(uv.y*uv.y, .0015), r = sqrt(saturate(1-y*y)); float3 d = float3(cos(a)*r, y, sin(a)*r), sun = _NxSunDir.xyz; sun.y = max(sun.y, .06); sun = normalize(sun);
                float near = NX_CLOUD_HEIGHT/max(y, .02), far = min((NX_CLOUD_HEIGHT+_DomeSize.w)/max(y, .02), near+5200); int steps = (int)_DomeSize.z; float len = (far-near)/steps, start = NxIgn(at.xy), through = 1, light = 0, sky = 0, dist = 0;
                static const float sigma = .022;
                [loop] for (int k = 0; k < steps; k++)
                {
                    float t = near+(k+start)*len; float3 p = d*t+float3(_DomeAt.x, 0, _DomeAt.y); float m = Density(p, true); if (m < .005) continue;
                    // How much cloud lies between this point and the sun: five steps that grow.
                    float depth = 0, before = 0, s = 30; [unroll] for (int j = 0; j < 5; j++) { depth += Density(p+sun*(s+before)*.5, j < 2)*(s-before); before = s; s *= 2.1; }
                    depth *= sigma; float lit = (exp(-depth)*.62+exp(-depth*.25)*.30)*(1-.55*exp(-m*7)), let = exp(-m*sigma*min(len, 120)), gain = through*(1-let), h = (p.y-NX_CLOUD_HEIGHT)/_DomeSize.w;
                    light += gain*lit; sky += gain*(.35+.65*saturate(h*1.6)); dist += gain*t; through *= let; if (through < .02) break;
                }
                float whole = 1-through; if (whole < .004) return half4(0, .6, 1, 0);
                return half4(saturate(light/whole), saturate(sky/whole), saturate(dist/whole/16000), smoothstep(.01, .95, whole));
            }
            ENDHLSL
        }
    }
    Fallback Off
}
