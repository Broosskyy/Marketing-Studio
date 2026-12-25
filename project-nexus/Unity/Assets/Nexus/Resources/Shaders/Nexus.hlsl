#ifndef NEXUS_INCLUDED
#define NEXUS_INCLUDED
#include "NexusCommon.hlsl"

// Shared by every Nexus material, identical in all passes so the SRP Batcher can group draws.
CBUFFER_START(UnityPerMaterial)
float4 _Color, _WearColor, _Emission, _ShinyA, _ShinyB, _RevealColor;
float4 _Surface;   // metallic, smoothness, bump, 1/tile
float4 _Detail;    // wear, coat, wind, alpha cutoff
float4 _Scroll;    // uv scroll xy, alpha, shiny family
float4 _State;     // reveal 0..1, hit flash, energy 0..1, heat
CBUFFER_END
TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);
TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);

struct NxAttributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; float4 tangentOS : TANGENT; float2 uv : TEXCOORD0; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
struct NxVaryings
{
    float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float3 positionWS : TEXCOORD1; float3 normalWS : TEXCOORD2; float4 tangentWS : TEXCOORD3; float4 color : TEXCOORD4; float3 positionOS : TEXCOORD5;
    UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO
};

float3 NxWind(float3 p, float weight)
{
    float t = _Time.y; float gust = sin(t*.7+p.x*.05+p.z*.07)*.5+.5; float2 w = float2(sin(t*1.7+p.x*.35+p.y*.2), cos(t*1.3+p.z*.31))*(.35+gust);
    w += float2(sin(t*6.1+p.x*3), cos(t*5.3+p.z*2.7))*.12; p.xz += w*weight*.09*(1+_NxWeather.y*2); return p;
}
NxVaryings NxVertex(NxAttributes i)
{
    NxVaryings o = (NxVaryings)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    float3 p = TransformObjectToWorld(i.positionOS.xyz);
    #ifdef NX_FOLIAGE
    p = NxWind(p, max(_Detail.z, 0)*saturate(i.positionOS.y*.35));   // below zero marks natural stone, see NxAged
    float3 away = p-_NxPlayer.xyz; float push = saturate(1-length(away)/1.3)*saturate(1.5-i.positionOS.y); p.xz += normalize(away.xz+1e-4)*push*.45; p.y -= push*.2;
    #endif
    // Materialisation: vertices fly in along their normal while the reveal front passes.
    float rev = saturate(_State.x); if (rev < .999) { float n = NxHash3(floor(i.positionOS.xyz*28)); float k = saturate(1-(rev*1.35-n*.35)); p += TransformObjectToWorldNormal(i.normalOS)*k*k*.10; }
    o.positionWS = p; o.positionCS = TransformWorldToHClip(p); o.normalWS = TransformObjectToWorldNormal(i.normalOS); o.tangentWS = float4(TransformObjectToWorldDir(i.tangentOS.xyz), i.tangentOS.w*GetOddNegativeScale());
    o.uv = i.uv; o.color = i.color; o.positionOS = i.positionOS.xyz; return o;
}
void NxClipReveal(float3 positionOS, out float edge)
{
    edge = 0; float rev = _State.x; if (rev >= .999) return;
    float n = NxFbm(positionOS*16)*.75+NxHash3(floor(positionOS*42))*.25; float d = rev*1.08-n; clip(d-.001); edge = saturate(1-d/.09);
}
#ifdef _CLEARCOAT
#define NX_LENS(i) NxNear(i.positionCS);   // armour is worn, the lens can come close to it
#else
#define NX_LENS(i)
#endif
// Only for materials with a reveal above 1 (giants): whatever lies in a tube between the camera and the hero is dithered away.
void NxPeek(float3 positionWS, float2 pixel)
{
    if (_NxPeek.w < .5 || _State.x < 1.5) return;
    float3 a = _WorldSpaceCameraPos, ab = _NxPeek.xyz-a, ap = positionWS-a; float t = dot(ap, ab)/max(dot(ab, ab), .01); if (t > .94) return;
    float d = length(ap-ab*max(t, 0)); clip(saturate((d-1.7)/1.3)-NxIgn(pixel)-.001);
}

