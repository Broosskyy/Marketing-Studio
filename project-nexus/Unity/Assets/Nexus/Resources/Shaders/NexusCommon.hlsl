#ifndef NEXUS_COMMON_INCLUDED
#define NEXUS_COMMON_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/MotionVectorsCommon.hlsl"
float4 _NxAnomaly;                              // field of the invading reality: xyz centre, w radius. The light of figures needs it too
#include "NexusLight.hlsl"

// Shared by all Nexus shaders: scene values, noise, fog, the anomaly, sun with cloud and contact shadow, state effects.
// No material properties here, so every shader can own its UnityPerMaterial buffer.

// Scene wide values written by Look, Anomaly and World.
float4 _NxFogColor, _NxFogSun, _NxFogParams;   // params: density, height falloff, base height, sun power
float4 _NxAnomalyParams;                        // x strength, y cell size, z time
float4 _NxWeather;                              // x wetness, y wind, z night 0..1, w falling rain 0..1
float4 _NxSunDir;                               // direction to the light, w 1 = it is the moon
float4 _NxMist;                                 // ground mist: density, height falloff, base height
float4 _NxCloud;                                // cover, brightness, lightning flash, share of the other side
float4 _NxQuality;                              // x scene colour available, y reflection steps, z waves and ripples, w detailed effects
float4 _NxPlayer;
float4 _NxPeek;                                 // xyz the hero, w 1 = giants between camera and hero become see-through
float4 _NxCloudShadow;                          // xy offset, z 1/size, w strength (0 = off)
float4 _NxContact;                              // x strength (0 = off), y length in metres, z steps
float4 _NxDither;                               // x width of dithered edges, y frame offset
float4 _NxAirTint;                              // rgb what haze takes away first, w 1 = the new picture, 0 = the one of 0.3.1
TEXTURE2D(_NxNoiseTex); SAMPLER(sampler_NxNoiseTex);   // tiling: R billow, G fine billow, B streaks, A white noise
TEXTURE2D(_NxDrift); SAMPLER(sampler_NxDrift); float4 _NxDriftAt;   // where petals (r) and leaves (g) gather: corner, 1/size, 1 = there is a map
float2 NxDrift(float2 p, float lod) { if (_NxDriftAt.w < .5) return 0; float2 uv = (p-_NxDriftAt.xy)*_NxDriftAt.z; return any(abs(uv-.5) > .5) ? 0 : SAMPLE_TEXTURE2D_LOD(_NxDrift, sampler_NxDrift, uv, lod).rg; }
float4 _NxLeafA, _NxLeafB;                             // the two colours of the leaves on the ground, w how many
TEXTURE2D(_NxRoof); float4 _NxRoofAt, _NxRoofEye;      // height of whatever lies on top, see Weather.cs: metres per texel, size, 1 = there is a map; the point it lies around

// Some modelled vertices have no usable normal. A plain normalize would give NaN there and bloom would spread it.
float3 NxUnit(float3 v) { float d = dot(v, v); return d > 1e-8 ? v*rsqrt(d) : float3(0, 1, 0); }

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
    float optical = _NxFogParams.x*d*h;
    if (_NxMist.x > 0) { float q = _NxMist.y, dq = v.y*q; optical += _NxMist.x*min(d, 400)*exp(-max(_WorldSpaceCameraPos.y-_NxMist.z, -8)*q)*(abs(dq) > 1e-3 ? (1-exp(-clamp(dq, -20, 20)))/dq : 1); }
    // Haze takes blue away first and gives it back first: near things keep their colour, the middle turns cooler, the distance blue.
    float3 amount = 1-exp(-optical*(_NxAirTint.w > .5 ? _NxAirTint.rgb : 1)); float sun = pow(saturate(dot(dir, _NxSunDir.xyz)), _NxFogParams.w);
    return lerp(color, _NxFogColor.rgb+_NxFogSun.rgb*sun, saturate(amount));
}

