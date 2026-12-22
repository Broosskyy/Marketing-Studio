Shader "Nexus/Sky"
{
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
            float4 _NxSkyTop, _NxSkyMid, _NxSkyLow, _NxSunColor, _NxCloud; // cloud: cover, brightness, speed, rift 0..1
            float4 _NxRift;                                                 // direction to the tear, w openness
            struct V2F { float4 positionCS : SV_POSITION; float3 dir : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.positionCS = TransformObjectToHClip(p.xyz); o.dir = p.xyz; return o; }
            float Clouds(float2 p, float t) { float n = NxFbm(float3(p+t, t*.6)); return n+.35*NxFbm(float3(p*3.1-t*1.7, 4))-.17; }
            half4 Fragment(V2F i) : SV_Target
            {
                float3 d = normalize(i.dir), sun = _NxSunDir.xyz; float y = d.y; float3 col = lerp(_NxSkyLow.rgb, _NxSkyMid.rgb, smoothstep(-.02, .22, y)); col = lerp(col, _NxSkyTop.rgb, smoothstep(.12, .85, y));
                float s = saturate(dot(d, sun)); col += _NxSunColor.rgb*(pow(s, 6)*.10+pow(s, 48)*.35+smoothstep(.99945, .9998, s)*30*(1-_NxWeather.z));
                float night = _NxWeather.z; if (night > .02 && y > 0) { float3 q = floor(d*260); float st = NxHash3(q); col += step(.9975, st)*night*(.5+.5*sin(_Time.y*2+st*900))*.9; float band = NxFbm(d*3+float3(5, 0, 0)); col += float3(.10, .09, .16)*night*pow(band, 3)*smoothstep(0, .3, y); }
                if (y > .015)
                {
                    float2 p = d.xz/(y+.12)*1.15; float t = _Time.y*.006*_NxCloud.z; float c = Clouds(p, t), cover = 1-_NxCloud.x; float a = smoothstep(cover*.62, cover*.62+.26, c); float lit = saturate((c-Clouds(p+sun.xz*.12, t))*3+.55);
                    float3 cl = lerp(_NxSkyMid.rgb*.75+_NxSkyTop.rgb*.2, _NxSunColor.rgb*.42+_NxSkyLow.rgb*.55, lit)*_NxCloud.y; cl += _NxSunColor.rgb*pow(s, 8)*.5*(1-a*.6); col = lerp(col, cl, a*smoothstep(.015, .16, y)*.92);
                }
                if (_NxRift.w > .001) // the tear: a jagged pixel wound in the sky
                {
                    float3 r = normalize(_NxRift.xyz), u = normalize(cross(float3(0, 1, 0), r)), w = cross(r, u); float2 q = float2(dot(d, u), dot(d, w))/max(dot(d, r), .05); float2 c = floor(q*70)/70; float f = step(0, dot(d, r));
                    float shape = abs(c.x+.10*sin(c.y*9+1)+.05*sin(c.y*31))-(.02+.17*_NxRift.w*saturate(1-abs(c.y)*1.5)*(.6+.8*NxHash(c*13))); float in_ = step(shape, 0)*f; float rim = saturate(1-abs(shape)*22)*f*_NxRift.w;
                    float r2 = NxHash(floor(q*35)+floor(_Time.y*6)*.1); float3 pal = NxPalette[(int)(NxHash(floor(q*35)+2)*5)]; col = lerp(col, float3(.02, .005, .06)+pal*step(.86, r2)*2.4, in_); col += rim*float3(.25, 1.9, 2.4)*(.7+.3*sin(_Time.y*9)); col += float3(.9, .05, .45)*exp(-abs(q.x)*5)*exp(-abs(q.y)*2)*_NxRift.w*.5*f;
                }
                if (y < 0) col = lerp(col, _NxFogColor.rgb, saturate(-y*8)); return half4(col, 1);
            }
            ENDHLSL
        }
    }
}
