Shader "Nexus/RealmSky"
{
    // The sky of realms without air: stars on all sides, veils of light, a near sun and a large neighbour with clouds and a ring.
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" } Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "Nexus.hlsl"
            float4x4 _NxRealmTurn;          // from the picture into the realm
            float4 _NxRealmA, _NxRealmB;    // two colours of the veils
            float4 _NxRealmSun, _NxRealmNear; // directions in the realm, w size
            struct V2F { float4 positionCS : SV_POSITION; float3 dir : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.positionCS = TransformObjectToHClip(p.xyz); o.dir = p.xyz; return o; }
            half4 Fragment(V2F i) : SV_Target
            {
                float3 d = normalize(mul((float3x3)_NxRealmTurn, normalize(i.dir))), sun = normalize(_NxRealmSun.xyz), near = normalize(_NxRealmNear.xyz);
                float veil = NxFbm(d*2.6+4), knots = NxFbm(d*7+veil*2), band = exp(-pow(dot(d, normalize(float3(.3, .8, -.5))), 2)*7);
                float3 col = lerp(_NxRealmA.rgb*.10, _NxRealmB.rgb*.22, veil)*(.25+band*1.5*smoothstep(.25, .8, knots));
                float3 tint = lerp(float3(1, .84, .7), float3(.7, .86, 1.2), NxHash3(floor(d*62)));
                float3 stars = tint*(NxStars(d*62, .13)*1.5+NxStars(d*118+9, .12)*.8)*(1+band);
                float s = saturate(dot(d, sun)); float3 light = float3(1, .86, .62); float cover = 0;
                float c = dot(d, near), size = _NxRealmNear.w; float3 x = normalize(cross(float3(0, 1, 0), near)), y = cross(near, x); float2 q = float2(dot(d, x), dot(d, y))/size; float r = length(q), front = step(0, c);
                if (r < 1.02 && front > .5)
                {
                    float3 n = float3(q, -sqrt(saturate(1-r*r))); float3 w = n.x*x+n.y*y+n.z*near; float lit = smoothstep(-.10, .55, dot(w, sun)); float turn = _Time.y*.004; float3 m = float3(n.x*cos(turn)-n.z*sin(turn), n.y, n.x*sin(turn)+n.z*cos(turn));
                    float bands = NxFbm(float3(m.x*1.2, m.y*7+NxFbm(m*3)*1.6, m.z*1.2)); float3 ground = lerp(_NxRealmB.rgb*.9, float3(1, .72, .5), smoothstep(.35, .7, bands)); ground = lerp(ground, float3(.95, .97, 1), smoothstep(.62, .78, NxFbm(m*4.4+9))*.7);
                    cover = smoothstep(1.01, .99, r); col = lerp(col, ground*lit*.85+_NxRealmA.rgb*.012, cover); col += _NxRealmB.rgb*pow(saturate(r), 9)*lit*.5*cover;
                }
                col += _NxRealmB.rgb*front*smoothstep(1.35, 1, r)*smoothstep(.97, 1.02, r)*.16*saturate(dot(near, sun)+1);
                // The ring lies flat around the neighbour, its far half behind the ball.
                float2 e = float2(q.x*.94+q.y*.34, (q.y*.94-q.x*.34)*4.2); float o = length(e); float ring = smoothstep(1.35, 1.42, o)*smoothstep(2.3, 2.15, o)*(.35+.65*NxNoise(float3(o*22, 1, 1)))*front; if (e.y > 0) ring *= 1-cover; col = lerp(col, float3(1, .86, .72)*.55, ring*.75); cover = max(cover, ring*.7);
                col += (stars+light*(smoothstep(.9985, .9992, s)*26+pow(s, 900)*2.2+pow(s, 40)*.12))*(1-cover);
                return half4(col, 1);
            }
            ENDHLSL
        }
    }
}
