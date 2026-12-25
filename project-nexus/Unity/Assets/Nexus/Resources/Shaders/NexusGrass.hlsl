#ifndef NEXUS_GRASS_INCLUDED
#define NEXUS_GRASS_INCLUDED
#include "NexusCommon.hlsl"

// Blades without instancing keywords and without buffers: a patch of 4 x 4 m is one small mesh, drawn once per cell of the ground near the camera.
// Which blade stands where comes from whole numbers (cell, blade), so all three levels of detail grow the same blades in the same places.
#define NX_CELLS 255
#define NX_KINDS 5
float4 _Cells[NX_CELLS];                        // corner of the cell in whole patches of 4 m
float4 _Area;                                   // corner xz, 1/size xz
float4 _Land;                                   // lowest height, range, texels of the cover map per metre x and z
float4 _Grass;                                  // blades per patch, how far they reach, width factor, distance up to which all of them stand
float4 _KindA[NX_KINDS];                        // height, spread of heights, width, how far wind bends it
float4 _KindB[NX_KINDS];                        // ear like corn, share of flowers, density, shine
float4 _KindRoot[NX_KINDS], _KindTip[NX_KINDS], _KindDry[NX_KINDS];   // w of the last: share of dry blades
float4 _Bloom[NX_KINDS];                        // colours of the flowers
TEXTURE2D(_Heights); SAMPLER(sampler_Heights);
TEXTURE2D(_Cover); SAMPLER(sampler_Cover);      // R how much grows, G kind

// Scene wide, written by Meadow.
#define NX_GUSTS 6
float4 _NxGusts[NX_GUSTS];                      // centre xz, radius of the front, power
float4 _NxWind;                                 // direction xz, strength, way of the gusts in metres
float4 _NxTrampleAt;                            // centre xz, 1/size, radius that counts
TEXTURE2D(_NxTrample); SAMPLER(sampler_NxTrample);

struct GrassIn { float3 at : POSITION; float2 part : TEXCOORD0; uint id : SV_InstanceID; };   // side, way along the blade, number of the blade; 0 blade 1 flower, patch inside the cell
struct GrassOut { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; half3 shade : TEXCOORD1; half3 sun : TEXCOORD2; half3 fogMul : TEXCOORD3; half3 fogAdd : TEXCOORD4; };

float3 NxRandom(uint3 v)
{
    v = v*1664525u+1013904223u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; v ^= v >> 16u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y;
    return float3(v >> 8u)/16777216.0;
}
float NxLandAt(float2 p) { return _Land.x+_Land.y*SAMPLE_TEXTURE2D_LOD(_Heights, sampler_Heights, (p-_Area.xy)*_Area.zw, 0).r; }

