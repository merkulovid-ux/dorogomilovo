Shader "Dorogomilovo/WallWeatheringLit"
{
    Properties
    {
        [MainTexture] _BaseMap ("Base Map", 2D) = "white" {}
        [MainColor] _BaseColor ("Base Color", Color) = (1.0, 1.0, 1.0, 1.0)
        _Smoothness ("Smoothness", Range(0.0, 1.0)) = 0.15
        _SlushHeight ("Plinth Slush Height (m)", Range(0.0, 0.8)) = 0.42
        _SlushStrength ("Plinth Slush Strength", Range(0.0, 1.0)) = 0.55
        _MacroDirtStrength ("Macro Dirt Variation", Range(0.0, 0.5)) = 0.24
        _DripStrength ("Vertical Drip Strength", Range(0.0, 0.5)) = 0.20
    }

    SubShader
    {
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Opaque"
            "Queue" = "Geometry"
        }
        LOD 200

        // VIS-006: 100% SRP Batcher compatible wall/plinth weathering (never touches SeasonController.materialRecords -> SEASON_WALL_GUARD safe!)
        HLSLINCLUDE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _BaseColor;
                half _Smoothness;
                half _SlushHeight;
                half _SlushStrength;
                half _MacroDirtStrength;
                half _DripStrength;
            CBUFFER_END

            float _DorogomilovoWinterWeight;
            float _DorogomilovoWetness;
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            Cull Back
            ZWrite On

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _SHADOWS_SOFT

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "DorogomilovoAtmosphericFog.hlsl"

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
                float3 normalWS   : TEXCOORD1;
                float2 uv         : TEXCOORD2;
                float  fogFactor  : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float WHash21(float2 p)
            {
                p = frac(p * float2(127.1, 311.7));
                p += dot(p, p + 19.19);
                return frac(p.x * p.y);
            }

            float WNoise2D(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                float a = WHash21(i);
                float b = WHash21(i + float2(1.0, 0.0));
                float c = WHash21(i + float2(0.0, 1.0));
                float d = WHash21(i + float2(1.0, 1.0));
                return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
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
                OUT.uv = TRANSFORM_TEX(IN.uv, _BaseMap);
                OUT.fogFactor = ComputeFogFactor(posInputs.positionCS.z);
                return OUT;
            }

            half4 Frag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);

                half3 normalWS = normalize((half3)IN.normalWS);
                half3 viewDirWS = normalize((half3)GetWorldSpaceViewDir(IN.positionWS));
                half4 baseSample = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, IN.uv) * _BaseColor;
                half3 albedo = baseSample.rgb;
                half smoothness = _Smoothness;

                half seasonWet = saturate(max((half)_DorogomilovoWinterWeight, (half)_DorogomilovoWetness));
                half vertMask = 1.0h - smoothstep(0.65h, 0.88h, abs(normalWS.y));

                // 1) Sergey Noskov #1: World-space Macro Dirt (eliminates sterile flat procedural fills)
                float nMacro = WNoise2D((IN.positionWS.xz + IN.positionWS.y * 0.35) * 0.32);
                albedo *= lerp(1.0h - _MacroDirtStrength, 1.0h + 0.04h, (half)nMacro);

                // 2) Subtle vertical rain/meltwater drips under sills & eaves
                float nDrip = WNoise2D(float2((IN.positionWS.x + IN.positionWS.z) * 2.6, IN.positionWS.y * 0.35));
                half dripMask = smoothstep(0.58h, 0.88h, (half)nDrip) * _DripStrength * vertMask;
                albedo *= (1.0h - dripMask * 0.55h);

                // 3) Winter/spring plinth slush & road-salt splash strictly in world Y in [0.0, 0.45m]
                float nSplash = WNoise2D(float2(IN.positionWS.x + IN.positionWS.z, IN.positionWS.y * 2.5) * 1.8);
                half slushH = (1.0h - smoothstep(0.06h, _SlushHeight + (half)(nSplash * 0.14), (half)IN.positionWS.y)) * vertMask;
                half slushAmt = slushH * _SlushStrength * lerp(0.45h, 1.0h, seasonWet);
                albedo = lerp(albedo, half3(0.24h, 0.23h, 0.22h), slushAmt);
                smoothness = lerp(smoothness, 0.52h, slushH * seasonWet * 0.75h);

                // Lighting: Main light + Shadows + Additional non-shadow PointLights + LightProbe SH
                float4 shadowCoord = TransformWorldToShadowCoord(IN.positionWS);
                Light mainLight = GetMainLight(shadowCoord);
                half NdotL = saturate(dot(normalWS, mainLight.direction));
                half3 directDiffuse = mainLight.color * (NdotL * mainLight.shadowAttenuation);

                #ifdef _ADDITIONAL_LIGHTS
                uint pixelLightCount = GetAdditionalLightsCount();
                for (uint li = 0u; li < pixelLightCount; ++li)
                {
                    Light addLight = GetAdditionalLight(li, IN.positionWS);
                    half addNdotL = saturate(dot(normalWS, addLight.direction));
                    directDiffuse += addLight.color * (addNdotL * addLight.distanceAttenuation);
                }
                #endif

                half3 lit = albedo * (SampleSH(normalWS) + directDiffuse);
                // Subtle specular sheen only on wet plinth slush band
                if (smoothness > 0.22h)
                {
                    half3 envRefl = GlossyEnvironmentReflection(reflect(-viewDirWS, normalWS), 1.0h - smoothness, 1.0h);
                    half fresnel = pow(1.0h - saturate(dot(normalWS, viewDirWS)), 4.0h);
                    lit = lerp(lit, envRefl, saturate(slushH * seasonWet * fresnel * 0.35h));
                }

                half3 finalCol = ApplyDorogomilovoHeightFog(lit, IN.positionWS, IN.fogFactor);
                return half4(finalCol, 1.0h);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull Back

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;

            struct ShadowAttr { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct ShadowVary { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };

            ShadowVary ShadowVert(ShadowAttr IN)
            {
                ShadowVary OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                float3 posWS = TransformObjectToWorld(IN.positionOS.xyz);
                float3 normWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.positionCS = TransformWorldToHClip(ApplyShadowBias(posWS, normWS, _LightDirection));
                return OUT;
            }

            half4 ShadowFrag(ShadowVary IN) : SV_Target { return 0; }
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
            #pragma vertex DepthVert
            #pragma fragment DepthFrag
            #pragma multi_compile_instancing

            struct DepthAttr { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct DepthVary { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };

            DepthVary DepthVert(DepthAttr IN)
            {
                DepthVary OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                return OUT;
            }

            half4 DepthFrag(DepthVary IN) : SV_Target { return 0; }
            ENDHLSL
        }
    }
    FallBack "Universal Render Pipeline/Lit"
}
