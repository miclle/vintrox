"""Recompute current saved-CAD component contour diagnostics.

The annotation coordinates are historical reference observations. Only the
candidate geometry, fixed cameras, and opaque object-ID renders are refreshed.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree


def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def belongs(name, component):
    if component == 'brow': return name in ('ProjectingBrow', 'BrowUnderside')
    if component == 'liner': return name == 'BrowUnderside'
    if component == 'petal': return name.startswith('NozzlePetal')
    if component in ('wing Left', 'wing Right'):
        return name.startswith('Wing') and component.split()[1] in name
    raise ValueError(component)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--package',type=Path,required=True)
    ap.add_argument('--annotations',type=Path,required=True)
    ap.add_argument('--work-dir',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    package=a.package; work=a.work_dir
    annotations=json.loads(a.annotations.read_text())
    mesh=json.loads((work/'meshes.json').read_text())
    model_hash=digest(package/'candidate.FCStd')
    if mesh['fcstd_sha256'] != model_hash: raise ValueError('mesh/model mismatch')
    screen=np.asarray(next(o['vertices'] for o in mesh['objects'] if o['name']=='ScreenPanel210x160x2'))
    records=[]
    groups={}
    for row in annotations['views']:
        view=row['view']; group='video' if view.startswith('video') else 'stills'
        groups.setdefault(group,[]).append(row)
    for group,rows in groups.items():
        cameras=json.loads((package/f'{group}-comparison/cameras.json').read_text())
        camera_hash=digest(package/f'{group}-comparison/cameras.json')
        manifest=json.loads((work/f'{group}-ids/object-id-manifest.json').read_text())
        if manifest['fcstd_sha256'] != model_hash or manifest['camera_config_sha256'] != camera_hash:
            raise ValueError(f'{group} ID binding mismatch')
        objects=manifest['objects']; palette=cKDTree([o['rgb'] for o in objects])
        for row in rows:
            view=row['view']
            item=next(i for i in manifest['images'] if i['view']==view)
            image=work/f'{group}-ids'/item['path']
            if digest(image)!=item['sha256']: raise ValueError('image hash mismatch')
            rgba=np.asarray(Image.open(image).convert('RGBA'))
            dist,index=palette.query(rgba[:,:,:3].reshape(-1,3))
            opaque=(rgba[:,:,3]>127)&(dist.reshape(rgba.shape[:2])<6)
            family=np.asarray([belongs(o['name'],row['component']) for o in objects])
            mask=opaque & family[index].reshape(opaque.shape)
            edge=mask ^ ndimage.binary_erosion(mask)
            yy,xx=np.nonzero(edge)
            if not len(xx): raise ValueError(f'no visible edge {view} {row["component"]}')
            points=np.column_stack([xx,yy]); observed=np.asarray(row['reference_px'])
            measured,indices=cKDTree(points).query(observed)
            pose=next(p for p in cameras['views'] if p['name']==view)
            size=pose.get('resolution',cameras['resolution'])
            focal=pose['lens_mm']/pose['sensor_width_mm']*size[0]
            eye=np.asarray(pose['eye_mm']); target=np.asarray(pose['target_mm']); forward=target-eye; forward/=np.linalg.norm(forward)
            right=np.cross(forward,[0,0,1]); right/=np.linalg.norm(right); up=np.cross(right,forward)
            delta=screen-eye; depth=delta@forward
            projected=np.column_stack([size[0]/2+focal*(delta@right)/depth,size[1]/2-focal*(delta@up)/depth])
            span=float(np.ptp(projected[:,0]))
            nearest=points[indices]
            records.append({
                'component':row['component'],'view':view,
                'reference_px':observed.tolist(),'nearest_visible_edge_px':nearest.tolist(),
                'distance_px':measured.tolist(),'rms_px':float(np.sqrt(np.mean(measured**2))),
                'projected_screen_width_px':span,'max_screen_fraction':float(measured.max()/span),
                'camera_sha256':camera_hash,'id_manifest_sha256':digest(work/f'{group}-ids/object-id-manifest.json'),
                'id_image_sha256':digest(image),
                'source_annotations_sha256':digest(a.annotations),
            })
    output={'fcstd_sha256':model_hash,'mesh_sha256':digest(work/'meshes.json'),
            'script_sha256':digest(Path(__file__)),
            'method':'One-way distance from archived reference annotations to opaque visible CAD family edges using current v452 saved triangles.',
            'views':records,
            'annotation_source':'v449 visible-components.json reference pixels and component labels only',
            'registration':'fixed calibrated camera projection only; no image warp, stretch, per-part alignment, or omitted visible parts',
            'summary':{'observations':len(records),'reference_points':sum(len(r['reference_px']) for r in records),
                       'within_5_percent':sum(r['max_screen_fraction']<=.05 for r in records),
                       'max_screen_fraction':max(r['max_screen_fraction'] for r in records)},
            'limitations':['annotations are historical manual reference points, not held-out samples',
                           'ID edges include occlusion boundaries and approximate antialiased edges',
                           'coverage is partial observed portions, not complete hidden-part acceptance',
                           'screen width is view dependent near side views',
                           'no physical, manufacturing, optical, electrical, acoustic or thermal acceptance']}
    a.output.write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(output['summary']))
main()
