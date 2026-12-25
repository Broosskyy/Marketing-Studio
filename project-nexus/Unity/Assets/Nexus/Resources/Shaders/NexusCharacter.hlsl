#ifndef NEXUS_CHARACTER_INCLUDED
#define NEXUS_CHARACTER_INCLUDED
// Passes and light helpers shared by Skin, Hair, Eye and Cloth.
// The including shader declares first: its UnityPerMaterial buffer with at least
//   float4 _Color, _RevealColor, _Surface, _State; float _Dissolve, _Cutoff;
// and   float NxCharAlpha(float2 uv);   (coverage, 1 when the material has no holes)
//
// Vertex colour as written by Art/nx.py: R occlusion, G edge wear, B random, A mask. Meshes without colours read white.
// _MaskMap: R metallic, G occlusion, B detail (skin: thinness, hair: root 0 to tip 1, cloth: fuzz), A smoothness.

struct NxCharAttributes
{
    float4 positionOS : POSITION;
    float3 normalOS : NORMAL;
    float4 tangentOS : TANGENT;
    float2 uv : TEXCOORD0;
    float4 color : COLOR;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};

struct NxCharVaryings
{
    float4 positionCS : SV_POSITION;
    float2 uv : TEXCOORD0;
    float3 positionWS : TEXCOORD1;
    float3 normalWS : TEXCOORD2;
    float4 tangentWS : TEXCOORD3;
    float4 color : TEXCOORD4;
    float3 positionOS : TEXCOORD5;
    UNITY_VERTEX_INPUT_INSTANCE_ID
    UNITY_VERTEX_OUTPUT_STEREO
};

// 1 = fully there. _State.x is the reveal value the game already drives, _Dissolve the same thing the other way round.
float NxReveal()
{
    return saturate(_State.x)*(1-saturate(_Dissolve));
}

NxCharVaryings NxCharVertex(NxCharAttributes i)
{
    NxCharVaryings o = (NxCharVaryings)0;
    UNITY_SETUP_INSTANCE_ID(i);
    UNITY_TRANSFER_INSTANCE_ID(i, o);
    UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    float3 p = TransformObjectToWorld(i.positionOS.xyz);
    float3 n = TransformObjectToWorldNormal(i.normalOS);
    float rev = NxReveal();
    if (rev < .999)
    {
        float k = saturate(1-(rev*1.35-NxHash3(floor(i.positionOS.xyz*28))*.35));
        p += n*k*k*.06;
    }
    o.positionWS = p;
    o.positionCS = TransformWorldToHClip(p);
    o.normalWS = n;
    o.tangentWS = float4(TransformObjectToWorldDir(i.tangentOS.xyz), i.tangentOS.w*GetOddNegativeScale());
    o.uv = i.uv;
    o.color = i.color;
    o.positionOS = i.positionOS.xyz;
    return o;
}

NxCharVaryings NxCharShadowVertex(NxCharAttributes i)
{
    NxCharVaryings o = NxCharVertex(i);
    o.positionCS = NxShadowClip(o.positionWS, o.normalWS);
    return o;
}

#define NxCharReveal(positionOS, edge) NxCharRevealAt(positionOS, i.positionCS, edge)
void NxCharRevealAt(float3 positionOS, float4 pixel, out float edge)
{
    edge = 0;
    NxNear(pixel);
    NxOwnBody(pixel.xy);
    float rev = NxReveal();
    if (rev >= .999) return;
    float n = NxFbm(positionOS*16)*.75+NxHash3(floor(positionOS*42))*.25;
    float d = rev*1.08-n;
    clip(d-.001);
    edge = saturate(1-d/.09);
}

// Holes and thin edges. With a dither width the edge becomes a screen pattern that temporal anti-aliasing resolves.
void NxCharClip(float2 uv, float2 pixel)
{
    #ifdef NX_CUTOUT
    float soft = _NxDither.x*.45;
    clip(NxCharAlpha(uv)-lerp(_Cutoff-soft*_Cutoff, _Cutoff+soft*(1-_Cutoff), NxIgn(pixel)));
    #endif
}

