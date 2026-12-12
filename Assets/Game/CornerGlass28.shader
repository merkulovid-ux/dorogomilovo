Shader "Dorogomilovo/CornerGlass28"
{
    Properties
    {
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
            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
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
                return half4(c*_BaseColor.rgb*lerp(.24,1,daylight),1);
            }
            ENDHLSL
        }
    }
}