// Height of whatever lies on top at a place close to the camera.
float NxRoofAt(float2 p) { if (_NxRoofAt.z < .5) return -9999; int s = (int)_NxRoofAt.y; int2 c = (int2)floor(p/_NxRoofAt.x); return LOAD_TEXTURE2D_LOD(_NxRoof, ((c%s)+s)%s, 0).r; }
// 1 where rain gets to, 0 under roofs, arches and trees of stone. The border frays like the edge of a dry spot.
float NxOpenSky(float3 p)
{
    if (_NxRoofAt.z < .5) return 1; float2 o = abs(p.xz-_NxRoofEye.xz)/_NxRoofAt.x; if (max(o.x, o.y) > _NxRoofAt.y*.5-2) return 1;
    float n = SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, p.xz*.09, 0).g-.5; float2 q = p.xz/_NxRoofAt.x-.5+n*.9, c = floor(q), f = q-c; f = f*f*(3-2*f); float4 h; c = (c+.5)*_NxRoofAt.x; float s = _NxRoofAt.x;
    h = float4(NxRoofAt(c), NxRoofAt(c+float2(s, 0)), NxRoofAt(c+float2(0, s)), NxRoofAt(c+s)); h = step(h, p.y+.7); return lerp(lerp(h.x, h.y, f.x), lerp(h.z, h.w, f.x), f.y);
}
// Where water gathers on flat ground, 0..1. It fills with the rain.
float NxPuddle(float2 p) { float level = NxNoise(float3(p*.35, 3))*.75+NxNoise(float3(p*1.3, 8))*.25; return smoothstep(.70-.16*_NxWeather.x, .78-.16*_NxWeather.x, level); }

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
    // Loud at the front, calm behind it: the ground turns into a dark board on which fighters and warning circles stand out. Trees, lamps and walls keep more of the colours.
    float c = _NxAnomalyParams.y, inside = _NxAnomaly.w-length(p-_NxAnomaly.xyz), front = saturate(1-inside/5), loud = saturate(1-inside/15), plane = step(.7, n.y);
    float3 q = p/c, id = floor(q+n*.01); float r = NxHash3(id+floor(_Time.y*.35+NxHash3(id)*9)*.13), share = lerp(lerp(.13, .008, plane), .36, loud*loud);
    float lum = dot(albedo, float3(.3,.6,.1)); bool glow = r < share; float3 pal = glow ? NxPalette[min((int)(r/share*5), 4)] : lerp(NxPalette[5]*.35, NxPalette[5]*lerp(1.6, .95, plane), floor(lum*4)/4);
    float3 away = step(.5, abs(n)), wide = fwidth(q); float fine = saturate(1.4-max(wide.x, max(wide.y, wide.z))*2.2);
    float3 f = lerp(abs(frac(q)-.5)*2, 0, away); float grid = step(.88, max(f.x, max(f.y, f.z)))*fine;
    // every tenth line carries light, a slow wave runs along it from the middle to the front
    float3 tile = lerp(abs(frac(q*.1)-.5)*20, 0, away); float board = plane*smoothstep(9.72-max(wide.x, wide.z)*1.5, 9.86, max(tile.x, max(tile.y, tile.z)));
    float wave = frac(length(p-_NxAnomaly.xyz)*.021-_Time.y*.16); wave = wave*wave*wave;
    albedo = lerp(albedo, pal*(1-grid*(glow ? .85 : .6)), m); metallic = lerp(metallic, 0, m); smoothness = lerp(smoothness, .5, m);
    emission = lerp(emission, pal*(glow ? lerp(.30, .55, loud) : .03)*(1-grid)+lerp(NxPalette[5]*2.2, NxPalette[1]*.55, wave)*board*(.35+wave)+NxPalette[1]*front*front*3*(1-grid), m);
}


float NxIgn(float2 pixel) { return frac(52.9829189*frac(dot(pixel+_NxDither.y, float2(.06711056, .00583715)))); }
// Whatever comes closer to the lens than half a metre dissolves in a fine pattern, so that the view never looks into a body. w is the depth of the pixel.
// Small bodies have a closer lens: _NxNearBy is their size compared with a person, 0 if nobody has set it.
float _NxNearBy;
void NxNear(float4 pixel) { float k = _NxNearBy > 0 ? _NxNearBy : 1, w = pixel.w/k; if (w < .6) clip(smoothstep(.18, .6, w)-NxIgn(pixel.xy)-.001); }

// The hero's own body with everything that hangs on it, when a wall leaves the lens no room behind it: _NxOwn is the share that is not drawn then.
// Whose body it is says a bit of the rendering layers, see NxModel.Layer.
float _NxOwn;
void NxOwnBody(float2 pixel) { if (_NxOwn > .001 && (asuint(unity_RenderingLayer.x) & 0x100u) != 0) clip(1-_NxOwn-NxIgn(pixel)-.001); }