struct NxFrame { float3 n, t, b; };
NxFrame NxCharFrame(NxCharVaryings i, bool front)
{
    NxFrame f;
    f.n = NxUnit(i.normalWS)*(front ? 1 : -1);
    f.t = NxUnit(i.tangentWS.xyz-f.n*dot(f.n, i.tangentWS.xyz)+1e-4*f.n.zxy);
    f.b = cross(f.n, f.t)*i.tangentWS.w;
    return f;
}
float3 NxToWorld(NxFrame f, float3 v)
{
    return NxUnit(f.t*v.x+f.b*v.y+f.n*max(v.z, 1e-3));
}

// Analytic split-sum fit (Lazarov): x scales F0, y is added.
float2 NxEnvBrdf(float rough, float ndv)
{
    float4 r = rough*float4(-1, -.0275, -.572, .022)+float4(1, .0425, 1.04, -.04);
    float a = min(r.x*r.x, exp2(-9.28*ndv))*r.x+r.y;
    return float2(-1.04, 1.04)*a+r.zw;
}
// One GGX lobe without Fresnel, in URP light units (a light of 1 on a white diffuse surface gives 1).
float NxLobe(float ndh, float ndl, float ndv, float perceptualRoughness)
{
    float a = max(perceptualRoughness*perceptualRoughness, .003);
    return D_GGX(ndh, a)*V_SmithJointGGX(max(ndl, 1e-3), max(ndv, 1e-3), a)*PI;
}

// Energy, hit flash and dissolve edge look the same on suit, skin and cloth.
void NxCharState(NxCharVaryings i, float3 n, float3 v, float edge, inout float3 color)
{
    color += NxFigureRim(n, v, i.positionWS);
    float en = _State.z;
    if (en > .001)
    {
        float w = NxFbm(i.positionOS*6+float3(0, -_Time.y*1.6, 0));
        float fr = pow(1-saturate(dot(n, v)), 2.2);
        color = color*(1-.35*en)+_RevealColor.rgb*en*(smoothstep(.09, 0, abs(w-.5))*2.2+fr*2.6+.10);
    }
    color += _RevealColor.rgb*edge*edge*7;
    // A hit lights the outline and lifts the colours. Painting the body white would hide it for as long as somebody shoots at it.
    color += (color*.55+.03+pow(1-saturate(dot(n, v)), 3.5)*float3(1.5, 1.2, .95))*saturate(_State.y);
}

half4 NxCharDepth(NxCharVaryings i) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i);
    float e;
    NxCharReveal(i.positionOS, e);
    NxCharClip(i.uv, i.positionCS.xy);
    return i.positionCS.z;
}

half4 NxCharDepthNormals(NxCharVaryings i, bool front : SV_IsFrontFace) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i);
    float e;
    NxCharReveal(i.positionOS, e);
    NxCharClip(i.uv, i.positionCS.xy);
    return half4(NxUnit(i.normalWS)*(front ? 1 : -1), 0);
}

float4 NxCharMotion(NxMotionVaryings i) : SV_Target
{
    UNITY_SETUP_INSTANCE_ID(i);
    float e;
    NxCharReveal(i.positionOS, e);
    NxCharClip(i.uv, i.positionCS.xy);
    return NxMotionOutput(i);
}

// Calls SHADE(light) for the sun and for every other light of the pixel, all lights already carry screen space occlusion.
#if defined(_ADDITIONAL_LIGHTS)
#define NX_ALL_LIGHTS(SHADE) \
    { Light light = NxSun(inputData, half4(1, 1, 1, 1), ao); SHADE(light) } \
    uint nxLights = GetAdditionalLightsCount(); float3 nxBack = 0; \
    LIGHT_LOOP_BEGIN(nxLights) \
        Light light = GetAdditionalLight(lightIndex, inputData, half4(1, 1, 1, 1), ao); nxBack += NxBounce(light, inputData.normalWS); light.distanceAttenuation = min(light.distanceAttenuation, NX_LAMP_MOST); SHADE(light) \
    LIGHT_LOOP_END \
    col += s.albedo*nxBack*lerp(_NxRooms.w, 1, ao.indirectAmbientOcclusion);
#else
#define NX_ALL_LIGHTS(SHADE) { Light light = NxSun(inputData, half4(1, 1, 1, 1), ao); SHADE(light) }
#endif
#endif