struct Blade { float3 p, n, colour; float t, gloss; bool gone; };
Blade NxBlade(GrassIn i)
{
    Blade b = (Blade)0; uint sub = (uint)(i.part.y+.5), k = (uint)(i.at.z+.5); int2 patch4 = (int2)round(_Cells[i.id].xy)+int2(sub & 3u, sub >> 2u); uint2 seed = (uint2)(patch4+100000);
    float3 r = NxRandom(uint3(seed, k)), q = NxRandom(uint3(seed, k+7919u)), c = NxRandom(uint3(seed, 99991u));
    float2 root = (patch4+frac(k*float2(.7548777, .5698403)+c.xy+(r.xy-.5)*.07))*4, map = (root-_Area.xy)*_Area.zw;
    b.p = float3(root.x, _Land.x, root.y); b.gone = true;
    float amount = SAMPLE_TEXTURE2D_LOD(_Cover, sampler_Cover, map, 0).r; int kind = (int)(LOAD_TEXTURE2D_LOD(_Cover, int2((root-_Area.xy)*_Land.zw), 0).g*255+.5); if (any(map < 0) || any(map > 1) || amount < .02 || kind >= NX_KINDS) return b;
    float4 ka = _KindA[kind], kb = _KindB[kind]; float ground = NxLandAt(root); float3 at = float3(root.x, ground, root.y), away = at-_WorldSpaceCameraPos; float d = length(away);
    // Fewer and wider blades with the distance. A blade shrinks before it leaves, so nothing pops.
    float full = _Grass.x*kb.z*amount, stand = full*pow(min(1, _Grass.w/max(d, .1)), 1.5), grow = saturate((stand-k)/(stand*.22+1))*saturate((_Grass.y-d)/(_Grass.y*.22))*saturate((d-.3)/.8);
    grow *= smoothstep(0, .35, amount)*(1-NxAnomalyMask(at)); if (grow < .02) return b;
    b.gone = false; float wide = pow(max(full, 1)/max(stand, 1), .62)*_Grass.z;
    float patchy = NxNoise(float3(root*.09, 5)), tall = ka.x*(1-ka.y*r.z)*lerp(.72, 1.16, patchy)*lerp(.55, 1, grow)*step(.02, grow);

    // What bends it: its own way of growing, wind that travels over the field, gusts, feet.
    float2 lean = (q.xy-.5)*.75*(1-kb.x*.6); float2 roll = root*.0135-_NxWind.xy*_NxWind.w*.0135; float gust = SAMPLE_TEXTURE2D_LOD(_NxNoiseTex, sampler_NxNoiseTex, roll, 1).r;
    gust = smoothstep(.30, .85, gust); float quick = sin(_Time.y*(3.2+q.z*2.6)+r.x*6.28+root.x*.7)*.5+sin(_Time.y*7.3+r.y*20)*.18;
    lean += _NxWind.xy*(_NxWind.z*(.16+gust*1.05)+quick*.09*(.4+_NxWind.z*1.4)*(1+gust))*ka.w;
    [unroll] for (int g = 0; g < NX_GUSTS; g++) { float4 f = _NxGusts[g]; if (f.w > .001) { float2 to = root-f.xy; float s = length(to), ring = (s-f.z)/lerp(1.6, 3.2, saturate(f.z/12)); lean += to/max(s, .2)*f.w*(exp(-ring*ring)+.35*step(s, f.z)*exp(-(f.z-s)*.35)); } }
    float press = 0, near = saturate((_NxTrampleAt.w-distance(root, _NxTrampleAt.xy))/3); if (near > 0) { float4 m = SAMPLE_TEXTURE2D_LOD(_NxTrample, sampler_NxTrample, root*_NxTrampleAt.z, 0); press = m.b*near; lean += (m.rg*2-1)*press*1.5; }
    float2 from = root-_NxPlayer.xz; float hero = saturate(1-length(from)/.8)*saturate(1.6-abs(_NxPlayer.y-ground)); lean += from/max(length(from), .05)*hero*1.3; press = max(press, hero*.6);
    float bent = length(lean); lean *= min(1, .93/max(bent, 1e-3)); bent = min(bent, .93); tall *= 1-.62*press;

    float turn = r.x*6.2832; float2 side2 = float2(cos(turn), sin(turn)), face2 = float2(-side2.y, side2.x), look = normalize(away.xz+1e-4), across = float2(-look.y, look.x);
    // A blade seen from its edge would vanish, so it turns a little toward the eye.
    side2 = normalize(side2+across*(dot(side2, across) < 0 ? -.55 : .55)); float3 side = float3(side2.x, 0, side2.y);
    float t = i.part.x > .5 ? 1 : i.at.y; b.t = t; b.p = at+float3(lean.x, 0, lean.y)*tall*pow(t, 1.55); b.p.y = ground-.03+tall*t*(1-.5*bent*bent*t);
    bool stem = k%5u == 0u && q.z < kb.y; float pixel = d*.00095, w = max(ka.z*wide*lerp(.75, 1.25, q.x), pixel);
    if (i.part.x < .5)
    {
        float leaf = 1-t*t*.9, corn = t < .55 ? .34 : t < .95 ? 1.35 : 0; if (stem) leaf *= .5; b.p += side*i.at.x*w*(t > .95 ? 0 : lerp(leaf, corn, kb.x))*.5;
    }
    else
    {
        // The flower: a small bowl on the tip, turned up and a little to the side the stem leans to.
        if (!stem) { b.gone = true; return b; }
        float a = i.at.x*6.2832; float3 up = normalize(float3(lean.x*.9, 1, lean.y*.9)), u = normalize(cross(up, float3(face2.x, 0, face2.y))), v = cross(up, u); float size = (.022+.020*q.y)*pow(wide, .8);
        size = max(size, pixel*1.2); b.p += (u*cos(a)+v*sin(a))*size*i.at.y+up*size*.38*i.at.y; b.n = up;
    }

    float macro = NxNoise(float3(root.x, ground, root.y)*.23)*.6+NxNoise(float3(root.x, ground, root.y)*1.7)*.4; float3 low = _KindRoot[kind].rgb*lerp(.86, 1.06, macro), high = lerp(_KindTip[kind].rgb, _KindTip[kind].rgb*float3(1.18, 1.06, .72), patchy)*lerp(.82, 1.16, r.y);
    if (q.y < _KindDry[kind].w*(.4+1.2*patchy)) high = _KindDry[kind].rgb*lerp(.85, 1.1, r.y);
    // Whole patches are lusher or drier, that is what a meadow looks like from a hill.
    float dry = smoothstep(.45, .8, NxNoise(float3(root*.031, 2))*.65+NxNoise(float3(root*.13, 4))*.35); high = lerp(high*float3(.88, .98, .92), high*float3(1.22, 1.08, .80), dry);
    float dark = lerp(.42, .85, saturate(d/70)); b.colour = lerp(low*lerp(dark, 1, smoothstep(0, .55, t)), high, smoothstep(.12, 1, t)); b.colour *= 1-.25*press; b.gloss = kb.w*t;
    int petal = (int)(saturate(NxNoise(float3(root*.17, 9))*1.5-.25)*(NX_KINDS-1)+q.y*1.3)%NX_KINDS; float3 bloom = _Bloom[petal].rgb*lerp(.85, 1.1, r.y);
    if (i.part.x > .5) b.colour = lerp(float3(.62, .36, .05), bloom, saturate(i.at.y*1.2)); else if (stem && _Bloom[0].w > .5) b.colour = lerp(b.colour, bloom, smoothstep(.45, .8, t)*.85);
    if (i.part.x < .5) b.n = normalize(float3(face2.x*.38+side.x*i.at.x*.30+lean.x*.35, 1, face2.y*.38+side.z*i.at.x*.30+lean.y*.35));
    return b;
}

