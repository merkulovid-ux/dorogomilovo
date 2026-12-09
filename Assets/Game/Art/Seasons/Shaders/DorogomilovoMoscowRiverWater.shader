Shader "Dorogomilovo/MoscowRiverWater"
{
    Properties
    {
        _BaseColor ("Summer Deep Color", Color) = (0.11, 0.20, 0.22, 1.0)
        _WinterColor ("Winter Lead Color", Color) = (0.10, 0.14, 0.18, 1.0)
        _ShallowColor ("Horizon / Grazing Tint", Color) = (0.28, 0.34, 0.38, 1.0)
        _BumpMap ("Water Normal Map", 2D) = "bump" {}
        _BumpScale ("Ripple Strength", Range(0.05, 1.5)) = 0.55
        _FlowSpeed ("Flow Speed", Range(0.0, 0.2)) = 0.025
        _Smoothness ("Water Smoothness", Range(0.3, 0.98)) = 0.88
    }

    SubShader
    {
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Opaque"
            "Queue" = "Geometry"
        }

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            Cull Back
            ZWrite On

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "DorogomilovoAtmosphericFog.hlsl"

            TEXTURE2D(_BumpMap);
            SAMPLER(sampler_BumpMap);

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                half4 _WinterColor;
                half4 _ShallowColor;
                float4 _BumpMap_ST;
                half _BumpScale;
                half _FlowSpeed;
                half _Smoothness;
            CBUFFER_END

            // Driven globally by SeasonController (_DorogomilovoWinterWeight) & SeasonNightGlowController (_DorogomilovoNightWeight)
            float _DorogomilovoWinterWeight;
            float _DorogomilovoNightWeight;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float2 uv         : TEXCOORD1;
                float  fogFactor  : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                VertexPositionInputs posInputs = GetVertexPositionInputs(IN.positionOS.xyz);
                OUT.positionCS = posInputs.positionCS;
                OUT.positionWS = posInputs.positionWS;
                OUT.uv = TRANSFORM_TEX(IN.uv, _BumpMap);
                OUT.fogFactor = ComputeFogFactor(posInputs.positionCS.z);
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);

                float t = _Time.y * (float)_FlowSpeed;
                float2 uv1 = IN.positionWS.xz * 0.085 + float2(t * 0.9, -t * 0.65);
                float2 uv2 = IN.positionWS.xz * 0.145 + float2(-t * 0.55, t * 0.8);

                half3 n1 = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv1), _BumpScale);
                half3 n2 = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, uv2), _BumpScale * 0.75h);
                // Convert tangent-space ripple to world-up normal (water plane is horizontal Y-up in Unity)
                half3 normalWS = normalize(half3(n1.x + n2.x, 1.0h, n1.y + n2.y));

                half3 viewDirWS = normalize(GetWorldSpaceViewDir(IN.positionWS));
                half NdotV = saturate(dot(normalWS, viewDirWS));

                half winterW = saturate((half)_DorogomilovoWinterWeight);
                half nightW = saturate((half)_DorogomilovoNightWeight);

                // Seasonal water body tint
                half3 deepCol = lerp(_BaseColor.rgb, _WinterColor.rgb, winterW);
                deepCol *= lerp(1.0h, 0.35h, nightW);

                // Schlick Fresnel reflection (F0 = 0.025 for water)
                half fresnel = 0.025h + 0.975h * pow(1.0h - NdotV, 4.5h);

                // Environment reflection from ReflectionProbe / Skybox (no Depth/Opaque texture dependency!)
                half3 reflectDir = reflect(-viewDirWS, normalWS);
                half smoothness = lerp(_Smoothness, _Smoothness * 0.82h, winterW);
                half perceptualRoughness = 1.0h - smoothness;
                half3 envRefl = GlossyEnvironmentReflection(reflectDir, perceptualRoughness, 1.0h);
                // Soft fallback blend with sky/ambient tint so water never turns pitch black
                half3 skyTint = lerp(_ShallowColor.rgb, half3(0.16h, 0.15h, 0.18h), nightW);
                half3 reflColor = lerp(skyTint, envRefl, 0.72h);

                // Main directional sun/moon specular highlight (GGX-like tight glint)
                Light mainLight = GetMainLight();
                half3 halfVec = normalize(mainLight.direction + viewDirWS);
                half NdotH = saturate(dot(normalWS, halfVec));
                half specPow = lerp(96.0h, 240.0h, smoothness);
                half spec = pow(NdotH, specPow) * lerp(0.55h, 0.25h, winterW);
                half3 specColor = mainLight.color * spec * lerp(1.0h, 0.45h, nightW);

                // Gentle diffuse response to sky/sun
                half NdotL = saturate(dot(normalWS, mainLight.direction));
                half3 diffuse = deepCol * (SampleSH(normalWS) * 0.75h + mainLight.color * (0.25h + 0.35h * NdotL));

                half3 finalCol = lerp(diffuse, reflColor, saturate(fresnel * 0.88h)) + specColor;
                finalCol = ApplyDorogomilovoHeightFog(finalCol, IN.positionWS, IN.fogFactor);
                return half4(finalCol, 1.0h);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R
            Cull Back

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex DepthOnlyVertex
            #pragma fragment DepthOnlyFragment
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            Varyings DepthOnlyVertex(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                return OUT;
            }
            half4 DepthOnlyFragment(Varyings IN) : SV_Target
            {
                return 0;
            }
            ENDHLSL
        }
    }

    FallBack "Universal Render Pipeline/Lit"
}
