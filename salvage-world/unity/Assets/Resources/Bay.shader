Shader "Salvage/Bay"
{
    Properties {
        _Kind("Surface",Float)=0
        _Brush("Brush",2D)="gray"{}
    }
    SubShader {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float _Kind;
        CBUFFER_END
        TEXTURE2D(_Brush); SAMPLER(sampler_Brush);
        struct A {
            float4 p : POSITION;
            float3 n : NORMAL;
            float4 color : COLOR;
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        struct V {
            float4 pos : SV_POSITION;
            float3 world : TEXCOORD0;
            float3 normal : TEXCOORD1;
            float4 color : COLOR;
            half fog : TEXCOORD2;
        };
        float3 deform(A i) {
            float3 p=TransformObjectToWorld(i.p.xyz);
            if (_Kind==1) p.x+=sin(_Time.y*1.6+p.z*.8+p.x*.47)*clamp(i.p.y*.024,0,.135);
            if (_Kind==2) p.y+=.072*sin(p.x*1.1+_Time.y)+.043*sin(p.z*1.6+_Time.y*1.7);
            return p;
        }
        ENDHLSL
        Pass {
            Name "BayLight"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            V vert(A i) {
                UNITY_SETUP_INSTANCE_ID(i);
                V o;
                o.world=deform(i);
                o.pos=TransformWorldToHClip(o.world);
                o.normal=TransformObjectToWorldNormal(i.n);
                o.color=i.color;
                o.fog=ComputeFogFactor(o.pos.z);
                return o;
            }
            half4 frag(V i):SV_Target {
                float3 n=normalize(i.normal);
                float3 eye=GetWorldSpaceNormalizeViewDir(i.world);
                float2 uv=i.world.xz+float2(.37,.91)*i.world.y;
                float pigment=SAMPLE_TEXTURE2D(_Brush,sampler_Brush,uv*.17).r;
                float3 c=i.color.rgb;
                Light sun=GetMainLight(TransformWorldToShadowCoord(i.world));
                float glow=step(.93,c.g)*step(.81,c.b)*(1-step(.52,c.r));
                c=SRGBToLinear(c)*lerp(.86,1.1,pigment);
                float rim=pow(1-saturate(dot(n,eye)),3);
                if (_Kind==2) {
                    float wave=sin(i.world.x*1.1+_Time.y)+cos(i.world.z*1.6+_Time.y*1.7);
                    float foam=SAMPLE_TEXTURE2D(_Brush,sampler_Brush,i.world.xz*float2(.068,.27)+_Time.y*.035).r;
                    c=lerp(float3(.016,.26,.34),float3(.23,.82,.8),.24+.12*wave+.46*rim)+smoothstep(.68,.77,foam)*.39;
                    n=normalize(n+float3(wave*.1,0,foam*.21));
                }
                float lit=smoothstep(-.32,.68,dot(n,sun.direction))*sun.shadowAttenuation;
                float3 ambient=max(SampleSH(n),float3(.13,.14,.21));
                // Tinted conductor response for warm brass trims, dielectric cloth and sea.
                float brass=step(.49,c.r)*step(.19,c.g)*(1-step(.12,c.b));
                float rough=_Kind==2 ? .18 : lerp(.68,.35,brass);
                float3 h=SafeNormalize(sun.direction+eye);
                float nh=saturate(dot(n,h)), nv=saturate(dot(n,eye)), nl=saturate(dot(n,sun.direction));
                float a2=rough*rough*rough*rough;
                float v=nh*nh*(a2-1)+1;
                float distribution=a2/max(.0001,PI*v*v);
                float k=(rough+1)*(rough+1)*.125;
                float vis=.25/(lerp(nv,1,k)*lerp(nl,1,k));
                float3 baseReflectance=lerp(float3(.04,.04,.04),c,.57*brass);
                float3 fresnel=baseReflectance+(1-baseReflectance)*pow(1-saturate(dot(eye,h)),5);
                float3 spec=min(.72,distribution*vis*fresnel*nl);
                float3 result=c*(ambient+lit*sun.color*.78+glow*.84)+sun.color*lit*(spec+rim*.09);
                return half4(MixFog(result,i.fog),1);
            }
            ENDHLSL
        }
        Pass {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex cast
            #pragma fragment depth
            #pragma multi_compile_instancing
            float3 _LightDirection;
            float4 cast(A i):SV_POSITION {
                UNITY_SETUP_INSTANCE_ID(i);
                return TransformWorldToHClip(ApplyShadowBias(deform(i),TransformObjectToWorldNormal(i.n),_LightDirection));
            }
            half4 depth():SV_Target { return 0; }
            ENDHLSL
        }
    }
}