// Shiny families: 1 mercury, 2 energy veins, 3 deep sky, 4 hologram, 5 plasma, 6 pixel storm, 7 stained glass, 8 living ink.
// _NxQuality.w = 0 (phones, low levels) uses fewer layers of the same picture.
float NxFlow(float3 p) { return _NxQuality.w > .5 ? NxFbm(p) : NxNoise(p)*.62+NxNoise(p*2.7+7.1)*.38; }

// Distance to the border of the nearest cell, and a number per cell.
float2 NxCells(float3 p)
{
    float3 id = floor(p), f = p-id; float d1 = 9, d2 = 9, n = 0;
    [unroll] for (int x = -1; x <= 1; x++) [unroll] for (int y = -1; y <= 1; y++) [unroll] for (int z = -1; z <= 1; z++)
    {
        float3 c = float3(x, y, z), h = float3(NxHash3(id+c), NxHash3(id+c+31), NxHash3(id+c+57)), r = c+.15+h*.7-f; float d = dot(r, r);
        if (d < d1) { d2 = d1; d1 = d; n = h.x; } else if (d < d2) d2 = d;
    }
    return float2(sqrt(d2)-sqrt(d1), n);
}

// Stars on a direction or position: round, with their own size and pace. Returns brightness.
float NxStars(float3 q, float share)
{
    float3 id = floor(q); float h = NxHash3(id); if (h < 1-share) return 0;
    float3 at = .3+.4*float3(NxHash3(id+11), NxHash3(id+23), NxHash3(id+41)); float d = length(q-id-at);
    return saturate(1-d/(.10+.16*NxHash3(id+5)))*(.55+.45*sin(_Time.y*(1+3*NxHash3(id+7))+h*900));
}

