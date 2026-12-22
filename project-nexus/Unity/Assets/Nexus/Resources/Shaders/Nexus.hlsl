#ifndef NEXUS_INCLUDED
#define NEXUS_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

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

// Scene wide values written by WorldLook and AnomalyField.
float4 _NxFogColor, _NxFogSun, _NxFogParams;   // params: density, height falloff, base height, sun power
float4 _NxAnomaly;                              // xyz centre, w radius
float4 _NxAnomalyParams;                        // x strength, y cell size, z time
float4 _NxWeather;                              // x wetness, y wind, z night 0..1, w snow
float4 _NxSunDir;
float4 _NxPlayer;

float NxHash(float2 p) { p = frac(p*float2(123.34, 456.21)); p += dot(p, p+45.32); return frac(p.x*p.y); }
float NxHash3(float3 p) { p = frac(p*.1031); p += dot(p, p.zyx+31.32); return frac((p.x+p.y)*p.z); }
float NxNoise(float3 x)
{
    float3 i = floor(x), f = frac(x); f = f*f*(3-2*f);
    return lerp(lerp(lerp(NxHash3(i), NxHash3(i+float3(1,0,0)), f.x), lerp(NxHash3(i+float3(0,1,0)), NxHash3(i+float3(1,1,0)), f.x), f.y),
                lerp(lerp(NxHash3(i+float3(0,0,1)), NxHash3(i+float3(1,0,1)), f.x), lerp(NxHash3(i+float3(0,1,1)), NxHash3(i+float3(1,1,1)), f.x), f.y), f.z);
}
float NxFbm(float3 p) { return NxNoise(p)*.5+NxNoise(p*2.03+7.1)*.27+NxNoise(p*4.1+3.7)*.15+NxNoise(p*8.3)*.08; }

float3 NxFog(float3 color, float3 positionWS)
{
    float3 v = positionWS-_WorldSpaceCameraPos; float d = length(v); float3 dir = v/max(d, 1e-3);
    float k = max(_NxFogParams.y, 1e-5), dy = v.y*k;
    float h = exp(-max(_WorldSpaceCameraPos.y-_NxFogParams.z, -40)*k)*(abs(dy) > 1e-3 ? (1-exp(-dy))/dy : 1);
    float amount = 1-exp(-_NxFogParams.x*d*h); float sun = pow(saturate(dot(dir, _NxSunDir.xyz)), _NxFogParams.w);
    return lerp(color, _NxFogColor.rgb+_NxFogSun.rgb*sun, saturate(amount));
}

// The invading game reality: within the field, surfaces snap to cells and burn in palette colours.
static const float3 NxPalette[6] = { float3(1,.03,.25), float3(.02,.69,.87), float3(.39,.87,.04), float3(1,.69,.01), float3(1,.19,.01), float3(.07,.02,.26) };
float NxAnomalyMask(float3 p)
{
    if (_NxAnomaly.w <= .01) return 0;
    float c = max(_NxAnomalyParams.y, .05); float3 cell = (floor(p/c)+.5)*c;
    float edge = _NxAnomaly.w-length(cell-_NxAnomaly.xyz)+(NxHash3(floor(p/c)+17)-.5)*7;
    return step(0, edge)*_NxAnomalyParams.x;
}
void NxApplyAnomaly(float3 p, float3 n, inout float3 albedo, inout float metallic, inout float smoothness, inout float3 emission)
{
    float m = NxAnomalyMask(p); if (m <= 0) return;
    float c = _NxAnomalyParams.y; float3 q = p/c, id = floor(q+n*.01); float r = NxHash3(id+floor(_Time.y*.35+NxHash3(id)*9)*.13);
    float lum = dot(albedo, float3(.3,.6,.1)); int k = (int)(r*23); float3 pal = k < 6 ? NxPalette[k] : lerp(NxPalette[5]*.5, NxPalette[5]*1.6, floor(lum*4)/4);
    float3 f = abs(frac(q)-.5)*2; f = lerp(f, 0, step(.5, abs(n))); float grid = step(.88, max(f.x, max(f.y, f.z)));
    float front = saturate(1-(_NxAnomaly.w-length(p-_NxAnomaly.xyz))/5);
    albedo = lerp(albedo, pal*(1-grid*.85), m); metallic = lerp(metallic, 0, m); smoothness = lerp(smoothness, .55, m);
    emission = lerp(emission, pal*(k < 6 ? .55 : .04)*(1-grid)+NxPalette[1]*front*front*3*(1-grid), m);
}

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
    p = NxWind(p, _Detail.z*saturate(i.positionOS.y*.35));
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