// Cloud thickness at a point of the layer. Sky and cloud shadow share it, so a shadow lies where a cloud stands.
#define NX_CLOUD_HEIGHT 900
// How far a point lies inside a cloud, below 0 it is open sky. Some regions of the sky stay open, others fill up.
float NxCloudField(float2 uv, float lod)
{
    float4 n = SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, uv, lod); float edge = .70-_NxCloud.x*.50;
    if (_NxAirTint.w > .5) edge += (.5-SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, uv*.25+.37, lod).r)*.34*saturate(1.5-_NxCloud.x*1.6);
    return n.r*.72+n.g*.28-edge;
}
float NxCloudAt(float2 uv, float lod) { return smoothstep(0, .28, NxCloudField(uv, lod)); }
float NxCloudShade(float3 p)
{
    if (_NxCloudShadow.w <= .001) return 1;
    float2 uv = (p.xz+_NxSunDir.xz/max(_NxSunDir.y, .15)*max(NX_CLOUD_HEIGHT-p.y, 0))*_NxCloudShadow.z+_NxCloudShadow.xy;
    return 1-_NxCloudShadow.w*NxCloudAt(uv, 1);
}

// Short ray toward the sun through the depth texture. Only active when a depth prepass exists (see Look.Refresh).
float NxContactShade(float3 p, float3 l, float2 pixel)
{
    int steps = (int)_NxContact.z; if (_NxContact.x <= .001 || steps < 1) return 1;
    float2 dim = _CameraDepthTexture_TexelSize.zw; float start = NxIgn(pixel); float dist = distance(p, _WorldSpaceCameraPos); if (dist > 45) return 1;
    float len = _NxContact.y*(1+dist*.05), hit = 0;
    [loop] for (int k = 0; k < min(steps, 16); k++)
    {
        float3 q = p+l*len*((k+start)/steps+.02); float4 c = TransformWorldToHClip(q); float2 uv = c.xy/c.w*.5+.5;
        #if UNITY_UV_STARTS_AT_TOP
        uv.y = 1-uv.y;
        #endif
        if (any(uv < 0) || any(uv > 1)) break;
        float scene = LinearEyeDepth(LOAD_TEXTURE2D_LOD(_CameraDepthTexture, uint2(uv*dim), 0).r, _ZBufferParams), d = c.w-scene;
        if (d > .012+dist*.002 && d < .28) { hit = 1; break; }
    }
    return 1-hit*_NxContact.x*saturate((45-dist)/15);
}

// Rings of falling drops on a flat surface: slope of the water in xz.
float2 NxRipples(float2 p, float amount)
{
    float2 slope = 0;
    [unroll] for (int k = 0; k < 2; k++)
    {
        float2 q = p*(k == 0 ? 2.6 : 3.7)+k*5.3, id = floor(q); float h = NxHash(id+k*17), t = frac(_Time.y*(.9+h*.5)+h*7); float2 d = frac(q)-.5-(float2(NxHash(id+3), NxHash(id+9))-.5)*.4; float r = length(d);
        float wave = sin((r-t*.45)*50)*saturate(1-abs(r-t*.45)*11)*(1-t)*step(1-amount, NxHash(id+floor(_Time.y*(.9+h*.5)+h*7)));
        slope += d/max(r, 1e-3)*wave*saturate((.5-r)*6);
    }
    return slope;
}

Light NxSun(InputData d, half4 shadowMask, AmbientOcclusionFactor ao)
{
    Light sun = GetMainLight(d, shadowMask, ao); float s = NxCloudShade(d.positionWS); if (sun.shadowAttenuation > .01) s *= NxContactShade(d.positionWS, sun.direction, d.positionCS.xy);
    sun.shadowAttenuation *= s*d.vertexLighting.y; return sun;
}

InputData NxInputData(float3 positionWS, float4 positionCS, float3 normalWS, float3 viewWS)
{
    InputData d = (InputData)0; d.positionWS = positionWS; d.positionCS = positionCS; d.normalWS = normalWS; d.viewDirectionWS = viewWS; d.shadowCoord = TransformWorldToShadowCoord(positionWS);
    // Vertex light is not used in this game. Its place carries how bright reflections are here (x) and how much sun gets in (y).
    NxAmbient a = NxAmbientAt(positionWS, normalWS); d.bakedGI = a.light; d.vertexLighting = half3(a.mirror, a.sun, 0);
    #ifdef NX_FIGURE
    d.bakedGI += NxFigureFill(normalWS, viewWS);
    #endif
    d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(positionCS); d.shadowMask = half4(1, 1, 1, 1); return d;
}

