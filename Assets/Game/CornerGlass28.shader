Shader "Dorogomilovo/CornerGlass28"
{
    Properties
    {
        _DisplayGlow ("Evening display", Range(0,1)) = 0
        _Environment ("Street", Cube) = "" {}
        _BaseColor ("Tint", Color) = (.28,.32,.36,1)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURECUBE(_Environment);
            SAMPLER(sampler_Environment);
            float _DorogomilovoNightWeight;
            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                half _DisplayGlow;
            CBUFFER_END
            struct V { float4 positionCS:SV_POSITION; float3 world:TEXCOORD0; half3 normal:TEXCOORD1; };
            V vert(float4 vertex:POSITION, float3 normal:NORMAL)
            {
                V o;
                o.world=TransformObjectToWorld(vertex.xyz);
                o.positionCS=TransformWorldToHClip(o.world);
                o.normal=TransformObjectToWorldNormal(normal);
                return o;
            }
            half4 frag(V i):SV_Target
            {
                float3 n=normalize(i.normal);
                float3 v=GetWorldSpaceNormalizeViewDir(i.world);
                float3 r=reflect(-v,n);
                half3 street=SAMPLE_TEXTURECUBE_LOD(_Environment,sampler_Environment,r,1.3).rgb;
                half grazing=pow(1-saturate(dot(v,n)),4);
                half daylight=saturate(dot(GetMainLight().color,half3(.3,.55,.15)));
                half3 c=lerp(half3(.035,.044,.055),street,.34+.53*grazing);
                half3 reflected=c*_BaseColor.rgb*lerp(.24,1,daylight);
                if (_DisplayGlow > 0 && _DorogomilovoNightWeight > 0)
                {
                    // A recessed wash of light, without modeling an interior.
                    float3 samplePos=i.world-v*1.25/max(.36,abs(dot(n,v)));
                    float along=dot(samplePos.xz,float2(.506,.863));
                    float across=dot(samplePos.xz,float2(.863,-.506));
                    half band=cos(along*1.44+across*.42);
                    half ceiling=smoothstep(2.65,3.8,i.world.y);
                    half wash=(.69+.19*band+.12*cos(across*2.7))*lerp(.58,1,smoothstep(.15,1.8,i.world.y));
                    half weight=_DisplayGlow*saturate(_DorogomilovoNightWeight)*(1-.83*grazing);
                    reflected*=1+1.25*weight;
                    reflected+=half3(.205,.159,.105)*weight*wash*(1-.56*ceiling);
                }
                return half4(reflected,1);
            }
            ENDHLSL
        }
    }
}
