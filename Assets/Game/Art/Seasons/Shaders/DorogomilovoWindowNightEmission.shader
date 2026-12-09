Shader "Dorogomilovo/WindowNightEmission"
{
    Properties
    {
        [MainColor] _BaseColor("Base Color", Color) = (0.12, 0.16, 0.22, 1.0)
        _Smoothness("Smoothness", Range(0.0, 1.0)) = 0.85
        _Metallic("Metallic", Range(0.0, 1.0)) = 0.15
        _NightEmissionWeight("Night Emission Weight", Range(0.0, 1.0)) = 0.0
        _WindowCellSize("Window Cell Size (m)", Vector) = (2.75, 3.10, 2.75, 0.0)
        _WarmTint("Warm Window 2800K", Color) = (1.0, 0.78, 0.45, 1.0)
        _CoolTint("Cool Window 5000K", Color) = (0.80, 0.90, 1.0, 1.0)
        _EmissionIntensity("Emission Intensity", Range(0.0, 4.0)) = 1.65
    }

    SubShader
    {
        Tags
        {
            "RenderType" = "Opaque"
            "RenderPipeline" = "UniversalPipeline"
            "Queue" = "Geometry"
        }
        LOD 200

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "DorogomilovoAtmosphericFog.hlsl"

            float _DorogomilovoNightWeight;

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                half _Smoothness;
                half _Metallic;
                half _NightEmissionWeight;
                float4 _WindowCellSize;
                half4 _WarmTint;
                half4 _CoolTint;
                half _EmissionIntensity;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                half fogCoord : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Hash31(float3 p)
            {
                p = frac(p * 0.1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            Varyings Vert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);

                VertexPositionInputs posInputs = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normInputs = GetVertexNormalInputs(IN.normalOS);

                OUT.positionCS = posInputs.positionCS;
                OUT.positionWS = posInputs.positionWS;
                OUT.normalWS = NormalizeNormalPerVertex(normInputs.normalWS);
                OUT.fogCoord = ComputeFogFactor(posInputs.positionCS.z);
                return OUT;
            }

            half4 Frag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);

                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                Light mainLight = GetMainLight();
                half NdotL = saturate(dot(N, mainLight.direction));
                half fresnel = pow(1.0h - saturate(dot(N, V)), 3.0h);

                // Reflective architectural glass look using sky/ambient reflection + subtle horizon gradient + main-light specular
                half3 R = reflect(-V, N);
                half3 envReflect = GlossyEnvironmentReflection(R, 1.0h - _Smoothness, 1.0h);
                half skyGrad = saturate(R.y * 0.5h + 0.5h);
                half3 skyFallback = lerp(half3(0.20h, 0.23h, 0.27h), half3(0.56h, 0.62h, 0.70h), skyGrad);
                envReflect = max(envReflect, skyFallback * (half)(0.42h * _Smoothness));

                float3 H = normalize(mainLight.direction + V);
                half specPow = exp2(6.0h + 5.0h * _Smoothness);
                half3 spec = mainLight.color * pow(saturate(dot(N, H)), specPow) * (half)(0.22h * _Smoothness * NdotL);

                half3 diffuse = _BaseColor.rgb * (mainLight.color * NdotL * 0.45h + SampleSH(N) * 0.68h);
                half reflWeight = saturate(0.32h + fresnel * 0.62h * _Smoothness);
                half3 litColor = lerp(diffuse, envReflect, reflWeight) + spec;

                // SEASON-005 deterministic world-space cell hash (~28% warm 2800K + ~7% cool 5000K)
                // Preserves Static Batching without splitting any window meshes!
                float nightW = saturate(max((float)_NightEmissionWeight, _DorogomilovoNightWeight));
                half3 emission = half3(0.0h, 0.0h, 0.0h);

                if (nightW > 0.001)
                {
                    // Skip ground-floor glass (Y < 3.4m is handled by dedicated storefront material)
                    float floorMask = smoothstep(3.1, 3.8, IN.positionWS.y);
                    float3 cellSize = max(_WindowCellSize.xyz, float3(0.5, 0.5, 0.5));
                    float3 cell = floor(IN.positionWS / cellSize);
                    float h = Hash31(cell);
                    float hVar = Hash31(cell + float3(17.3, 41.7, 9.2));
                    float vGrad = 0.78 + 0.22 * frac(IN.positionWS.y / cellSize.y);

                    half3 winCol = half3(0.0h, 0.0h, 0.0h);
                    if (h < 0.28)
                    {
                        winCol = _WarmTint.rgb * (half)(0.70 + 0.45 * hVar);
                    }
                    else if (h < 0.35)
                    {
                        winCol = _CoolTint.rgb * (half)(0.65 + 0.40 * hVar);
                    }

                    emission = winCol * (half)(nightW * floorMask * vGrad) * _EmissionIntensity;
                }

                half3 finalCol = ApplyDorogomilovoHeightFog(litColor + emission, IN.positionWS, IN.fogCoord);
                return half4(finalCol, 1.0h);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask 0

            HLSLPROGRAM
            #pragma vertex DepthVert
            #pragma fragment DepthFrag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };

            Varyings DepthVert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                return OUT;
            }
            half4 DepthFrag(Varyings IN) : SV_Target { return 0; }
            ENDHLSL
        }
    }
    FallBack "Universal Render Pipeline/Lit"
}