half3 NxMirror(InputData d, float3 dir, float rough, half occlusion) { return GlossyEnvironmentReflection(dir, d.positionWS, rough, occlusion, d.normalizedScreenSpaceUV)*d.vertexLighting.x; }

// GlobalIllumination of URP with reflections that fit the room and corners that do not go black.
half3 NxIndirect(BRDFData brdf, BRDFData coat, float mask, InputData d, float ao)
{
    float ndv = saturate(dot(d.normalWS, d.viewDirectionWS)), fresnel = Pow4(1-ndv), hidden = saturate(pow(ndv+ao, exp2(-16*brdf.roughness-1))-1+ao); float3 r = reflect(-d.viewDirectionWS, d.normalWS);
    half3 col = d.bakedGI*brdf.diffuse*NxCorner(ao, brdf.albedo)+NxMirror(d, r, brdf.perceptualRoughness, lerp(_NxRooms.w, 1, hidden))*EnvironmentBRDFSpecular(brdf, fresnel);
    #if defined(_CLEARCOAT) || defined(_CLEARCOATMAP)
    half cf = kDielectricSpec.x+kDielectricSpec.a*fresnel; col = col*(1-cf*mask)+NxMirror(d, r, coat.perceptualRoughness, ao)*mask*cf;
    #endif
    return col;
}

// Lamps: no point of a lamp burns out, and what the surroundings throw back reaches the sides that face away.
#define NX_LAMP_MOST 3
float3 NxBounce(Light l, float3 n) { return l.color*(min(l.distanceAttenuation, 1)*_NxRooms.y*(1-.75*saturate(dot(n, l.direction)))); }

// UniversalFragmentPBR of URP 17 with NxSun instead of the plain main light. Light layers, decals and lightmaps are not used in this game.
half4 NxPBR(InputData inputData, SurfaceData surface)
{
    BRDFData brdf; InitializeBRDFData(surface, brdf); BRDFData coat = CreateClearCoatBRDFData(surface, brdf); half4 shadowMask = half4(1, 1, 1, 1); AmbientOcclusionFactor ao = CreateAmbientOcclusionFactor(inputData, surface);
    Light sun = NxSun(inputData, shadowMask, ao); half3 col = NxIndirect(brdf, coat, surface.clearCoatMask, inputData, ao.indirectAmbientOcclusion), back = 0;
    col += LightingPhysicallyBased(brdf, coat, sun, inputData.normalWS, inputData.viewDirectionWS, surface.clearCoatMask, false);
    #if defined(_ADDITIONAL_LIGHTS)
    uint count = GetAdditionalLightsCount();
    LIGHT_LOOP_BEGIN(count)
        Light light = GetAdditionalLight(lightIndex, inputData, shadowMask, ao); back += NxBounce(light, inputData.normalWS); light.distanceAttenuation = min(light.distanceAttenuation, NX_LAMP_MOST); col += LightingPhysicallyBased(brdf, coat, light, inputData.normalWS, inputData.viewDirectionWS, surface.clearCoatMask, false);
    LIGHT_LOOP_END
    col += back*brdf.diffuse*lerp(_NxRooms.w, 1, ao.indirectAmbientOcclusion);
    #endif
    return half4(col+surface.emission, surface.alpha);
}

// Motion vectors for everything that moves, needed by TAA, STP and motion blur.
struct NxMotionAttributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; float3 positionOld : TEXCOORD4; UNITY_VERTEX_INPUT_INSTANCE_ID };
struct NxMotionVaryings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; float3 positionOS : TEXCOORD1; float4 now : TEXCOORD2; float4 before : TEXCOORD3; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
NxMotionVaryings NxMotionVertex(NxMotionAttributes i)
{
    NxMotionVaryings o = (NxMotionVaryings)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float4 p = float4(i.positionOS.xyz, 1);
    o.positionCS = TransformObjectToHClip(p.xyz); o.now = mul(_NonJitteredViewProjMatrix, mul(UNITY_MATRIX_M, p)); float4 q = unity_MotionVectorsParams.x == 1 ? float4(i.positionOld, 1) : p; o.before = mul(_PrevViewProjMatrix, mul(UNITY_PREV_MATRIX_M, q));
    o.uv = i.uv; o.positionOS = p.xyz; return o;
}
float4 NxMotionOutput(NxMotionVaryings i) { return float4(CalcNdcMotionVectorFromCsPositions(i.now, i.before), 0, 0); }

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
#endif
