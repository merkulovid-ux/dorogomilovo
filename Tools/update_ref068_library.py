"""Sprint 19 (S19-01 REF-068): Idempotently add 18 positive SI embankment.* records
to References/Dimensions/library.json and run Tools/dimension_library.py validation."""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(r"C:\Users\U_M16X2\Documents\Game\DorogomilovoUnity")
LIB = REPO / "References" / "Dimensions" / "library.json"

NEW_RECORDS = [
    {
        "key": "embankment.moskva_river.summer_water_drop_below_sidewalk",
        "value": 3.8,
        "unit": "m",
        "status": "photo_prior",
        "source": "Cross-check of References/Yandex/14-savvinskaya-quay-levels-2025.png (19 steps x 0.15m + 0.95m lower freeboard), 13-bridge-granite-stairs-2025.png, References/UserPhotos/Berezhki/20170904_080036.jpg, and published Moskva River summer NPU ~120.0m BS vs embankment cordon ~123.8m BS",
        "source_url": None,
        "applies_to": "ENV-003C Moskva River water surface Z_water = -3.80m relative to Berezhkovskaya upper sidewalk datum Z = 0.00m",
        "uncertainty": "+/- 0.25m (seasonal summer range 3.60..4.00m); not a geodetic survey",
        "display_precision_m": 0.1,
        "notes": "Positive drop stored to satisfy dimension_library.py (value > 0). World Z_water = -3.80m (replaces legacy Z = -1.80m). Do not lower Europe Square fountain vertices (Z = +0.02m)."
    },
    {
        "key": "embankment.berezhkovskaya.parapet_height",
        "value": 0.95,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/02-embankment-north.png, 03-river.png, 10-bridge-approach-2026.png, References/UserPhotos/Berezhki/20190423_183555-EFFECTS.jpg",
        "source_url": None,
        "applies_to": "ENV-003C Berezhkovskaya continuous solid granite parapet",
        "uncertainty": "+/- 0.08m",
        "display_precision_m": 0.05,
        "notes": "Continuous solid dressed-granite block parapet with flat coping; no iron balustrade on Berezhkovskaya side."
    },
    {
        "key": "embankment.berezhkovskaya.parapet_thickness",
        "value": 0.48,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/03-river.png, 10-bridge-approach-2026.png, References/UserPhotos/Berezhki/20170904_080036.jpg",
        "source_url": None,
        "applies_to": "ENV-003C Berezhkovskaya solid granite parapet thickness",
        "uncertainty": "+/- 0.06m",
        "display_precision_m": 0.05,
        "notes": "Includes slight coping overhang (~0.02-0.03m per side)."
    },
    {
        "key": "embankment.berezhkovskaya.wall_batter_run",
        "value": 0.45,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/UserPhotos/Berezhki/20190423_183555-EFFECTS.jpg, 13-bridge-granite-stairs-2025.png, standard 1937-1938 Moscow granite quay batter ~1:8..1:10",
        "source_url": None,
        "applies_to": "ENV-003C Berezhkovskaya granite wall horizontal offset from Z=0.00 to Z=-3.80m",
        "uncertainty": "+/- 0.15m",
        "display_precision_m": 0.05,
        "notes": "Nearly vertical battered granite wall (~83 deg), extend foundation to Z=-4.60m below water."
    },
    {
        "key": "embankment.berezhkovskaya.sidewalk_curb_height",
        "value": 0.15,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/02-embankment-north.png, 03-river.png, 10-bridge-approach-2026.png",
        "source_url": None,
        "applies_to": "ENV-003C granite road curb separating Berezhkovskaya carriageway and river sidewalk",
        "uncertainty": "+/- 0.03m",
        "display_precision_m": 0.02,
        "notes": "Standard Moscow granite road curb step."
    },
    {
        "key": "embankment.berezhkovskaya.bastion_projection",
        "value": 7.0,
        "unit": "m",
        "status": "map_derived",
        "source": "OSM shoreline in DorogomilovoUnified.blend District Water (D=-74.4m vs D=-81.4m at S=4..96m); visually confirmed in 20170904_080036.jpg",
        "source_url": None,
        "applies_to": "ENV-003C Berezhkovskaya viewing bastion opposite House 4 (S=4.03..95.93m)",
        "display_precision_m": 0.2,
        "notes": "Chamfered transitions at S=-3.64..4.03 and 95.93..105.14m."
    },
    {
        "key": "embankment.berezhkovskaya.bastion_length",
        "value": 91.9,
        "unit": "m",
        "status": "map_derived",
        "source": "OSM shoreline vertices in DorogomilovoUnified.blend District Water (S=4.03..95.93m in courtyard_frame.py basis)",
        "source_url": None,
        "applies_to": "ENV-003C Berezhkovskaya viewing bastion straight river edge",
        "display_precision_m": 0.5,
        "notes": "Total extent including chamfers S=-3.64..105.14m (108.8m)."
    },
    {
        "key": "embankment.berezhkovskaya.roadway_width_house4",
        "value": 21.85,
        "unit": "m",
        "status": "map_derived",
        "source": "DorogomilovoUnified.blend District Asphalt at S=50m; cross-checked with 6 lanes in 02-embankment-north.png",
        "source_url": None,
        "applies_to": "ENV-003E Berezhkovskaya carriageway opposite House 4",
        "display_precision_m": 0.5,
        "notes": "Unified 6-lane carriageway target ~23.6m including center gap closure."
    },
    {
        "key": "embankment.berezhkovskaya.bridge_approach_max_grade",
        "value": 0.002,
        "unit": "ratio",
        "status": "photo_prior",
        "source": "References/Yandex/02-embankment-north.png, 10-bridge-approach-2026.png, 20170904_080036.jpg",
        "source_url": None,
        "applies_to": "ENV-003C Berezhkovskaya longitudinal slope S=100..275",
        "notes": "Practically level (~0.2% max micro-grade); keep upper sidewalk level into bridge arch."
    },
    {
        "key": "embankment.moskva_river.width_opposite_house4",
        "value": 151.7,
        "unit": "m",
        "status": "map_derived",
        "source": "DorogomilovoUnified.blend District Water cross-section at S=50m",
        "source_url": None,
        "applies_to": "ENV-003C Moskva River channel width opposite House 4 center",
        "display_precision_m": 1.0,
        "notes": "Varies from 159.3m (S=0) to 150.9m (S=100)."
    },
    {
        "key": "embankment.savvinskaya.tier_count",
        "value": 2,
        "unit": "count",
        "status": "cross_checked",
        "source": "References/Yandex/13-bridge-granite-stairs-2025.png, 14-savvinskaya-quay-levels-2025.png, 03-river.png, 20170904_080036.jpg",
        "source_url": None,
        "applies_to": "ENV-003C Savvinskaya Embankment two-tier quay profile",
        "notes": "Confirmed across 2017-2025 angles."
    },
    {
        "key": "embankment.savvinskaya.lower_tier_drop_below_upper",
        "value": 2.85,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/14-savvinskaya-quay-levels-2025.png (19 granite stair risers x 0.15m) and 13-bridge-granite-stairs-2025.png",
        "source_url": None,
        "applies_to": "ENV-003C Savvinskaya lower promenade level Z_lower=-2.85m",
        "uncertainty": "+/- 0.20m",
        "display_precision_m": 0.1,
        "notes": "Positive vertical drop stored for dimension_library.py (value > 0)."
    },
    {
        "key": "embankment.savvinskaya.lower_tier_freeboard_above_water",
        "value": 0.95,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/14-savvinskaya-quay-levels-2025.png, 13-bridge-granite-stairs-2025.png",
        "source_url": None,
        "applies_to": "ENV-003C Savvinskaya lower quay wall freeboard from Z_water=-3.80m to Z_lower=-2.85m",
        "uncertainty": "+/- 0.15m",
        "display_precision_m": 0.05,
        "notes": "2.85m + 0.95m = 3.80m total water drop."
    },
    {
        "key": "embankment.savvinskaya.revetment_horizontal_run",
        "value": 2.1,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/14-savvinskaya-quay-levels-2025.png (~53-57 deg granite revetment)",
        "source_url": None,
        "applies_to": "ENV-003C Savvinskaya sloped granite wall horizontal run",
        "uncertainty": "+/- 0.30m",
        "display_precision_m": 0.1,
        "notes": "7-8 courses of dressed granite blocks."
    },
    {
        "key": "embankment.savvinskaya.lower_promenade_width",
        "value": 3.2,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/14-savvinskaya-quay-levels-2025.png, 13-bridge-granite-stairs-2025.png",
        "source_url": None,
        "applies_to": "ENV-003C Savvinskaya lower waterfront promenade width",
        "uncertainty": "+/- 0.40m",
        "display_precision_m": 0.2,
        "notes": "Bounded on water edge by low granite bollards (~0.68m) with black iron chains."
    },
    {
        "key": "embankment.savvinskaya.upper_balustrade_height",
        "value": 1.08,
        "unit": "m",
        "status": "photo_prior",
        "source": "References/Yandex/14-savvinskaya-quay-levels-2025.png",
        "source_url": None,
        "applies_to": "ENV-003C Savvinskaya upper cast-iron oval-ring balustrade total height",
        "uncertainty": "+/- 0.08m",
        "display_precision_m": 0.05,
        "notes": "0.32m granite curb + 0.76m cast-iron railing between 1.12m granite pedestals."
    },
    {
        "key": "embankment.khmelnytsky_bridge.river_span",
        "value": 134.5,
        "unit": "m",
        "status": "cross_checked",
        "source": "OSM shoreline width at S=225..275m (132.8-135.5m) cross-checked with published Khmelnytsky Bridge span (134-135m)",
        "source_url": None,
        "applies_to": "ENV-003C/D Bohdan Khmelnytsky Bridge river channel span",
        "display_precision_m": 1.0,
        "notes": "Axis S=281.0,D=-41.3 to S=211.6,D=-291.4."
    },
    {
        "key": "embankment.khmelnytsky_bridge.navigational_clearance_above_water",
        "value": 13.6,
        "unit": "m",
        "status": "reported_source",
        "source": "Published Moskva River navigational clearance of Bohdan Khmelnytsky Bridge above NPU",
        "source_url": None,
        "applies_to": "ENV-003D Bohdan Khmelnytsky Bridge arch underside clearance above Z_water=-3.80m",
        "notes": "Midspan underside Z ~ +9.80m; flag for ENV-003D."
    },
]


def main():
    data = json.loads(LIB.read_text(encoding="utf-8"))
    by_key = {r["key"]: idx for idx, r in enumerate(data["records"])}
    added = 0
    for rec in NEW_RECORDS:
        if rec["key"] in by_key:
            data["records"][by_key[rec["key"]]] = rec
        else:
            data["records"].append(rec)
            added += 1
    LIB.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"REF068_LIBRARY_UPDATED added={added} total={len(data['records'])}")
    res = subprocess.run([sys.executable, "-X", "utf8", str(REPO / "Tools" / "dimension_library.py")], cwd=REPO)
    sys.exit(res.returncode)


if __name__ == "__main__":
    main()
