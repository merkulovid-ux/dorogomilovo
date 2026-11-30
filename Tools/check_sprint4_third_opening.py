"""Locate the third opening of the entrance-5 apartment group in the source images."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"Evidence/Sprint4ThirdOpening20261118"
PAIRS=ROOT/"Evidence/Sprint4FloorPairs20261118/report.json"
# Row ordinals count regular visible B/C windows from the bottom. For a window
# behind a platform, the point marks visible glazing, not an aperture centre.
PICKS={
    "06":{1:((499,455),"glazing_cropped_right"),2:((486,389),"window"),
          3:((475,330),"window"),4:((463,272),"window"),5:((454,219),"window"),
          6:((445,172),"upper_glazing_platform"),7:((433,122),"upper_glazing_platform")},
    "12":{2:((466,211),"window"),3:((453,176),"window"),
          4:((445,148),"window"),5:((440,128),"partially_obscured")},
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def at_x(pt,x,vp):
    a,b,c=np.cross([*pt,1],vp)
    return -(a*x+c)/b

def main():
    pairs=json.loads(PAIRS.read_text(encoding="utf-8"))
    canvas=Image.new("RGB",(1140,755),"#f1f4f8")
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",22)
    tiny=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",18)
    views=[]
    for i,(view,crop) in enumerate(zip(pairs["views"],((211,47,511,482),(245,73,500,290)))):
        label=view["view"]
        path=ROOT/view["path"]
        assert sha(path)==view["sha256"]
        left,top=24+i*559,56
        with Image.open(path) as photo:
            pic=photo.convert("RGB").crop(crop)
        scale=min(530/pic.width,635/pic.height)
        canvas.paste(pic.resize((round(pic.width*scale),round(pic.height*scale))),(left,top))
        draw.text((left,16),"Фото "+label,font=font,fill="#19344d")
        def image(p):
            return (left+(p[0]-crop[0])*scale,top+(p[1]-crop[1])*scale)
        rows=[]
        vp=view["horizon_direction"]
        for ordinal,(point,state) in PICKS[label].items():
            x,y=point
            errs=[round(y-at_x(b,x,vp),2) for b in view["centres_px"]["B"]]
            nearest=int(np.argmin(np.abs(errs)))+1
            residual=errs[ordinal-1]
            p0=image(view["centres_px"]["B"][ordinal-1])
            p1=image((x,at_x(view["centres_px"]["B"][ordinal-1],x,vp)))
            draw.line([p0,p1],fill="#ffbc57",width=3)
            color="#69e7ff" if state=="window" else "#ff8d95"
            cx,cy=image(point)
            draw.ellipse((cx-4,cy-4,cx+4,cy+4),fill=color)
            draw.text((cx-29,cy-18),str(ordinal),font=tiny,fill=color,stroke_width=2,stroke_fill="#233345")
            rows.append(dict(ordinal=ordinal,d_visible_point_px=point,state=state,
                             residual_px_if_paired=residual,nearest_B_ordinal=nearest,
                             used_for_floor_matching=state=="window"))
        views.append(dict(view=label,source=view["path"],source_sha256=view["sha256"],rows=rows))
    draw.text((24,701),"Жёлтая линия — уровень через широкое окно B. Голубая точка — центр видимого третьего окна.",font=tiny,fill="#19344d")
    draw.text((24,726),"Розовые точки — обрезанные или перекрытые проёмы. За настилом положение порога неизвестно.",font=tiny,fill="#19344d")
    OUT.mkdir(exist_ok=True)
    p=OUT/"third-opening.png"
    canvas.save(p)
    report=dict(task="H4-003A",pairs_sha256=sha(PAIRS),views=views,comparison_sha256=sha(p),
                limits="Approximate picked pixels and source-specific directions. Not a metric fit. Glazing above platforms is not itself a doorway threshold.")
    (OUT/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    for v in views:
        print(v["view"],[(r["ordinal"],r["nearest_B_ordinal"],r["residual_px_if_paired"],r["state"]) for r in v["rows"]])

if __name__=="__main__":
    main()