// Shiny families: 1 liquid metal, 2 living veins, 3 galaxy, 4 hologram, 5 plasma, 6 pixel storm.
void NxShiny(float3 p, float3 n, float3 v, float mask, inout float3 albedo, inout float metallic, inout float smoothness, inout float3 emission)
{
    int f = (int)round(_Scroll.w); if (f == 0) return;
    float t = _Time.y; float fr = pow(1-saturate(dot(n, v)), 3); float3 a = _ShinyA.rgb, b = _ShinyB.rgb;
    if (f == 1) { float w = NxFbm(p*5+float3(0, t*.35, 0)+NxFbm(p*3-t*.2)*2.5); float band = smoothstep(.42, .58, frac(w*3)); albedo = lerp(a, b, band); metallic = 1; smoothness = lerp(.96, .80, band); emission += a*fr*.25; }
    else if (f == 2) { float c = abs(NxFbm(p*9+t*.08)-.5); float vein = smoothstep(.045, .0, c); float pulse = .35+.65*pow(.5+.5*sin(t*2.4-p.y*7), 4); emission += (a*vein*4+b*mask*5)*pulse; albedo *= .8; }
    else if (f == 3) { float3 q = reflect(-v, n)*3+p*2; float neb = NxFbm(q+t*.05); float s = step(.985, NxHash3(floor(q*34+t*.02))); albedo = lerp(a*.08, b*.30, neb); metallic = .4; smoothness = .93; emission += (lerp(a, b, neb)*pow(neb, 3)*1.6+s*2.2)*(1-fr)+lerp(a, b, .5)*fr*1.2; }
    else if (f == 4) { float h = frac(dot(n, v)*1.6+p.y*.8+t*.05); float3 rainbow = saturate(abs(frac(h+float3(0,.667,.333))*6-3)-1); float scan = .75+.25*sin(p.y*420+t*9); albedo = lerp(albedo*.35, rainbow, .55); metallic = .85; smoothness = .92; emission += rainbow*(fr*1.6+.10)*scan; }
    else if (f == 5) { float w = NxFbm(p*7+float3(t*.4, -t*.9, 0)); float e = pow(saturate(1-abs(w-.5)*6), 3); emission += lerp(b, a, w)*e*3.2+a*fr*1.8; albedo *= .45; }
    else { float3 q = floor(p*48); float r = NxHash3(q+floor(t*3+NxHash3(q)*7)); float on = step(.80, r); float3 c = NxPalette[(int)(NxHash3(q+3)*5)]; albedo = lerp(albedo, c, on); emission += c*on*1.4; smoothness = lerp(smoothness, .4, on); }
}

