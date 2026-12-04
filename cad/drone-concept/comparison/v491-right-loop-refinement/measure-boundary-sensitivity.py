"""Audit fixed-camera video differences against a weak source envelope."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

work, package = map(Path, sys.argv[1:])
sys.path.insert(0, str(Path.cwd()/'tools'))
from compare_drone_reference import reference_mask

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def components(mask):
    labels, _ = ndimage.label(mask)
    sizes = np.bincount(labels.ravel())
    slices = ndimage.find_objects(labels)
    return [{'pixels': int(sizes[index]), 'bbox_xyxy': [box[1].start,box[0].start,box[1].stop,box[0].stop]}
            for index in sorted(range(1,len(sizes)),key=lambda k: -sizes[k])[:5]
            if (box := slices[index-1]) is not None]

def include_object_ids(folder, rows, excess_by_view, model_sha256):
    manifest_path = folder / 'object-id-manifest.json'
    ids = json.loads(manifest_path.read_text())
    assert ids['fcstd_sha256'] == model_sha256
    assert ids['camera_config_sha256'] == digest(folder.parent / 'region-cameras.json')
    names = [o['name'] for o in ids['objects']]
    palette = cKDTree([o['rgb'] for o in ids['objects']])
    for item in ids['images']:
        row = next(r for r in rows if r['view'] == item['view'])
        path = folder / item['path']
        assert digest(path) == item['sha256']
        rgba = np.asarray(Image.open(path).convert('RGBA'))
        for region in row['far_cad_components']:
            x, y, right, bottom = region['bbox_xyxy']
            labels, count = ndimage.label(excess_by_view[row['view']][y:bottom, x:right])
            region_index = next(i for i in range(1, count + 1)
                                if (labels == i).sum() == region['pixels'])
            samples = rgba[y:bottom, x:right][labels == region_index]
            errors, indices = palette.query(samples[:, :3])
            counts = Counter(names[i] for i in indices[(errors < 6) & (samples[:, 3] > 127)])
            region['visible_cad_objects'] = [
                {'name': name, 'pixels': pixels} for name, pixels in counts.most_common(5)
            ]


report_path = package/'video-comparison/comparison-report.json'
report = json.loads(report_path.read_text())
manifest_path = work/'video-renders/render-manifest.json'
manifest = json.loads(manifest_path.read_text())
assert report['fcstd_sha256'] == manifest['fcstd_sha256']
assert report['camera_config_sha256'] == manifest['camera_config_sha256']
assert len(report['views']) == len(manifest['images'])
rows = []
excess_by_view = {}
for index, item in enumerate(manifest['images']):
    path = work/'video-renders'/item['path']
    assert digest(path) == item['sha256']
    cad = np.asarray(Image.open(path).convert('RGBA'))[:,:,3] > 127
    source = np.asarray(Image.open(package/f'video-comparison/reference-frames/frame-{index+1:02}.png').convert('RGB'))
    ref = reference_mask(source)
    original = report['views'][index]
    assert original['view'] == item['view']
    assert int(cad.sum()) == original['cad_foreground_px']
    assert int(ref.sum()) == original['reference_foreground_px']
    weak = ndimage.binary_fill_holes(np.max(source,axis=2) > 4)
    far = (cad & ~ref) & (ndimage.distance_transform_edt(~weak) > 4)
    excess_by_view[item['view']] = far
    missing = ref & ~cad
    far_missing = missing & (ndimage.distance_transform_edt(~cad) > 4)
    unresolved = (cad & ~ref) & ~far
    bound = int(ref.sum()) / int((ref | cad).sum() - far.sum())
    metric = int((ref & cad).sum())/int((ref | cad).sum())
    assert metric == original['silhouette_iou']
    rows.append(dict(view=item['view'],source_frame=original['source_frame'],original_iou=metric,
                     cad_beyond_weak_and_margin_px=int(far.sum()),reference_missing_px=int(missing.sum()),
                     other_cad_excess_px=int(unresolved.sum()),conditional_iou=bound,
                     far_cad_components=components(far),far_reference_components=components(far_missing)))
id_folder = work / 'region-ids'
if (id_folder / 'object-id-manifest.json').is_file():
    include_object_ids(id_folder, rows, excess_by_view, report['fcstd_sha256'])

result = dict(fcstd_sha256=report['fcstd_sha256'], camera_sha256=report['camera_config_sha256'],
              source_report_sha256=digest(report_path), render_manifest_sha256=digest(manifest_path),
              method='Build weak reference envelope with max RGB > 4 and fill holes. Identify CAD excess beyond a 4 px margin and missing reference beyond 4 px of CAD.',
              conditional_iou_definition='Hypothetically fill all missing primary foreground and remove only CAD excess beyond the weak reference margin. The result is a diagnostic and does not replace primary IoU.',
              original_mean=report['mean_silhouette_iou'],
              conditional_mean=float(np.mean([r['conditional_iou'] for r in rows])), views=rows)
if (id_folder / 'object-id-manifest.json').is_file():
    result['object_id_cameras_sha256'] = digest(work / 'region-cameras.json')
    result['object_id_manifest_sha256'] = digest(id_folder / 'object-id-manifest.json')

(work/'boundary-sensitivity.json').write_text(json.dumps(result,indent=2)+'\n')
print(result['conditional_mean'])
for r in rows:
    print(r['source_frame'],r['cad_beyond_weak_and_margin_px'],r['far_cad_components'][:2],r['far_reference_components'][:2])