void NxShiny(float3 p, inout float3 n, float3 v, float mask, inout float3 albedo, inout float metallic, inout float smoothness, inout float3 emission)
{
    int f = (int)round(_Scroll.w); if (f == 0) return;
    float t = _Time.y, facing = saturate(dot(n, v)), fr = pow(1-facing, 3); float3 a = _ShinyA.rgb, b = _ShinyB.rgb, tintA = a/max(1, max(a.r, max(a.g, a.b))), tintB = b/max(1, max(b.r, max(b.g, b.b)));
    if (f == 1)
    {
        // Slow swells bend the mirror itself, a second metal swims in the first.
        float3 q = p*4+float3(0, t*.22, 0); float e = .06, h = NxFlow(q); float3 g = float3(NxFlow(q+float3(e, 0, 0)), NxFlow(q+float3(0, e, 0)), NxFlow(q+float3(0, 0, e)))-h;
        n = normalize(n-(g-n*dot(g, n))*3.2); float band = smoothstep(.50, .62, NxFlow(p*2.3-t*.12+h));
        albedo = lerp(tintA, tintB*1.2, band); metallic = 1; smoothness = lerp(.95, .86, band); emission += tintA*fr*.10;
    }
    else if (f == 2)
    {
        // Veins branch: a wide slow net and a fine one inside. A pulse runs through them.
        float c = abs(NxFlow(p*7+t*.05)-.5), d = abs(NxFlow(p*17-t*.04)-.5); float vein = smoothstep(.050, .004, c), fine = smoothstep(.030, 0, d)*smoothstep(.16, .03, c);
        float pulse = .30+.70*pow(.5+.5*sin(t*2.2-p.y*6+c*20), 5); emission += (a*(vein*3.4+fine*1.6)+b*mask*4+b*smoothstep(.16, 0, c)*.25)*pulse; albedo *= lerp(.75, .35, vein); smoothness = lerp(smoothness, .9, vein);
    }
    else if (f == 3)
    {
        // A sky inside the shell: three depths that slide against each other when the view changes.
        float3 r = refract(-v, n, .72), sky = 0; int layers = _NxQuality.w > .5 ? 3 : 1;
        [unroll] for (int k = 0; k < 3; k++) if (k < layers)
        {
            float depth = .10+k*.22; float3 q = p+r*depth; float neb = NxFlow(q*(2.6+k*1.3)+t*.03+k*4); float3 hue = lerp(tintA, tintB, saturate(neb*1.6-.3+k*.15));
            sky += hue*pow(neb, 3.2)*(1.0-k*.25)+(.6+hue)*NxStars(q*(24+k*15), .22-.04*k)*(2.6-k*.6);
        }
        albedo = tintA*.03; metallic = .2; smoothness = .95; emission += sky*(1-fr)+lerp(a, b, .5)*fr*.30;
    }
    else if (f == 4)
    {
        float h = frac(facing*1.5+p.y*.7+t*.05+NxNoise(p*9)*.12); float3 rainbow = saturate(abs(frac(h+float3(0, .667, .333))*6-3)-1); float width = max(fwidth(p.y)*420, 1e-4), scan = lerp(.72+.28*sin(p.y*420+t*9), .72, saturate(width*.5-.6));
        float slip = step(.985, NxHash(float2(floor(p.y*22), floor(t*7)))); rainbow = lerp(rainbow, rainbow.brg, slip);
        albedo = lerp(albedo*.35, rainbow, .50); metallic = .85; smoothness = .92; emission += rainbow*(fr*1.3+.10+slip*.5)*scan;
    }
    else if (f == 5)
    {
        // Filaments wander over a dark body, their feet glow white.
        float w = NxFlow(p*6+float3(t*.35, -t*.8, 0)), u = NxFlow(p*11+float3(-t*.5, t*.3, t*.4)); float arc = pow(saturate(1-abs(w-.5)*7), 3), hot = pow(saturate(1-abs(w-.5)*16), 2)*saturate(u*2-.5);
        emission += lerp(b, a, u)*arc*2.6+(a*.5+1.2)*hot*2+b*fr*1.4; albedo *= .10; smoothness = lerp(smoothness, .85, .6);
    }
    else if (f == 6)
    {
        float3 q = floor(p*48); float r = NxHash3(q+floor(t*3+NxHash3(q)*7)), wave = step(frac(t*.22), frac(p.y*.45+.5)+.02)*step(frac(p.y*.45+.5), frac(t*.22)+.08); float on = saturate(step(.80, r)+wave*step(.35, r)); float3 c = NxPalette[(int)(NxHash3(q+3)*5)];
        float3 e = abs(frac(p*48)-.5)*2; float grid = step(.86, max(e.x*(1-abs(n.x)), max(e.y*(1-abs(n.y)), e.z*(1-abs(n.z))))); albedo = lerp(albedo, c, on)*(1-grid*.6); emission += c*on*1.3*(1-grid); smoothness = lerp(smoothness, .4, on);
    }
    else if (f == 7)
    {
        // Panes of coloured glass in dark leads. Light seems to come from behind and wanders over the panes.
        float2 c = NxCells(p*9); float lead = smoothstep(.10, .06, c.x); float3 h = frac(c.y*float3(1, 1, 1)*2.7+float3(0, .62, .33)); float3 pane = lerp(lerp(tintA, tintB, frac(c.y*7.1)), .5+.5*cos(6.2832*h), .55);
        float light = .35+.65*pow(.5+.5*sin(t*.8+c.y*20+p.y*3), 2); float ripple = NxNoise(p*30)*.25+.85; float3 g = float3(NxHash(c.yy*3+1), NxHash(c.yy*5+2), NxHash(c.yy*7+3))-.5; n = normalize(n+(g-n*dot(g, n))*.16*(1-lead));
        albedo = lerp(pane*.35, .035, lead); metallic = lerp(.05, .85, lead); smoothness = lerp(.95, .45, lead); emission += pane*pane*light*ripple*(.35+facing*.9)*(1-lead);
    }
    else
    {
        // Ink drifts over a pale ground, gathers into strokes and dries with a gold rim.
        float2 warp = float2(NxFlow(p*3+float3(0, t*.10, 0)), NxFlow(p*3+float3(5, -t*.08, 2)))-.5; float ink = NxFlow(p*4.2+float3(warp*2.8, t*.06)); float body = smoothstep(.49, .53, ink), rim = smoothstep(.030, .004, abs(ink-.50));
        float dry = NxNoise(p*float3(60, 14, 60))*.35+.65; albedo = lerp(lerp(albedo, .82, .75)*dry, .012, body); albedo = lerp(albedo, tintA, rim*.8); metallic = lerp(0, 1, rim); smoothness = lerp(.35, .93, max(body, rim)); emission += b*rim*.35+b*body*fr*.5;
    }
}

