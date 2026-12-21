Shader "Salvage/Sky"
{
    Properties {
        _Horizon("Horizon", Color)=(.53,.81,.94,1)
        _Solar("Sun direction", Vector)=(0,1,0,0)
        _Weather("Day, overcast, seconds", Vector)=(1,0,0,0)
    }
    SubShader {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline" }
        Pass {
            ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Solar, _Weather, _Horizon;
            CBUFFER_END
            struct V {float4 pos:SV_POSITION;float3 dir:TEXCOORD0;};
            V vert(float4 p:POSITION) {
                V o;
                o.pos=TransformObjectToHClip(p.xyz);
                o.dir=p.xyz;
                return o;
            }
            float hash21(float2 p) {
                float3 q=frac(p.xyx*float3(.1031,.103,.0973));
                q+=dot(q,q.yzx+33.33);
                return frac((q.x+q.y)*q.z);
            }
            float field(float2 p) {
                float2 z=floor(p);
                float2 u=frac(p);
                u=u*u*(3-2*u);
                return lerp(lerp(hash21(z),hash21(z+float2(1,0)),u.x),
                            lerp(hash21(z+float2(0,1)),hash21(z+1),u.x),u.y);
            }
            half4 frag(V i):SV_Target {
                float3 d=normalize(i.dir);
                float day=_Weather.x, cover=_Weather.y;
                float2 uv=d.xz/max(.08,d.y)*1.8+_Weather.z*float2(.021,.004);
                float f=field(uv)*.6+field(uv*2.7)*.28+field(uv*6)*.12;
                float cloud=smoothstep(.55,.65,f+.17*cover);
                float3 tint=lerp(float3(.018,.021,.095),float3(.047,.39,.79),day);
                float3 sky=lerp(tint,lerp(float3(.23,.29,.45),float3(1,.93,.8),day)*(1-.34*cover),cloud);
                float light=saturate(dot(_Solar.xyz,d));
                sky+=(pow(light,45)*.38+smoothstep(.9982,.9988,light))*(1-cloud)*float3(1,.81,.52);
                return half4(lerp(_Horizon.rgb,sky,smoothstep(.015,.43,d.y)),1);
            }
            ENDHLSL
        }
    }
}
