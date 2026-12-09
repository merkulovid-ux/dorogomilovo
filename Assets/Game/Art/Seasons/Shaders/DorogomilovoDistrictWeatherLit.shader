Shader "Dorogomilovo/DistrictWeatherLit"
{
    Properties
    {
        [MainTexture] _BaseMap ("Base Map", 2D) = "white" {}
        [MainColor] _BaseColor ("Base Color", Color) = (1.0, 1.0, 1.0, 1.0)
        _Smoothness ("Smoothness", Range(0.0, 1.0)) = 0.25
        _SnowMaskScale ("Snow Accumulation Scale", Range(0.0, 1.0)) = 0.75
        _WetnessMaskScale ("Wetness Puddle Scale", Range(0.0, 1.0)) = 0.80
        _AlbedoFloor ("Min Albedo Floor", Range(0.0, 0.20)) = 0.0
        _SnowColor ("Winter Snow Tint", Color) = (0.90, 0.93, 0.97, 1.0)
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

        // VIS-009: Shared UnityPerMaterial CBUFFER across ForwardLit, ShadowCaster & DepthOnly -> 100% SRP Batcher compatible!
        HLSLINCLUDE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _BaseColor;
                half _Smoothness;
                half _SnowMaskScale;
                half _WetnessMaskScale;
                half _AlbedoFloor;
                half4 _SnowColor;
            CBUFFER_END

            // Global weather parameters (outside UnityPerMaterial -> 100% SRP Batcher compatible!)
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

            float WeatherHash21(float2 p)
            {
                p = frac(p * float2(127.1, 311.7));
                p += dot(p, p + 19.19);
                return frac(p.x * p.y);
            }

            float WeatherNoise2D(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                float a = WeatherHash21(i);
                float b = WeatherHash21(i + float2(1.0, 0.0));
                float c = WeatherHash21(i + float2(0.0, 1.0));
                float d = WeatherHash21(i + float2(1.0, 1.0));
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
                half3 albedo = max(baseSample.rgb, (half3)_AlbedoFloor);
                half smoothness = _Smoothness;

                half winterW = saturate((half)_DorogomilovoWinterWeight);
                half wetW = saturate((half)_DorogomilovoWetness);

                // VIS-009: 2-octave world-space noise (crisp natural snow & puddle edges, no cotton blobs)
                float nDetail = WeatherNoise2D(IN.positionWS.xz * 0.92 + float2(3.7, 9.1));
                float nMacro = WeatherNoise2D(IN.positionWS.xz * 0.22) * 0.72 + nDetail * 0.28;
                float nPuddle = WeatherNoise2D(IN.positionWS.xz * 0.14 + float2(11.3, 5.7)) * 0.75 + nDetail * 0.25;

                // 1) Winter top-facing snow accumulation (strictly on upward-facing surfaces: normalWS.y > 0.55)
                half snowMask = smoothstep(0.55h, 0.84h, normalWS.y) * _SnowMaskScale * winterW;
                snowMask *= smoothstep(0.24h, 0.72h, (half)nMacro);
                albedo = lerp(albedo, _SnowColor.rgb, snowMask * 0.72h);
                smoothness = lerp(smoothness, 0.24h, snowMask);

                // 2) Spring / slush wetness & puddles on horizontal surfaces
                half puddle = smoothstep(0.42h, 0.68h, (half)nPuddle) * smoothstep(0.84h, 0.96h, normalWS.y) * wetW * _WetnessMaskScale * (1.0h - snowMask * 0.75h);
                half damp = smoothstep(0.75h, 0.94h, normalWS.y) * wetW * _WetnessMaskScale * (1.0h - snowMask * 0.85h);
                albedo *= lerp(1.0h, 0.68h, saturate(damp * 0.50h + puddle * 0.45h));
                albedo = max(albedo, (half3)(_AlbedoFloor * 0.80h));
                smoothness = max(smoothness, lerp(0.58h * damp, 0.86h, puddle));
                normalWS = normalize(lerp(normalWS, half3(0.0h, 1.0h, 0.0h), puddle * 0.85h));

                // Main directional light + shadows
                float4 shadowCoord = TransformWorldToShadowCoord(IN.positionWS);
                Light mainLight = GetMainLight(shadowCoord);
                half NdotL = saturate(dot(normalWS, mainLight.direction));
                half3 directDiffuse = mainLight.color * (NdotL * mainLight.shadowAttenuation);

                // Additional non-shadow PointLights (VIS-007 warm entrance lights + evening streetlamps)
                #ifdef _ADDITIONAL_LIGHTS
                uint pixelLightCount = GetAdditionalLightsCount();
                for (uint li = 0u; li < pixelLightCount; ++li)
                {
                    Light addLight = GetAdditionalLight(li, IN.positionWS);
                    half addNdotL = saturate(dot(normalWS, addLight.direction));
                    directDiffuse += addLight.color * (addNdotL * addLight.distanceAttenuation);
                }
                #endif

                // Ambient SH (expanded LightProbeGroup) + ReflectionProbe specular for wet asphalt/puddles
                half3 ambient = SampleSH(normalWS);
                half3 lit = albedo * (ambient + directDiffuse);

                half3 H = normalize(mainLight.direction + viewDirWS);
                half NdotH = saturate(dot(normalWS, H));
                half3 envRefl = GlossyEnvironmentReflection(reflect(-viewDirWS, normalWS), 1.0h - smoothness, 1.0h);
                half fresnel = pow(1.0h - saturate(dot(normalWS, viewDirWS)), 4.0h);
                half reflStrength = saturate((puddle * 0.55h + damp * 0.16h) * (0.28h + 0.72h * fresnel));
                lit = lerp(lit, envRefl, reflStrength);

                half glitterHash = (half)WeatherHash21(floor(IN.positionWS.xz * 18.0));
                half snowGlitter = pow(NdotH, 48.0h) * step(0.86h, glitterHash) * snowMask * 0.22h * mainLight.shadowAttenuation;
                lit += mainLight.color * snowGlitter;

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

            struct ShadowAttr
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct ShadowVary
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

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

            struct DepthAttr
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct DepthVary
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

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
