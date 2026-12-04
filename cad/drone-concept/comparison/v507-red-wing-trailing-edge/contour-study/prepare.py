from pathlib import Path
import hashlib
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path.cwd() / 'tools'))
from compare_drone_reference import reference_mask

repo = Path.cwd()
study = Path(sys.argv[-2]).resolve()
baseline = repo/'cad/drone-concept/comparison/v506-right-cheek-lower-edge'
work = Path(sys.argv[-1]).resolve()
camera = baseline/'dense-video-audit/cameras.json'
renders = work/'dense-renders'
manifest_path = renders/'render-manifest.json'
manifest = json.loads(manifest_path.read_text())
report = json.loads((baseline/'dense-video-audit/comparison-report.json').read_text())
config = json.loads(camera.read_text())
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
assert digest(manifest_path) == report['render_manifest_sha256']
assert digest(camera) == manifest['camera_config_sha256']
assert digest(baseline/'candidate.FCStd') == manifest['fcstd_sha256']
assert [p['name'] for p in config['views']] == [p['view'] for p in manifest['images']]
assert digest(work/'meshes.json') == json.loads((baseline/'mesh-archive.json').read_text())['mesh_sha256']
samples=[]
fields=[]
rows=[]
for ordinal, (pose, render) in enumerate(zip(config['views'],manifest['images'])):
    ref_path = work/'dense-comparison/reference-frames'/f'frame-{ordinal+1:02}.png'
    cad_path = renders/render['path']
    assert digest(cad_path) == render['sha256']
    rgb = np.asarray(Image.open(ref_path).convert('RGB'))
    strength = rgb.max(axis=2)
    strong = reference_mask(rgb)
    weak = ndimage.binary_closing(strength>6, iterations=2) | strong
    # Keep only weak regions in contact with the formal foreground to reduce background speckle.
    weak = ndimage.binary_propagation(strong, mask=weak)
    exterior = ndimage.binary_fill_holes(weak)
    cad = np.asarray(Image.open(cad_path).convert('RGBA'))[:,:,3] > 127
    assert (strong & cad).sum() / (strong | cad).sum() == report['views'][ordinal]['silhouette_iou']
    field = np.stack([ndimage.distance_transform_edt(~mask) for mask in (strong, weak, exterior)])
    fields.append(np.minimum(field * 4, 255).astype(np.uint8))
    y,x = np.nonzero((cad & (field[0]>3))[2::5,2::5])
    samples.append(np.c_[x*5+2,y*5+2].tolist())
    rows.append(dict(view=pose['name'],source_frame=pose['source_frame'],reference_frame_sha256=digest(ref_path),
                     cad_only=int((cad & ~strong).sum()),cad_only_weak=int((cad & ~weak).sum()),
                     cad_only_weak_exterior=int((cad & ~exterior).sum()),
                     reference_only=int((strong & ~cad).sum()),
                     strong_foreground=int(strong.sum()),weak_foreground=int(weak.sum())))
np.save(study/'fields.npy',fields)
(study/'samples.json').write_text(json.dumps(samples))
(study/'masks.json').write_text(json.dumps(rows,indent=2))
print(len(rows),sum(map(len,samples)),np.mean([row['cad_only'] for row in rows]),np.mean([row['cad_only_weak_exterior'] for row in rows]))