GrassOut GrassVertex(GrassIn i)
{
    GrassOut o = (GrassOut)0; Blade b = NxBlade(i); if (b.gone) { o.positionCS = float4(2, 2, 2, 1); return o; }
    o.positionWS = b.p; o.positionCS = TransformWorldToHClip(b.p); float3 v = normalize(_WorldSpaceCameraPos-b.p), l = _MainLightPosition.xyz;
    NxAmbient a = NxAmbientAt(b.p, b.n); float wet = _NxWeather.x > .01 ? _NxWeather.x*NxOpenSky(b.p) : 0; float3 colour = b.colour*(1-.30*wet), light = a.light; float open = lerp(.55, 1, b.t);
    #if defined(_ADDITIONAL_LIGHTS)
    // Lamps per vertex, enough for something as thin as a blade.
    InputData inputData = (InputData)0; inputData.positionWS = b.p; inputData.normalWS = b.n; float2 uv = o.positionCS.xy/max(o.positionCS.w, 1e-3)*.5+.5;
    #if UNITY_UV_STARTS_AT_TOP
    uv.y = 1-uv.y;
    #endif
    inputData.normalizedScreenSpaceUV = saturate(uv); uint count = GetAdditionalLightsCount();
    LIGHT_LOOP_BEGIN(count)
        Light lamp = GetAdditionalPerObjectLight(lightIndex, b.p); light += lamp.color*min(lamp.distanceAttenuation, NX_LAMP_MOST)*(.35+.65*saturate(dot(b.n, lamp.direction)));
    LIGHT_LOOP_END
    #endif
    o.shade = colour*light*open*(1+1.0*_NxSunDir.w);   // at night the blades shade each other less, or a meadow turns into a black hole
     float through = pow(saturate(dot(-v, l)), 4)*b.t, glint = pow(saturate(dot(b.n, normalize(l+v))), 24)*(b.gloss+wet*.35);
    o.sun = (colour*(saturate(dot(b.n, l))*.96+through*float3(1.15, 1.25, .45))+glint*.35)*_MainLightColor.rgb*NxCloudShade(b.p)*a.sun*lerp(.62, 1, b.t);
    float3 none = NxFog(0, b.p); o.fogAdd = none; o.fogMul = NxFog(1, b.p)-none; return o;
}
half4 GrassFragment(GrassOut i) : SV_Target
{
    half lit = 1;
    #if defined(MAIN_LIGHT_CALCULATE_SHADOWS)
    // One soft sample is enough between moving blades.
    float4 at = TransformWorldToShadowCoord(i.positionWS); lit = SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, at.xyz); lit = LerpWhiteTo(lit, GetMainLightShadowParams().x);
    if (BEYOND_SHADOW_FAR(at)) lit = 1; lit = lerp(lit, 1, GetMainLightShadowFade(i.positionWS));
    #endif
    return half4((i.shade+i.sun*lit)*i.fogMul+i.fogAdd, 1);
}
struct GrassDepth { float4 positionCS : SV_POSITION; half3 normalWS : TEXCOORD0; };
// The normal is not quite upright, so that Wet.shader does not take a lawn for a puddle.
GrassDepth GrassDepthVertex(GrassIn i) { GrassDepth o = (GrassDepth)0; Blade b = NxBlade(i); o.normalWS = float3(.35, .94, 0); o.positionCS = b.gone ? float4(2, 2, 2, 1) : TransformWorldToHClip(b.p); return o; }
half4 GrassDepthFragment(GrassDepth i) : SV_Target { return i.positionCS.z; }
half4 GrassNormalsFragment(GrassDepth i) : SV_Target { return half4(i.normalWS, 0); }
#endif
