Shader "Nexus/Water"
{
    Properties { _Color ("Deep", Color) = (.05,.24,.26,1) _Shallow ("Shallow", Color) = (.16,.52,.48,1) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-50" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" } ZWrite On
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vertex
            #pragma fragment Fragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #define NX_OWN_BUFFER
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            #include "Nexus.hlsl"
            float4 _Shallow;
            struct V2F { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; };
            V2F Vertex(float4 p : POSITION) { V2F o; o.positionWS = TransformObjectToWorld(p.xyz); o.positionWS.y += (sin(_Time.y*.9+o.positionWS.x*.13)+sin(_Time.y*.7+o.positionWS.z*.17))*.05; o.positionCS = TransformWorldToHClip(o.positionWS); return o; }
            float Height(float2 p) { float t = _Time.y; return NxNoise(float3(p*.55+t*.25, t*.35))*.6+NxNoise(float3(p*1.7-t*.35, t*.5+5))*.28+NxNoise(float3(p*5.1+t*.5, t*.8))*.10; }
            half4 Fragment(V2F i) : SV_Target
            {
                float3 v = GetWorldSpaceNormalizeViewDir(i.positionWS); float2 p = i.positionWS.xz; float e = .12, h = Height(p); float far = saturate(1-length(_WorldSpaceCameraPos-i.positionWS)/400);
                float3 n = normalize(float3((h-Height(p+float2(e, 0)))*.9*far, e*1.6, (h-Height(p+float2(0, e)))*.9*far)); float2 uv = GetNormalizedScreenSpaceUV(i.positionCS);
                float2 ruv = uv+n.xz*.035; float scene = LinearEyeDepth(SampleSceneDepth(ruv), _ZBufferParams), self = LinearEyeDepth(i.positionCS.z, _ZBufferParams); if (scene < self) { ruv = uv; scene = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams); }
                float depth = max(scene-self, 0); float3 under = SampleSceneColor(ruv); float3 body = lerp(_Shallow.rgb, _Color.rgb, saturate(depth*.22)); Light sun = GetMainLight(TransformWorldToShadowCoord(i.positionWS));
                body *= .25+sun.color*.30*sun.shadowAttenuation; float3 col = lerp(under*lerp(1, _Shallow.rgb*1.6, saturate(depth*.4)), body, saturate(1-exp(-depth*.55)));
                float fr = .02+.98*pow(1-saturate(dot(n, v)), 5); float3 refl = GlossyEnvironmentReflection(reflect(-v, n), i.positionWS, .04, 1, uv); col = lerp(col, refl, fr);
                float3 hv = normalize(v+sun.direction); col += sun.color*pow(saturate(dot(n, hv)), 900)*14*sun.shadowAttenuation; float foam = saturate(1-depth/.55)*step(.42, NxNoise(float3(p*3+h*2, _Time.y*.6))); col = lerp(col, .8*(sun.color*.35+.25), foam*.8);
                float3 em = 0; float me = 0, sm = 0; NxApplyAnomaly(i.positionWS, float3(0, 1, 0), col, me, sm, em); return half4(NxFog(col+em, i.positionWS), 1);
            }
            ENDHLSL
        }
    }
}
