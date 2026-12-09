Shader "Dorogomilovo/AtmosphericOvercastSky"
{
    Properties
    {
        _ZenithColor ("Zenith Color", Color) = (0.46, 0.54, 0.66, 1.0)
        _HorizonColor ("Horizon Color", Color) = (0.72, 0.77, 0.84, 1.0)
        _GroundColor ("Ground Mist Color", Color) = (0.64, 0.69, 0.76, 1.0)
        _CloudTint ("Cloud Soft Tint", Color) = (0.86, 0.90, 0.95, 1.0)
        _CloudAmount ("Cloud Amount", Range(0.0, 1.0)) = 0.45
        _HorizonBlendHeight ("Horizon Fog Blend Height", Range(0.04, 0.45)) = 0.18
    }

    SubShader
    {
        Tags
        {
            "Queue" = "Background"
            "RenderType" = "Background"
            "PreviewType" = "Skybox"
            "RenderPipeline" = "UniversalPipeline"
        }

        Pass
        {
            Name "AtmosphericSky"
            Cull Off
            ZWrite Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vert
            #pragma fragment Frag

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _ZenithColor;
                half4 _HorizonColor;
                half4 _GroundColor;
                half4 _CloudTint;
                half _CloudAmount;
                half _HorizonBlendHeight;
            CBUFFER_END

            // Globally synchronized 1:1 with RenderSettings.fogColor by SeasonController / SeasonNightGlowController
            float4 _DorogomilovoFogHorizonColor;
            float _DorogomilovoNightWeight;

            struct Attributes
            {
                float4 positionOS : POSITION;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 viewDirWS  : TEXCOORD0;
            };

            float Hash21(float2 p)
            {
                p = frac(p * float2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return frac(p.x * p.y);
            }

            float Noise2D(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                float a = Hash21(i);
                float b = Hash21(i + float2(1.0, 0.0));
                float c = Hash21(i + float2(0.0, 1.0));
                float d = Hash21(i + float2(1.0, 1.0));
                return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
            }

            Varyings Vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posInputs = GetVertexPositionInputs(IN.positionOS.xyz);
                OUT.positionCS = posInputs.positionCS;
                OUT.viewDirWS = IN.positionOS.xyz;
                return OUT;
            }

            half4 Frag(Varyings IN) : SV_Target
            {
                float3 dir = normalize(IN.viewDirWS);
                half y = (half)dir.y;

                // Use global fog horizon color when active (alpha > 0.01), else fallback to material _HorizonColor
                half3 fogHoriz = (_DorogomilovoFogHorizonColor.a > 0.01) ? (half3)_DorogomilovoFogHorizonColor.rgb : _HorizonColor.rgb;
                half nightW = saturate((half)_DorogomilovoNightWeight);

                // Evening Moscow sky palette (warm-grey urban glow near horizon, deep slate zenith)
                half3 zenith = lerp(_ZenithColor.rgb, half3(0.09h, 0.11h, 0.16h), nightW);
                half3 ground = lerp(_GroundColor.rgb, fogHoriz * 0.85h, nightW);

                // 3-zone vertical gradient
                half upT = saturate(pow(saturate(y), 0.58h));
                half3 sky = lerp(fogHoriz, zenith, upT);
                half downT = saturate(-y * 4.0h);
                sky = lerp(sky, ground, downT);

                // Cheap 2-octave soft winter overcast cloud wisps (above horizon only)
                if (y > 0.02h && _CloudAmount > 0.01h)
                {
                    float2 cloudUV = dir.xz / (dir.y + 0.18) * 1.15 + float2(_Time.y * 0.004, _Time.y * 0.002);
                    float n = Noise2D(cloudUV) * 0.65 + Noise2D(cloudUV * 2.15 + 7.3) * 0.35;
                    half cloudMask = smoothstep(0.38h, 0.78h, (half)n) * smoothstep(0.02h, 0.25h, y) * _CloudAmount;
                    half3 cCol = lerp(_CloudTint.rgb, half3(0.22h, 0.20h, 0.23h), nightW);
                    sky = lerp(sky, cCol, cloudMask * 0.55h);
                }

                // Exact 1:1 horizon-to-fog stitch band (eliminates hard OSM horizon cut)
                half seamT = 1.0h - smoothstep(-0.02h, max(_HorizonBlendHeight, 0.04h), y);
                sky = lerp(sky, fogHoriz, seamT);

                return half4(sky, 1.0h);
            }
            ENDHLSL
        }
    }
}
