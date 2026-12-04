import hashlib,json,sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path.cwd()/'tools'))
from compare_drone_reference import extract_video_frames,reference_mask

work,pkg,renders=map(Path,sys.argv[1:])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

cameras_path=pkg/'sheet-comparison/cameras.json'
manifest_path=renders/'render-manifest.json'
config=json.loads(cameras_path.read_text())
manifest=json.loads(manifest_path.read_text())
assert digest(cameras_path)==manifest['camera_config_sha256']
source=Path('references/alexander-shevchuk-drone')
video=source/'video-cam.mp4'
assert digest(video)==config['reference_video_sha256']
source_poses=[{'source_frame':p['matched_video_frame'],'name':p['name']} for p in config['views']]
images=extract_video_frames(video,source_poses,work)
scores=[]
for pose,item in zip(config['views'],manifest['images'],strict=True):
    assert pose['name']==item['view']
    path=renders/item['path']
    assert digest(path)==item['sha256']
    image=Path(pose['source_image'])
    assert digest(image)==pose['source_sha256']
    with Image.open(image) as sheet, Image.open(images[pose['matched_video_frame']]) as frame, Image.open(path) as cad:
        assert sheet.crop(pose['source_crop']).size==cad.size
        masks=[reference_mask(np.asarray(sheet.crop(pose['source_crop']).convert('RGB'))),
               reference_mask(np.asarray(frame.resize(cad.size,Image.Resampling.LANCZOS).convert('RGB'))),
               np.asarray(cad.convert('RGBA'))[:,:,3]>127]
    def iou(i,j):
        a,b=masks[i],masks[j]
        return float((a&b).sum()/(a|b).sum())
    scores.append(dict(view=pose['name'],source_frame=pose['matched_video_frame'],video_sheet_iou=iou(0,1),cad_video_iou=iou(2,1),cad_sheet_iou=iou(2,0)))
means={key:float(np.mean([row[key] for row in scores])) for key in ('video_sheet_iou','cad_video_iou','cad_sheet_iou')}
report=dict(fcstd_sha256=manifest['fcstd_sha256'],camera_config_sha256=digest(cameras_path),
            render_manifest_sha256=digest(manifest_path),reference_video_sha256=digest(video),
            resolution=config['resolution'],method='Source-only diagnostic: compare reference video frames resized to the corresponding JPEG contact-sheet cells, using their archived cameras and identical foreground extraction.',
            means=means,views=scores)
(work/'matched-source-masks.json').write_text(json.dumps(report,indent=2)+'\n')
print(means)