struct NxSurface { float3 albedo; float metallic, smoothness, occlusion, alpha, coat; float3 normalWS, emission; };
NxSurface NxEvaluate(NxVaryings i, float3 viewWS)
{
    NxSurface s; float2 uv = i.uv*_Surface.w+_Scroll.xy*_Time.y; float edge; NxClipReveal(i.positionOS, edge);
    float4 tex = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, uv); float4 m = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, uv);
    s.alpha = tex.a*_Color.a*_Scroll.z;
    float3 nTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv), _Surface.z);
    float3 n = normalize(i.normalWS), t = normalize(i.tangentWS.xyz-n*dot(n, i.tangentWS.xyz)+1e-5), b = cross(n, t)*i.tangentWS.w;
    s.normalWS = normalize(t*nTS.x+b*nTS.y+n*max(nTS.z, 1e-3));
    float ao = i.color.r, wear = i.color.g, rnd = i.color.b, mask = i.color.a;
    s.albedo = tex.rgb*_Color.rgb*lerp(.93, 1.07, rnd); s.metallic = _Surface.x*m.r; s.smoothness = saturate(_Surface.y*m.a*2); s.occlusion = ao*lerp(1, m.g, .8); s.coat = _Detail.y;
    // edge wear breaks up along the height map, dirt settles where light does not reach
    float worn = smoothstep(.35, .8, wear*_Detail.x*(.55+m.b)); s.albedo = lerp(s.albedo, _WearColor.rgb, worn*.8); s.metallic = lerp(s.metallic, .9, worn*.7); s.coat *= 1-worn;
    float macro = NxNoise(i.positionWS*.23)*.6+NxNoise(i.positionWS*1.7)*.4; s.albedo *= lerp(.86, 1.06, macro); s.albedo *= lerp(float3(.62, .56, .50), 1, saturate(ao*1.25)); s.smoothness *= lerp(.75, 1, ao);
    s.emission = _Emission.rgb;
    #ifdef NX_WORLD
    float up = saturate(s.normalWS.y); float puddle = smoothstep(.52, .62, NxNoise(float3(i.positionWS.xz*.35, 3)))*step(.96, i.normalWS.y); float wet = _NxWeather.x*saturate(.35+up);
    s.albedo *= 1-.45*wet; s.smoothness = lerp(s.smoothness, lerp(.78, .97, puddle), wet*lerp(.7, 1, puddle)); s.normalWS = normalize(lerp(s.normalWS, i.normalWS, puddle*wet));
    #endif
    NxShiny(i.positionOS, s.normalWS, viewWS, mask, s.albedo, s.metallic, s.smoothness, s.emission);
    // supernatural energy climbs over the surface, weapon heat and hit flash
    float en = _State.z; if (en > .001) { float w = NxFbm(i.positionOS*6+float3(0, -_Time.y*1.6, 0)); float fr = pow(1-saturate(dot(s.normalWS, viewWS)), 2.2); float vein = smoothstep(.09, 0, abs(w-.5)); s.emission += _RevealColor.rgb*en*(vein*2.2+fr*2.6+.10); s.albedo *= 1-.35*en; }
    s.emission += float3(1, .28, .05)*_State.w*_State.w*4*saturate(wear+.35);
    s.emission += _RevealColor.rgb*edge*edge*7; s.emission = lerp(s.emission, float3(1.6, 1.4, 1.2), saturate(_State.y)*.65);
    #ifdef NX_WORLD
    NxApplyAnomaly(i.positionWS, normalize(i.normalWS), s.albedo, s.metallic, s.smoothness, s.emission);
    #endif
    return s;
}
InputData NxInput(NxVaryings i, float3 normalWS, float3 viewWS)
{
    InputData d = (InputData)0; d.positionWS = i.positionWS; d.positionCS = i.positionCS; d.normalWS = normalWS; d.viewDirectionWS = viewWS; d.shadowCoord = TransformWorldToShadowCoord(i.positionWS);
    d.bakedGI = SampleSH(normalWS); d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS); d.shadowMask = half4(1, 1, 1, 1); return d;
}
half4 NxLight(NxVaryings i, NxSurface s, float3 viewWS)
{
    SurfaceData d = (SurfaceData)0; d.albedo = s.albedo; d.metallic = s.metallic; d.smoothness = s.smoothness; d.normalTS = half3(0, 0, 1); d.emission = s.emission; d.occlusion = s.occlusion; d.alpha = s.alpha; d.clearCoatMask = s.coat; d.clearCoatSmoothness = .93;
    return UniversalFragmentPBR(NxInput(i, s.normalWS, viewWS), d);
}
half4 NxForward(NxVaryings i) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i); float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); NxSurface s = NxEvaluate(i, v);
    half4 c = NxLight(i, s, v); c.rgb = NxFog(c.rgb, i.positionWS); return c;
}

float3 _LightDirection, _LightPosition;
float4 NxShadowClip(float3 p, float3 n)
{
    #if _CASTING_PUNCTUAL_LIGHT_SHADOW
    float3 l = normalize(_LightPosition-p);
    #else
    float3 l = _LightDirection;
    #endif
    return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(p, n, l)));
}
NxVaryings NxShadowVertex(NxAttributes i) { NxVaryings o = NxVertex(i); o.positionCS = NxShadowClip(o.positionWS, o.normalWS); return o; }
void NxAlphaClip(NxVaryings i)
{
    float e; NxClipReveal(i.positionOS, e);
    #ifdef NX_CUTOUT
    clip(SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv*_Surface.w).a-_Detail.w);
    #endif
}
half4 NxDepthFragment(NxVaryings i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); NxAlphaClip(i); return i.positionCS.z; }
half4 NxDepthNormalsFragment(NxVaryings i) : SV_Target { UNITY_SETUP_INSTANCE_ID(i); NxAlphaClip(i); return half4(NormalizeNormalPerPixel(i.normalWS), 0); }
#endif
