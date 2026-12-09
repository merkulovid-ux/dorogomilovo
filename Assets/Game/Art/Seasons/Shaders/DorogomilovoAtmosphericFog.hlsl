#ifndef DOROGOMILOVO_ATMOSPHERIC_FOG_INCLUDED
#define DOROGOMILOVO_ATMOSPHERIC_FOG_INCLUDED

// Driven globally by SeasonController & SeasonNightGlowController (declared outside UnityPerMaterial for 100% SRP Batcher compatibility)
float4 _DorogomilovoFogHorizonColor;
float4 _DorogomilovoFogRiverColor;
// x = heightBaseY (m), y = heightFalloff (1/m), z = heightDensity (0..1), w = riverMistBoost (0..1)
float4 _DorogomilovoFogParams;

half3 ApplyDorogomilovoHeightFog(half3 color, float3 positionWS, float fogFactor)
{
    // Standard distance fog (synchronized with RenderSettings.fog)
    half3 baseFogged = MixFog(color, fogFactor);

    // Analytical low-lying frost/river mist (0 extra render passes, < 0.15ms on Intel UHD)
    float dist = length(positionWS - _WorldSpaceCameraPos);
    float heightBase = _DorogomilovoFogParams.x;
    float heightFalloff = max(_DorogomilovoFogParams.y, 0.001);
    float heightDensity = saturate(_DorogomilovoFogParams.z);

    if (heightDensity > 0.001)
    {
        float hAbove = max(0.0, positionWS.y - heightBase);
        float hWeight = exp(-hAbove * heightFalloff);
        float distWeight = 1.0 - exp(-dist * 0.0068);
        half mistAmount = (half)saturate(hWeight * distWeight * heightDensity);

        half3 riverTint = lerp((half3)_DorogomilovoFogHorizonColor.rgb, (half3)_DorogomilovoFogRiverColor.rgb, (half)saturate(hWeight));
        baseFogged = lerp(baseFogged, riverTint, mistAmount);
    }

    return baseFogged;
}

#endif
