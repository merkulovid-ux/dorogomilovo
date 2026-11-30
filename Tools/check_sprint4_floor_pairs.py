"""Check window row correspondences using horizontal vanishing rays in each source."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"Evidence/Sprint4FloorPairs20261118"

def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8-sig"))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def projected_y(point, x, vp):
    a,b,c=np.cross([*point,1],vp)
    return -(a*x+c)/b

def main():
    paths=["Evidence/Sprint4WallPlane20261117/diagnostic.json",
           "References/Facade/SourceReview20261112/source12-wall-observations.json",
           "Evidence/Sprint4JambDirections20261118/report.json",
           "Evidence/Sprint4Source12Directions20261118/report.json"]
    wall,obs,jamb,directions=map(read,paths)
    # Native-pixel visual centre picks. Near-right column only; no claim of use or access.
    # The upper B boxes in photo06 were reread from the frame interiors.
    manual=[
        {"B":[[360,441],[349,367],[341,297],[338,239],[331,180],[326,126],[321,77]],
         "C":[[442,451],[431,382],[421,318],[408,251],[402,203],[394,151],[388,98]]},
        {"C":[[430,258],[417,210],[410,176],[402,147],[393,125],[388,106],[381,90]]},
    ]
    variants=[
        ("06",wall["source"],wall["source_sha256"],wall["observations"],"source_px",
         jamb["central_horizontal_vp_homogeneous"],(208,48,466,495)),
        ("12",directions["source"],directions["source_sha256"],obs["observations"],"source12_px",
         directions["horizontal_vp_homogeneous"],(247,76,465,290)),
    ]
    canvas=Image.new("RGB",(1120,760),"#f1f4f8")
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",21)
    tiny=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
    reports=[]
    for i,(label,path,expected,observations,key,vp,crop) in enumerate(variants):
        assert sha(path)==expected
        centres={c:[next(o[key] for o in observations if o["id"]==f"{c}-visibleband{k:02}") for k in range(1,8)]
                 for c in "AB"}
        centres.update(manual[i])
        residuals=[]
        for idx,(x,y) in enumerate(centres["C"]):
            errors={c:[round(y-projected_y(point,x,vp),2) for point in centres[c]] for c in "AB"}
            residuals.append(dict(c_ordinal=idx+1, c_px=[x,y], errors_px=errors,
                nearest={c:int(np.argmin(np.abs(delta)))+1 for c,delta in errors.items()}))
        origin=(20+i*550,54)
        with Image.open(ROOT/path) as source:
            pic=source.convert("RGB").crop(crop)
        scale=min(520/pic.width,640/pic.height)
        canvas.paste(pic.resize((round(pic.width*scale),round(pic.height*scale))),origin)
        draw.text((origin[0],15),"Фото "+label,font=font,fill="#19344d")
        def image_point(p):
            return origin[0]+(p[0]-crop[0])*scale,origin[1]+(p[1]-crop[1])*scale
        for j,(b,c) in enumerate(zip(centres["B"],centres["C"]),1):
            a=image_point(b)
            end=image_point((c[0],projected_y(b,c[0],vp)))
            draw.line([a,end],fill="#ffbf52",width=3)
            for pt,clr in ((b,"#ffbf52"),(c,"#57e0ff")):
                x,y=image_point(pt)
                draw.ellipse((x-4,y-4,x+4,y+4),fill=clr)
            x,y=image_point(c)
            draw.text((x+8,y-11),str(j),font=tiny,fill="#a2f1ff",stroke_width=1,stroke_fill="#142e43")
        reports.append(dict(view=label,path=path,sha256=expected,centres_px=centres,
                            manual_selection=manual[i],horizon_direction=vp,residuals=residuals))
    draw.text((20,714),"Жёлтая линия: направление уровня через B. Голубая точка: оценённый центр окна C.",font=tiny,fill="#19344d")
    draw.text((20,738),"Нумерация снизу вверх в кадре. Это проверка пар проёмов, без определения функций или этажей.",font=tiny,fill="#19344d")
    OUT.mkdir(exist_ok=True)
    canvas.save(OUT/"pairs.png")
    result=dict(task="H4-003A",inputs={p:sha(p) for p in paths},
                views=reports,visual_sha256=sha("Evidence/Sprint4FloorPairs20261118/pairs.png"),
                scope="Native-pixel rough visual centres. Horizontal direction fitted previously to independent frame heads. Residuals include markup and possible size differences. Not floor calibration.")
    (OUT/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    for view in reports:
        print(view["view"],[(r["nearest"],r["errors_px"]["A"][i],r["errors_px"]["B"][i]) for i,r in enumerate(view["residuals"])])
if __name__=="__main__":
    main()