struct NxSurface { float3 albedo; float metallic, smoothness, occlusion, alpha, coat; float3 normalWS, emission; };

// Fallen leaves in the open, in drifts as the wind leaves them. Drawn into the ground, so they cost no geometry.
void NxLitter(float3 p, float d, float drift, inout NxSurface s)
{
    if (_NxRoofAt.z < .5) return; float2 lies = NxDrift(p.xz, 0); float all = lies.x+lies.y; if (all < .02) return; float open = NxOpenSky(p); if (open < .1) return;
    // Near the trunks and at the kerbs they lie close, further out only single ones. Rain washes half of them away and darkens the rest.
    float density = saturate((all*all*.8+all*.2)*lerp(.30, 1.35, smoothstep(.35, .65, drift)))*.66*smoothstep(38, 20, d)*(1-.5*_NxWeather.w), px = d*.0016, wet = 1-.35*_NxWeather.x;
    [loop] for (int k = 0; k < 3; k++)
    {
        float grid = 6.5+k*2.3; float2 q = p.xz*grid+k*7.7, c = floor(q), f = q-c-.5; float h = NxHash(c+k*31), h2 = NxHash(c.yx+17.3), h3 = NxHash(c+91.7); if (h > density*open) continue;
        float2 o = f-(float2(h2, h3)-.5)*.5; float sn, cs; sincos(h3*40+h2*6, sn, cs); o = float2(o.x*cs-o.y*sn, o.x*sn+o.y*cs)/grid; bool petal = NxHash(c+3.3)*all < lies.x; float l = petal ? .017+.008*h2 : .030+.014*h2, x = abs(o.x)/l, w = l*(petal ? .72 : .55)*(1-x*x);
        float in_ = smoothstep(px+.0015, -.0005, abs(o.y)-w)*step(x, 1), rib = smoothstep(.0035, .001, abs(o.y))*saturate(1-d/7); float3 leaf = (petal ? _NxLeafB.rgb : _NxLeafA.rgb)*lerp(.60, 1.10, h3)*(1-.35*rib)*wet;
        s.albedo = lerp(s.albedo, leaf, in_*.95); s.smoothness = lerp(s.smoothness, .28, in_); s.normalWS = normalize(lerp(s.normalWS, float3(sn*.25*sign(o.y), 1, cs*.25*sign(o.y)), in_*.8));
    }
}
// What years do to a surface: large stains so that no two places look the same, a second look at the texture against its repetition, dirt that climbs up from the ground, streaks below edges, fine grain close to the eye.
void NxAged(NxVaryings i, float3 n, float3 t, float3 b, float2 uv, inout NxSurface s)
{
    float3 p = i.positionWS; float d = distance(p, _WorldSpaceCameraPos), flat_ = smoothstep(.75, .95, n.y), wall = 1-smoothstep(.2, .5, abs(n.y)); if (s.metallic > .6 || _Detail.y > .05) return;   // metal and everything with a coat of paint: cars move, and stains fixed in the world would run over them
    #ifndef NX_FOLIAGE
    // Natural stone: the drawn cracks repeat, so they fade into a larger look at the same texture that lies crosswise. Layers run through the whole cliff, moss sits on ledges and in damp stripes.
    [branch] if (_Detail.z < -.5)
    {
        float3 w3 = n*n; float2 far_ = p.zy*w3.x+p.xz*w3.y+p.xy*w3.z; float4 a = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, far_*.013+.2), c = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, far_.yx*.061);
        float3 big = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv.yx*.23+.4).rgb, mid = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, float2(uv.x*.62+uv.y*.31, uv.y*.62-uv.x*.31)).rgb;
        s.albedo = lerp(s.albedo, _Color.rgb*(big*.75+mid*.55+.02)*.8, .70*lerp(.7, 1, smoothstep(.35, .65, a.r))); s.normalWS = normalize(lerp(s.normalWS, n, .88));
        float layer = NxNoise(float3(p.y*.55+a.r*5, 2, a.g*2))*.6+NxNoise(float3(p.y*1.9+c.r*2, 7, 1))*.4; s.albedo *= lerp(.76, 1.16, smoothstep(.25, .75, layer))*lerp(float3(.93, .97, 1.03), float3(1.07, 1, .91), smoothstep(.3, .7, a.g*.5+c.r*.5));
        float damp_ = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, float2((p.x+p.z)*.07, p.y*.009)).r, moss = saturate(smoothstep(.55, .95, n.y+(c.g-.5)*.7)*.80*smoothstep(.38, .62, a.g+c.r*.2)+smoothstep(.70, .86, damp_)*.34*smoothstep(.45, .65, c.r)); s.albedo = lerp(s.albedo, lerp(float3(.070, .100, .034), float3(.135, .165, .060), c.g), moss*.85); s.smoothness *= 1-.6*moss;
        flat_ = 0; wall = 0;
    }
    // Ground: broad worn and stained areas, cooler where it is dark.
    [branch] if (flat_ > .01)
    {
        float4 a = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, p.xz*.0041+.13), c = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, p.zx*.021+.4), e = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, p.xz*.13);
        float broad = a.r*.6+c.r*.4, spots = smoothstep(.62, .80, c.g*.6+e.r*.4); float3 other = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv.yx*.29+.37).rgb; float seen = dot(other, float3(.3, .6, .1));
        s.albedo *= lerp(1, lerp(.80, 1.14, smoothstep(.25, .75, broad))*lerp(1, seen*1.45+.02, .40), flat_); s.albedo *= lerp(1, lerp(float3(.90, .95, 1.03), float3(1.04, 1, .94), smoothstep(.3, .7, broad)), flat_);
        s.albedo *= 1-.26*spots*flat_; s.smoothness = saturate(s.smoothness*lerp(1, lerp(.75, 1.35, c.r), flat_));
        [branch] if (_NxLeafA.w > .01 && flat_ > .9 && d < 38 && _NxQuality.w > .5) NxLitter(p, d, a.g*.5+e.g*.5, s);
    }
    // Walls: dirt from the splashing rain at the foot, long faint streaks further up.
    [branch] if (wall > .01)
    {
        float along = p.x+p.z; float4 a = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, float2(along*.11, p.y*.05)), c = SAMPLE_TEXTURE2D(_NxNoiseTex, sampler_NxNoiseTex, float2(along*.31, p.y*.012+.3));
        float foot = saturate(1-i.positionOS.y/(.35+a.r*1.3))*step(-.4, i.positionOS.y); foot *= foot; float streak = smoothstep(.55, .85, c.r)*.5+smoothstep(.6, .9, a.g)*.3;
        s.albedo *= lerp(1, float3(.60, .55, .48), foot*.62*wall); s.albedo *= 1-.20*streak*wall; s.albedo *= lerp(1, lerp(.90, 1.08, a.r), wall); s.smoothness *= 1-.4*foot*wall;
    }
    #endif
    // Grain of the material where the texture runs out of detail.
    [branch] if (d < 9 && _NxQuality.w > .5) { float3 g = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv*5.3+.2), _Surface.z); s.normalWS = normalize(s.normalWS+(t*g.x+b*g.y)*.45*saturate((9-d)/6)); }
}
NxSurface NxEvaluate(NxVaryings i, float3 viewWS)
{
    NxSurface s; float2 uv = i.uv*_Surface.w+_Scroll.xy*_Time.y; float edge; NxClipReveal(i.positionOS, edge);
    float4 tex = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv); float4 m = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, uv);
    s.alpha = tex.a*_Color.a*_Scroll.z;
    float3 nTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv), _Surface.z);
    float3 n = NxUnit(i.normalWS), t = NxUnit(i.tangentWS.xyz-n*dot(n, i.tangentWS.xyz)+1e-4*n.zxy), b = cross(n, t)*i.tangentWS.w;
    s.normalWS = normalize(t*nTS.x+b*nTS.y+n*max(nTS.z, 1e-3));
    float ao = i.color.r, wear = i.color.g, rnd = i.color.b, mask = i.color.a;
    s.albedo = tex.rgb*_Color.rgb*lerp(.93, 1.07, rnd); s.metallic = _Surface.x*m.r; s.smoothness = saturate(_Surface.y*m.a*2); s.occlusion = ao*lerp(1, m.g, .8); s.coat = _Detail.y;
    // edge wear breaks up along the height map, dirt settles where light does not reach
    float worn = smoothstep(.35, .8, wear*_Detail.x*(.55+m.b)); s.albedo = lerp(s.albedo, _WearColor.rgb, worn*.8); s.metallic = lerp(s.metallic, .9, worn*.7); s.coat *= 1-worn;
    float macro = NxNoise(i.positionWS*.23)*.6+NxNoise(i.positionWS*1.7)*.4; s.albedo *= lerp(.86, 1.06, macro); s.albedo *= lerp(float3(.72, .68, .63), 1, saturate(ao*1.25)); s.smoothness *= lerp(.75, 1, ao);
    s.emission = _Emission.rgb;
    #ifdef NX_WORLD
    [branch] if (_NxAirTint.w > .5) NxAged(i, n, t, b, uv, s);
    float up = saturate(s.normalWS.y), wetness = _NxWeather.x*saturate(.35+up); if (wetness > .001) wetness *= NxOpenSky(i.positionWS);
    if (wetness > .001)
    {
        // A film of water darkens and polishes everything, flat ground collects puddles that fill with the rain.
        float puddle = NxPuddle(i.positionWS.xz)*step(.96, i.normalWS.y);
        s.albedo *= 1-.45*wetness; s.metallic *= 1-puddle*wetness*.8; s.smoothness = lerp(s.smoothness, lerp(.78, .97, puddle), wetness*lerp(.7, 1, puddle)); float3 flatN = i.normalWS;
        if (_NxQuality.z > .5 && _NxWeather.w > .01 && puddle > .01) { float2 r = NxRipples(i.positionWS.xz, _NxWeather.w)*saturate(1-distance(i.positionWS, _WorldSpaceCameraPos)/28); flatN = normalize(flatN+float3(r.x, 0, r.y)*.22); }
        s.normalWS = normalize(lerp(s.normalWS, flatN, puddle*wetness));
    }
    #endif
    NxShiny(i.positionOS, s.normalWS, viewWS, mask, s.albedo, s.metallic, s.smoothness, s.emission);
    // supernatural energy climbs over the surface, weapon heat and hit flash
    float en = _State.z; if (en > .001) { float w = NxFbm(i.positionOS*6+float3(0, -_Time.y*1.6, 0)); float fr = pow(1-saturate(dot(s.normalWS, viewWS)), 2.2); float vein = smoothstep(.09, 0, abs(w-.5)); s.emission += _RevealColor.rgb*en*(vein*2.2+fr*2.6+.10); s.albedo *= 1-.35*en; }
    s.emission += float3(1, .28, .05)*_State.w*_State.w*4*saturate(wear+.35);
    s.emission += _RevealColor.rgb*edge*edge*7; s.emission += (s.albedo*1.1+.03+pow(1-saturate(dot(s.normalWS, viewWS)), 2.2)*float3(1.9, 1.6, 1.3))*saturate(_State.y);
    #ifdef NX_WORLD
    NxApplyAnomaly(i.positionWS, NxUnit(i.normalWS), s.albedo, s.metallic, s.smoothness, s.emission);
    #endif
    return s;
}
half4 NxLight(NxVaryings i, NxSurface s, float3 viewWS)
{
    SurfaceData d = (SurfaceData)0; d.albedo = s.albedo; d.metallic = s.metallic; d.smoothness = s.smoothness; d.normalTS = half3(0, 0, 1); d.emission = s.emission; d.occlusion = s.occlusion; d.alpha = s.alpha; d.clearCoatMask = s.coat; d.clearCoatSmoothness = .93;
    #ifdef NX_FIGURE
    d.emission += NxFigureRim(s.normalWS, viewWS, i.positionWS);
    #endif
    return NxPBR(NxInputData(i.positionWS, i.positionCS, s.normalWS, viewWS), d);
}
half4 NxForward(NxVaryings i) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i); NX_LENS(i) NxPeek(i.positionWS, i.positionCS.xy); NxOwnBody(i.positionCS.xy); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); NxSurface s = NxEvaluate(i, v);
    half4 c = NxLight(i, s, v); c.rgb = NxFog(c.rgb, i.positionWS); return c;
}

