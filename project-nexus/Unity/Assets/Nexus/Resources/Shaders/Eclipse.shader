// The ultimate of the star system. First pass: a ball around the whole scene that takes the daylight away from everything drawn so far. Second pass, on a square that faces
// the view: the ring of light around a dark disc, with rays that move slowly outwards and four bright beads where valleys of the moon let the light through.
Shader "Nexus/Eclipse"
{
    Properties { _Tint ("What is left of the light", Color) = (.2,.24,.36,1) [HDR] _Glow ("Ring", Color) = (3,2.4,1.6,1) _Power ("0..1", Float) = 1 _Mode ("0 dark, 1 ring", Float) = 0 [Enum(UnityEngine.Rendering.BlendMode)] _Src ("Src", Float) = 2 [Enum(UnityEngine.Rendering.BlendMode)] _Dst ("Dst", Float) = 0 _Test ("ZTest", Float) = 8 _Cull ("Cull", Float) = 1 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-40" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite Off ZTest [_Test] Cull [_Cull] Blend [_Src] [_Dst]
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #include "NexusCommon.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Tint, _Glow; float _Power, _Mode, _Src, _Dst, _Test, _Cull;
            CBUFFER_END
            struct V2F { float4 positionCS : SV_POSITION; float3 p : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.positionCS = TransformObjectToHClip(p.xyz); o.p = p.xyz; return o; }
            half4 Fragment(V2F i) : SV_Target
            {
                if (_Mode < .5) return half4(lerp(1, _Tint.rgb, _Power), 1);
                float2 q = i.p.xy*2; float r = length(q); if (r > 1) discard; float2 d = q/max(r, 1e-3); float disc = .30, o = max(0, r-disc);
                float ray = NxNoise(float3(d*3.2, _Time.y*.25))*.6+NxNoise(float3(d*9, _Time.y*.4-r*2))*.4; float fine = smoothstep(disc-.012, disc+.004, r);
                float ring = exp(-o*42)*2.4+exp(-o*9)*.55*(.35+1.3*ray)+exp(-o*4)*.10; float beads = pow(saturate(NxNoise(float3(d*7, 3))*1.35), 9)*exp(-o*60)*9;
                return half4(_Glow.rgb*(ring+beads)*fine*smoothstep(1, .72, r)*_Power, 1);
            }
            ENDHLSL
        }
    }
}
