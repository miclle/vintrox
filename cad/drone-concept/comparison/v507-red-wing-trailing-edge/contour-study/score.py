from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path.cwd()/'tools'))
from compare_drone_reference import reference_mask

study = Path(sys.argv[-2]).resolve()
base=Path(sys.argv[-1]).resolve()
configs=json.loads((study/'screen-cameras.json').read_text())
for inset in (2,4):
    rows=[]
    for pose in configs['views']:
        frame=pose['source_frame']
        name=pose['name']
        candidate=study/f'inset-{inset}'/'screen-renders'/f'{name}.png'
        if not candidate.is_file():
            continue
        ref = np.asarray(Image.open(base/'dense-comparison/reference-frames'/f'frame-{frame//5+1:02}.png').convert('RGB'))
        rgba = np.asarray(Image.open(base/'dense-renders'/f'{name}.png').convert('RGBA'))
        new_rgba = np.asarray(Image.open(candidate).convert('RGBA'))
        strong=reference_mask(ref)
        weak = ndimage.binary_propagation(strong, mask=ndimage.binary_closing(ref.max(axis=2)>6, iterations=2)|strong)
        ext=ndimage.binary_fill_holes(weak)
        before,after = rgba[:,:,3]>127,new_rgba[:,:,3]>127
        removed=before&~after
        added=after&~before
        a=float((before&strong).sum()/(before|strong).sum())
        b=float((after&strong).sum()/(after|strong).sum())
        rows.append(dict(view=name, frame=frame, baseline_iou=a, iou=b,
           removed_outside_outer=int((removed&~ext).sum()),removed_source_foreground=int((removed&strong).sum()),
           removed_total=int(removed.sum()), added=int(added.sum())))
    print(inset,[(r['frame'],round((r['iou']-r['baseline_iou'])*100,5),r['removed_total'],r['removed_outside_outer']) for r in rows])
    if len(rows) == len(configs['views']):
        print(np.mean([(r['iou']-r['baseline_iou'])*100 for r in rows]))
        (study/f'inset-{inset}'/'screen-score.json').write_text(json.dumps(rows,indent=2)+'\n')