NxVaryings NxShadowVertex(NxAttributes i) { NxVaryings o = NxVertex(i); o.positionCS = NxShadowClip(o.positionWS, o.normalWS); return o; }
#ifdef NX_CUTOUT
// A clump of leaves is one card. Smaller leaves cut into it from the border and tear holes, so the outline is no longer that of a card.
float NxLeafAlpha(float2 uv)
{
    uv *= _Surface.w; float a = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv).a; if (_NxAirTint.w < .5 || _Detail.z < .01) return a;
    float2 q = float2(uv.x*.8-uv.y*.6, uv.x*.6+uv.y*.8)*2.6; float small = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, q).a, open = SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, uv*.9+.21, 0).g; return a*lerp(1, small, smoothstep(.42, .62, open));
}
#endif
void NxAlphaClip(NxVaryings i)
{
    float e; NxClipReveal(i.positionOS, e);
    #ifdef NX_CUTOUT
    clip(NxLeafAlpha(i.uv)-_Detail.w);
    #endif
}
half4 NxDepthFragment(NxVaryings i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); NX_LENS(i) NxPeek(i.positionWS, i.positionCS.xy); NxOwnBody(i.positionCS.xy); NxAlphaClip(i); return i.positionCS.z; }
float4 NxMotionFragment(NxMotionVaryings i) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i); float e; NxClipReveal(i.positionOS, e);
    #ifdef NX_CUTOUT
    clip(NxLeafAlpha(i.uv)-_Detail.w);
    #endif
    return NxMotionOutput(i);
}
half4 NxDepthNormalsFragment(NxVaryings i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); NX_LENS(i) NxPeek(i.positionWS, i.positionCS.xy); NxOwnBody(i.positionCS.xy); NxAlphaClip(i); return half4(NxUnit(i.normalWS), 0); }
#endif
