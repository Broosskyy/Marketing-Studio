// Heat inside of stone: hot where it faces the eye, darker towards the joints, with a crust that drifts. Used for the seams of the Bridge Toll.
Shader "Nexus/Molten"
{
    Properties
    {
        _Color ("Deep colour at the stone", Color) = (.55,.10,.01,1)
        [HDR] _Emission ("Hot colour", Color) = (3,1,.2,1)
    }
    HLSLINCLUDE
    #pragma target 3.5
    #include "NexusCommon.hlsl"
    CBUFFER_START(UnityPerMaterial)
    float4 _Color, _Emission;
    CBUFFER_END
    struct A2V { float4 p : POSITION; float3 n : NORMAL; };
    struct V2F { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; float3 normalWS : TEXCOORD1; float3 positionOS : TEXCOORD2; };
    V2F Vertex(A2V a) { V2F o; o.positionOS = a.p.xyz; o.positionWS = TransformObjectToWorld(a.p.xyz); o.normalWS = TransformObjectToWorldNormal(a.n); o.positionCS = TransformWorldToHClip(o.positionWS); return o; }
    half4 Glow(V2F i) : SV_Target
    {
        float3 p = i.positionOS, n = normalize(i.normalWS), v = normalize(_WorldSpaceCameraPos-i.positionWS); float t = _Time.y;
        float crust = smoothstep(.40, .66, NxFbm(p*.95+float3(0, -t*.10, t*.04))), line1 = smoothstep(.085, .01, abs(NxNoise(p*1.9+float3(t*.06, -t*.16, 3))-.5)), line2 = smoothstep(.06, .0, abs(NxNoise(p*4.6+float3(5, -t*.22, 1))-.5));
        float face = saturate(dot(n, v)), hot = saturate(face*face*.62+line1*.42+line2*.20*(1-crust)-crust*.52);
        float3 col = _Color.rgb*(.30+.70*face)*(1-.72*crust)+_Emission.rgb*(hot*hot*.75+pow(hot, 5)*1.1);
        return half4(NxFog(col, i.positionWS), 1);
    }
    half4 Depth(V2F i) : SV_Target { return i.positionCS.z; }
    half4 Normals(V2F i) : SV_Target { return half4(normalize(i.normalWS), 0); }
    ENDHLSL
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } Cull Back
            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Glow
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R Cull Back
            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Depth
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" } ZWrite On Cull Back
            HLSLPROGRAM
            #pragma vertex Vertex
            #pragma fragment Normals
            ENDHLSL
        }
    }
    Fallback Off
}
