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
            float4 _NxSkyTop, _NxSkyMid, _NxSkyLow, _NxSunColor;
            float4 _NxRift;   // direction to the tear, w openness
            float4 _NxSkyMore;   // thin high clouds, stars, size of the moon
            TEXTURE2D(_NxDomeOld); TEXTURE2D(_NxDomeNew); SAMPLER(sampler_NxDomeNew);   // the clouds, see Clouds.shader
            float4 _NxDome, _NxDomeA, _NxDomeB;   // x there are pictures, y fade from the old to the new one; way from the camera to the point each was seen from

            float4 _NxPlanet, _NxPlanetBall, _NxPlanetRing;   // direction, sine of its radius; colours, how clearly it shows
            float4 _NxWhirl, _NxWhirlTint;                    // direction, size; colour, strength

            // A gas giant with rings, always lit from the same side. It is a ball and a disc in space, so its rings pass before and behind it.
            float3 Planet(float3 d, out float cover)
            {
                float3 P = _NxPlanet.xyz; float R = _NxPlanet.w, b = dot(d, P); cover = 0; if (b < 1-R*R*4.2) return 0;
                float3 x = normalize(cross(float3(0, 1, 0), P)), y = cross(P, x), N = normalize(y*.86-P*.36+x*.34), L = normalize(x*.72+y*.42-P*.48); float disc = R*R-(1-b*b), px = max(fwidth(disc), 1e-6), ball = smoothstep(-px, px, disc), t = b-sqrt(max(disc, 0)); float3 n = normalize(d*t-P);
                float lat = dot(n, N), warp = NxFbm(n*3.4+2)-.5, bands = NxNoise(float3(lat*9+warp*1.3, 1.5, 4))*.6+NxNoise(float3(lat*26+warp*2.4, 7.5, 2))*.4; float3 tint = lerp(_NxPlanetBall.rgb*.62, _NxPlanetRing.rgb*.9, smoothstep(.30, .72, bands));
                float ndl = dot(n, L), light = smoothstep(-.15, .75, ndl), air = pow(1-saturate(dot(n, -d)), 2.6); float3 col = tint*light*1.35+tint*float3(.10, .11, .20)+float3(.48, .52, 1)*air*smoothstep(-.35, .6, ndl)*.9; col *= ball; cover = ball;
                float down = dot(d, N), s = dot(P, N)/(abs(down) < 1e-4 ? 1e-4 : down); float3 h = d*s-P; float rho = length(h)/R, w = max(fwidth(rho), .004);
                if (s > 0 && rho < 2.4)
                {
                    float grain = NxNoise(float3(rho*17, 3, 9))*.55+NxNoise(float3(rho*47, 5, 1))*.45, gap = 1-smoothstep(.05+w, .02, abs(rho-1.84))*.85, a = smoothstep(1.32-w, 1.42+w, rho)*smoothstep(2.28+w, 2.16-w, rho)*lerp(.62, .92, grain)*gap;
                    float along = dot(h, L), shade = along < 0 ? smoothstep(R*.96, R*1.04, length(h-L*along)) : 1; if (s > t && ball > .5) a = 0; float3 ring = _NxPlanetRing.rgb*(.12+shade*(.42+.30*grain)); col = lerp(col, ring, a); cover = max(cover, a*.8);
                }
                return col*_NxPlanetBall.w;
            }

            // A whirl of violet light: arms that wind into a bright eye. x how dense, y the eye, z where clouds give way.
            float3 Whirl(float3 d)
            {
                float3 r = _NxWhirl.xyz, u = normalize(cross(float3(0, 1, 0), r)), w = cross(r, u); float2 q = float2(dot(d, u), dot(d, w)); q = float2(q.x*.94+q.y*.34, q.y*.94-q.x*.34)/(max(dot(d, r), .05)*_NxWhirl.w); q.y *= 1.38; float l = length(q); if (l > 1.25) return 0;
                float turn = _Time.y*.035+2.6/(l+.22), c = cos(turn), s = sin(turn); float2 a = float2(q.x*c-q.y*s, q.x*s+q.y*c); float cloud = NxFbm(float3(a*2.3, _Time.y*.02)), fine = NxFbm(float3(a*6.1+3, _Time.y*.03+5)), arms = .5+.5*sin(atan2(a.y, a.x)*2+cloud*3.2);
                float edge = smoothstep(1.2, .25, l); return float3(saturate(smoothstep(.30, .78, cloud*.62+fine*.38)*(.35+.9*arms))*edge, exp(-l*l*34)*1.5+exp(-abs(l-.20)*26)*.55, smoothstep(1.2, .75, l));
            }

            // The picture was taken from another point and at another time: the layer is moved by the wind and by the way of the camera.
            float2 Dome(float3 d, float2 way)
            {
                float up = max(NX_CLOUD_HEIGHT+260-_WorldSpaceCameraPos.y, 60); float3 p = float3(_WorldSpaceCameraPos.xz+d.xz*up/max(d.y, .012)+way, NX_CLOUD_HEIGHT+260).xzy; p = normalize(p);
                return float2(atan2(p.z, p.x)/6.2831853, sqrt(saturate(p.y)));
            }

            struct V2F { float4 positionCS : SV_POSITION; float3 dir : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.positionCS = TransformObjectToHClip(p.xyz); o.dir = p.xyz; return o; }

            float3 Stars(float3 d, float night)
            {
                float turn = _Time.y*.0006; d.xz = float2(d.x*cos(turn)-d.z*sin(turn), d.x*sin(turn)+d.z*cos(turn));
                float s = NxStars(d*62, .11)*1.4+NxStars(d*118+9, .10)*.7; float3 tint = lerp(float3(1, .82, .66), float3(.70, .84, 1.15), NxHash3(floor(d*62)));
                float along = dot(d, normalize(float3(.45, .35, -.82))), band = exp(-along*along*16), dust = NxFbm(d*4+float3(5, 0, 0)), knots = NxFbm(d*11);
                float3 milky = lerp(float3(.05, .06, .12), float3(.13, .12, .17), knots)*band*smoothstep(.30, .75, dust)*1.3;
                return (s*tint*(1+band)+milky)*night*smoothstep(.0, .25, d.y)*(_NxAirTint.w > .5 ? _NxSkyMore.y : 1);
            }

            // The moon is a lit ball with maria, only drawn while the light source is the moon.
            float3 Moon(float3 d, float3 m, out float cover)
            {
                float3 x = normalize(cross(float3(0, 1, 0), m)), y = cross(m, x); float2 q = float2(dot(d, x), dot(d, y))/(.026*(_NxAirTint.w > .5 ? _NxSkyMore.z : 1)); float r = dot(q, q); float front = step(0, dot(d, m)); cover = smoothstep(1.06, .94, r)*front;
                float glow = pow(saturate(dot(d, m)), 700)*.10+pow(saturate(dot(d, m)), 60)*.025; if (r > 1.1 || front < .5) return float3(.62, .74, 1)*glow;
                float3 n = float3(q, -sqrt(saturate(1-r))); float light = smoothstep(-.12, .35, dot(n, normalize(float3(.62, .22, -.75)))); float maria = smoothstep(.42, .62, NxFbm(n*2.1+4)); float craters = NxFbm(n*9);
                return float3(1.0, .98, .92)*(light*lerp(1.5, .85, maria)*(.8+.4*craters)+.02)*cover+float3(.62, .74, 1)*glow;
            }

            half4 Fragment(V2F i) : SV_Target
            {
                float3 d = normalize(i.dir), sun = _NxSunDir.xyz; float y = d.y, night = _NxWeather.z*_NxWeather.z, isMoon = _NxSunDir.w, grey = saturate((1-_NxCloud.y)/.35);
                float3 col = lerp(_NxSkyLow.rgb, _NxSkyMid.rgb, smoothstep(-.02, .22, y)); col = lerp(col, _NxSkyTop.rgb, smoothstep(.12, .85, y));
                float s = saturate(dot(d, sun)), day = 1-isMoon, globe = 0; float3 whirl = 0, distant = 0; float dusk = lerp(1, .38, day);   // by day the whirl is a pale turn in the blue, not a second sun
                // Light scatters more along the horizon when the sun is low.
                float low = saturate(1-sun.y*3); col += _NxSunColor.rgb*day*(pow(s, 6)*.10+pow(s, 48)*.35+low*exp(-abs(y)*9)*pow(s, 3)*.35);
                float3 bodies = day*(1-grey)*_NxSunColor.rgb*(smoothstep(.99945, .9998, s)*30+pow(s, 1400)*3); float moonCover = 0;
                [branch] if (_NxPlanet.w > .001 && y > -.02) { float3 p = Planet(d, globe); float k = globe*(.35+.65*night); col = lerp(col, col*.55, k*(1-grey)); bodies = lerp(bodies, 0, globe); distant = p*(1-grey*.8); }
                [branch] if (_NxWhirl.w > .001) { whirl = Whirl(d)*_NxWhirlTint.w*smoothstep(-.02, .10, y); col = lerp(col, col*float3(.42, .30, .72), saturate(whirl.x*1.1)); col += _NxWhirlTint.rgb*(whirl.x*.75+whirl.y*1.6*dusk)+float3(1, .35, .95)*(whirl.x*whirl.x*.35)+whirl.y*float3(.9, .8, 1.1)*.8*dusk; }
                if (night > .02 && y > -.02) { float3 stars = Stars(d, night)*(1-globe); float3 moon = isMoon > .5 ? Moon(d, sun, moonCover)*night : 0; bodies += stars*(1-moonCover)+moon; }
                float hidden = 0;
                if (y > .012)
                {
                    // High thin streaks, then the main layer with its lit edge and its shaded belly.
                    float fade = smoothstep(.012, .15, y); float2 hi = d.xz/(y+.09)*.16+_NxCloudShadow.xy*.6; float4 c1 = SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, hi, 0), c2 = SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, hi*2.7+.3, 0);
                    float thin = smoothstep(.45, .95, c1.b*.7+c2.b*.3)*(.25+.45*_NxCloud.x)*fade; if (_NxAirTint.w > .5) thin = smoothstep(.40, 1, c1.b*.55+c2.b*.25+c2.r*.25)*_NxSkyMore.x*fade; float3 lit = _NxSunColor.rgb*(isMoon > .5 ? .10 : .42)+_NxSkyLow.rgb*.55;
                    col = lerp(col, lit+_NxSkyMid.rgb*.25+_NxSunColor.rgb*pow(s, 10)*.4*day, thin*.55); hidden = thin*.5;
                    [branch] if (_NxAirTint.w > .5 && _NxDome.x > .5)
                    {
                        float2 at = Dome(d, _NxDomeB.xy); float4 c = SAMPLE_TEXTURE2D_LOD(_NxDomeNew, sampler_NxDomeNew, at, 0);
                        if (_NxDome.y < .999) { float2 was = Dome(d, _NxDomeA.xy); float4 o = SAMPLE_TEXTURE2D_LOD(_NxDomeOld, sampler_NxDomeNew, was, 0); float w = lerp(o.a, c.a, _NxDome.y); c.rgb = lerp(o.rgb*o.a, c.rgb*c.a, _NxDome.y)/max(w, 1e-3); c.a = w; }
                        if (c.a > .003)
                        {
                            float full = isMoon > .5 ? .38 : 1; float3 cl = _NxSunColor.rgb*c.r*full+(_NxSkyMid.rgb*.55+_NxSkyLow.rgb*.25)*c.g;
                            cl = lerp(cl, _NxFogColor.rgb*.25+_NxSkyMid.rgb*(.30+.55*c.g)+_NxSkyLow.rgb*.15, grey*.75);
                            cl += _NxSunColor.rgb*full*pow(s, 10)*(1-c.a)*c.a*2.2*(1-grey); cl += float3(.55, .65, 1)*_NxCloud.z*(.25+.75*c.g);
                            // Far clouds sink into the haze of the horizon.
                            float gone = 1-exp(-c.b*16000*(.00006+_NxFogParams.x*.12)); cl = lerp(cl, _NxSkyLow.rgb*.9+_NxFogSun.rgb*pow(s, _NxFogParams.w)*.5, gone);
                            cl = lerp(cl, cl*float3(.95, .62, 1.25)+float3(.05, .0, .10), _NxCloud.w); cl += _NxWhirlTint.rgb*whirl.z*(.12+.5*c.r)*.5; float k = c.a*smoothstep(.012, .05, y)*(1-.8*saturate(whirl.z)); col = lerp(col, cl, k); hidden = max(hidden, k);
                        }
                    }
                    else {
                    float2 uv = (_WorldSpaceCameraPos.xz+d.xz/(y+.035)*max(NX_CLOUD_HEIGHT-_WorldSpaceCameraPos.y, 50))*_NxCloudShadow.z+_NxCloudShadow.xy; float lod = saturate(1-y*3)*2;
                    float a = lerp(NxCloudAt(uv, lod), 1, smoothstep(.75, 1, _NxCloud.x)*.85); float4 fine = SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, uv*4.3+_NxCloudShadow.xy*2, lod); a = saturate(a-(1-fine.g*.6-fine.r*.4)*.55*(1-a)*step(.001, a)*(1-.8*saturate(_NxCloud.x*2-1)));
                    if (a > .001)
                    {
                        float2 to = sun.xz*.030; float ahead = NxCloudAt(uv+to*.5, lod)*.6+NxCloudAt(uv+to, lod)*.4; float light = saturate(exp(-ahead*1.9)*1.15); float belly = lerp(1, .62, a*a);
                        float3 dark = (_NxSkyMid.rgb*.62+_NxSkyTop.rgb*.22)*belly, bright = lit*1.25; float3 cl = lerp(dark, bright, light)*_NxCloud.y;
                        cl += _NxSunColor.rgb*day*pow(s, 12)*(1-a)*1.3*_NxCloud.y; cl += float3(.55, .65, 1)*_NxCloud.z*(.25+.75*fine.r)*1.2;   // silver lining, lightning
                        cl = lerp(cl, cl*float3(.95, .62, 1.25)+float3(.05, .0, .10), _NxCloud.w); float k = a*fade*.96; col = lerp(col, cl, k); hidden = max(hidden, k);
                    } }
                }
                // Clouds veil the planet, they do not cut it: its light still comes through their thinner parts.
                col += bodies*(1-hidden)+distant*(1-.86*hidden*hidden);
                if (_NxCloud.w > .01 && y > .05) // Fold weather: a few squares of the other reality hang in the air
                {
                    float2 q = d.xz/(y+.25)*9+_Time.y*.02, id = floor(q), f = abs(frac(q)-.5); float h = NxHash(id), on = step(.955, h)*step(max(f.x, f.y), .30+.12*sin(_Time.y*.7+h*50))*_NxCloud.w; col = lerp(col, NxPalette[(int)(NxHash(id+4)*5)]*(.35+.9*night), on*.38*smoothstep(.05, .3, y));
                }
                if (_NxRift.w > .001) // the tear: a jagged pixel wound in the sky
                {
                    float3 r = normalize(_NxRift.xyz), u = normalize(cross(float3(0, 1, 0), r)), w = cross(r, u); float2 q = float2(dot(d, u), dot(d, w))/max(dot(d, r), .05); float2 c = floor(q*70)/70; float f = step(0, dot(d, r));
                    float shape = abs(c.x+.10*sin(c.y*9+1)+.05*sin(c.y*31))-(.02+.17*_NxRift.w*saturate(1-abs(c.y)*1.5)*(.6+.8*NxHash(c*13))); float in_ = step(shape, 0)*f; float rim = saturate(1-abs(shape)*22)*f*_NxRift.w;
                    float r2 = NxHash(floor(q*35)+floor(_Time.y*6)*.1); float3 pal = NxPalette[(int)(NxHash(floor(q*35)+2)*5)]; col = lerp(col, float3(.02, .005, .06)+pal*step(.86, r2)*2.4, in_); col += rim*float3(.25, 1.9, 2.4)*(.7+.3*sin(_Time.y*9)); col += float3(.9, .05, .45)*exp(-abs(q.x)*5)*exp(-abs(q.y)*2)*_NxRift.w*.5*f;
                }
                [branch] if (_NxSkyMore.w > .01)
                {
                    // A rainbow stands opposite the sun, red outside, the faint second one the other way round.
                    float c = degrees(acos(clamp(dot(d, -sun), -1, 1))), b1 = (c-40.6)/2.2, b2 = (53.4-c)/3.2; float3 h1 = saturate(1-abs(b1-float3(.85, .52, .18))*3.2)*step(0, b1)*step(b1, 1.2), h2 = saturate(1-abs(b2-float3(.85, .52, .18))*3.2)*step(0, b2)*step(b2, 1.2);
                    col += (h1*.30+h2*.07+step(c, 40.8)*.018)*_NxSkyMore.w*_NxSunColor.rgb*smoothstep(-.02, .08, y)*(1-hidden*.6);
                }
                // Haze and mist rise a little above the horizon.
                float haze = saturate(1-exp(-(_NxFogParams.x*900+_NxMist.x*160)*exp(-max(y, 0)*14))); col = lerp(col, _NxFogColor.rgb+_NxFogSun.rgb*pow(s, _NxFogParams.w), haze*.8);
                if (y < 0) col = lerp(col, _NxFogColor.rgb, saturate(-y*8));
                return half4(col, 1);
            }
            ENDHLSL
        }
    }
}
