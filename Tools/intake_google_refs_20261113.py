"""Preserve user-supplied screenshots and observations; no metric claims."""
from pathlib import Path
import json, hashlib, shutil
R=Path(__file__).resolve().parents[1]
ids=['2ef6546e-6144-4e19-97c8-eb4b1cf0d963','9043bf0c-849d-49e9-83ff-803633f5ea4a','62b313f8-7134-4c89-9b25-4379a777c4cc','85555075-1a47-4d97-a8e2-f512a0ce7e61','6a83e044-18e8-4def-9e7e-f5ef4c6850c7','9fb5a520-fad0-4caf-9d2e-a9d5af9aa70f','202a9f24-7ae4-4b29-99da-7a852ea47a3c','8980f340-ee46-4c95-8e11-bf6b40051a83','11dbdeac-ec88-4207-a749-0788f41b0124','11df6627-fced-41f5-8eb4-150547490e97','c8d49135-c773-465d-a751-03fe879aacba','bcf64f91-94b0-454f-82ae-034e746c4ab5']
notes=[
'Hotel approach: arched brick neighbouring building, circular upper openings, hedge, stone retaining wall. Not house4 facade.',
'House4 hotel-end rear corner: open escape galleries/ladder visible; compare exact section with existing sources. Globe lighting and retaining wall in foreground.',
'Hotel-end narrow facade: two window axes, side balcony slabs, lower glazed commercial extension, fencing and hemisphere bollards. Corporate browser sidebar: LOCAL ONLY.',
'Opposite view of same end: balcony edge profiles, glazed corner extension, stair/ramp-like external structure, black fence; foreground hemispheres.',
'River facade wide view: repeated balcony families, parapet band, continuous commercial fascia with arched entrance crowns. Road crossing/planting dated2019.',
'River facade more frontal: varying glazing/open balconies and AC units, overhead transport wires, arched commercial portals; avoid copying exposure as different brick colours.',
'South-end gap toward economics: overhead cables, yellow gas pipe on house4 return, planted strip, metal fence, blue booth/gate and parking. House8 visible opposite; distinguish addresses.',
'House4 south river corner: address4 readable, projecting grey commercial fascia wraps corner, balcony slabs/open and enclosed variants, first-floor window grilles.',
'House4 rear south return closeup: horizontal yellow gas main with offsets and vertical service branch/valve; basement descent enclosure with sloped metal top; grilles, ACs, painted plinth, cable conduits. Dimensions unknown.',
'Rear access lane: curved curb, black vertical-bar enclosure/bicycles, pink fence opposite, low green roof/structure partly hidden, gas-pipe offset around facade. No garage junction visible enough for tracing.',
'Economics entrance opposite: barrier arm/orange pedestal, short black/yellow bollards, blue sheet-metal booth, tall pink bar fence with low roof behind; trees and cables.',
'2016 historical view of same economics/house4 access: brown booth and fence, barrier; older configuration distinct from2021 blue booth. Do not combine as simultaneous current objects.'
]
dest=R/'References/GooglePanoramas20261113';dest.mkdir(parents=True,exist_ok=True)
rows=[]
for i,(ident,note) in enumerate(zip(ids,notes),1):
 src=Path.home()/'AppData/Local/Temp'/f'codex-clipboard-{ident}.png'; target=dest/f'GP-{i:02d}.png'
 shutil.copy2(src,target); sha=hashlib.sha256(target.read_bytes()).hexdigest(); assert sha==hashlib.sha256(src.read_bytes()).hexdigest()
 date='2021-08' if i<=4 else '2019-05' if i<=6 else '2016-10' if i==12 else '2021-05'
 rows.append(dict(id=f'GP-{i:02d}',file=str(target.relative_to(R)),sha256=sha,capture_date_visible=date,publication_label='2022-07' if i<=4 else None,observation=note,metric_status='not_measured',rights='Google Maps screenshot reference only; not a redistributable texture',external_upload_allowed=i!=3))
data=dict(task='TOOLS-063',received='2026-11-13',sources=rows,limits=['Panorama viewports distort perspective; rotations at one station are not independent capture positions.','Use latest Yandex/user photos to resolve transient features.','No source photo textures on production geometry.','Garage connection user-confirmed, exact hidden outline unresolved.'])
(dest/'manifest.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(dest/'REVIEW.md').write_text('# Google panorama review — 13.11.2026\n\n'+ '\n\n'.join(f"## {r['id']} — capture {r['capture_date_visible']}\n\n{r['observation']}" for r in rows)+'\n\nNo metric dimensions inferred. GP-03 remains local due corporate sidebar. See manifest for hashes and date distinctions.\n',encoding='utf-8')
print('Preserved and SHA-verified',len(rows),'screenshots;',sum(r['external_upload_allowed'] for r in rows),'eligible external references')
