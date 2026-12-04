from collections import Counter
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance
import numpy as np

study=Path(sys.argv[-2]).resolve()
work=Path(sys.argv[-1]).resolve()
rows=json.loads((study/'rays.json').read_text())['records']
views=json.loads((study/'masks.json').read_text())
for label,prefixes in [
 ('brow',('BrowUnderside','ProjectingBrow','ControlRail')),
 ('loops',('UnderbodyLoop',)),('nozzles',('NozzlePetal','LowerPod')),
 ('wings',('Wing',)),('shell',('MainEnclosureShell',))]:
    active=[r for r in rows if r[3].startswith(prefixes) and r[9]>12 and sum(v[5]>12 for v in r[-1])>=2]
    counts=Counter(r[0] for r in active)
    picked=[]
    for idx,count in counts.most_common():
        if all(min(abs(idx-i),60-abs(idx-i)) >= 3 for i in picked):
            picked.append(idx)
            print(label, idx*5, count)
        if len(picked)==6:
            break
    board=Image.new('RGB',(1320,230*len(picked)))
    for line,i in enumerate(sorted(picked)):
        ref=Image.open(work/'dense-comparison/reference-frames'/f'frame-{i+1:02}.png').convert('RGB')
        cad=Image.open(work/'dense-renders'/(views[i]['view']+'.png'))
        rgba=np.asarray(cad); cad=Image.fromarray((rgba[:,:,:3]* (rgba[:,:,3:4]/255)).astype('uint8'))
        points=[(x,y,name) for idx,x,y,name,*_ in active if idx==i]
        bbox=(max(0,min(x for x,y,n in points)-40),max(0,min(y for x,y,n in points)-40),
              min(ref.width,max(x for x,y,n in points)+40),min(ref.height,max(y for x,y,n in points)+40))
        marked=ImageEnhance.Brightness(ref).enhance(2.5)
        draw=ImageDraw.Draw(marked)
        for x,y,name in points:
            draw.ellipse((x-1,y-1,x+1,y+1),fill=(255,0,120))
        draw=ImageDraw.Draw(board)
        for column,(title,img) in enumerate([(f'Frame {i*5} | Source',ref),('CAD',cad),('Raised brightness | weak-exterior samples',marked)]):
            img=img.crop(bbox)
            img.thumbnail((430,205),Image.Resampling.LANCZOS)
            board.paste(img,(column*440,line*230+20))
            draw.text((column*440+5,line*230+3),title)
    board.save(study/(label+'.png'))
