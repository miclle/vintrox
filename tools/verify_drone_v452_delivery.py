"""Verify the current VINTROX Drone appearance package and fixed-camera evidence."""
from pathlib import Path
import hashlib
import json
import math
from zipfile import ZipFile
from xml.etree import ElementTree

def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def verify(root):
    cad=Path(root)/'cad/drone-concept'; errors=[]
    def req(condition,message):
        if not condition: errors.append(message)
    model=cad/'vintrox-drone-concept.FCStd'; step=cad/'vintrox-drone-concept.step'; mh=digest(model); sh=digest(step)
    manifests = [path for path in cad.glob('comparison/*/concept-manifest.json')
                 if read(path).get('status', '').startswith('candidate promoted')
                 and read(path).get('fcstd_sha256') == mh]
    if len(manifests) != 1:
        raise ValueError(f'expected one promoted appearance manifest, found {len(manifests)}')
    pkg = manifests[0].parent
    manifest=read(pkg/'concept-manifest.json'); rb=read(pkg/'readback-verification.json'); colors=read(pkg/'step-colors.json')
    req(manifest['revision']==pkg.name,'wrong package revision'); req(manifest['fcstd_sha256']==mh and manifest['step_sha256']==sh,'manifest hashes differ'); req(rb['fcstd_sha256']==mh and rb['step_sha256']==sh,'readback hashes differ')
    req(rb['all_shapes_valid'] and rb['all_shapes_closed'] and rb['step_valid'] and rb['step_closed'],'invalid or open saved geometry'); req(rb['visible_objects']==667 and rb['visible_solids']==1045 and rb['step_solids']==1045,'entity counts differ'); req(rb['relative_volume_error']<.001,'STEP volume error exceeds bound')
    req(colors['fcstd_sha256']==mh and colors['step_sha256']==sh and colors['checked_solids']==1045 and colors['expected_solids']==1045 and colors['unmatched_solids']==0,'STEP color readback incomplete')
    with ZipFile(model) as z:
        req('GuiDocument.xml' in z.namelist(),'GuiDocument.xml missing')
        if 'GuiDocument.xml' in z.namelist():
            gui=ElementTree.fromstring(z.read('GuiDocument.xml')); providers=gui.findall('.//ViewProvider'); visible=[n for n in providers if n.find('./Properties/Property[@name="Visibility"]/Bool[@value="true"]') is not None]; req(len(visible)==667,'saved GUI visibility differs'); req(sum(1 for n in providers if n.find('./Properties/Property[@name="ShapeAppearance"]/MaterialList') is not None)>=667,'saved color resources missing')
    native=read(pkg/'native-display/native-display-verification.json'); nm=native['models'][0]; req(nm['fcstd_sha256']==digest(pkg/'candidate.FCStd') and nm['visible_objects']==667 and nm['native_visibility_equals_mesh'],'native display audit incomplete')
    scores={}
    for group,expected in (('video',10),('stills',7),('sheet',10)):
        rep=read(pkg/f'{group}-comparison/comparison-report.json'); vals=[x['silhouette_iou'] for x in rep['views']]; req(rep['fcstd_sha256']==mh,f'stale {group} comparison'); req(len(vals)==expected,f'wrong {group} view count'); req(math.isclose(sum(vals)/len(vals),rep['mean_silhouette_iou'],abs_tol=1e-12),f'bad {group} mean'); scores[group]={'views':len(vals),'mean_silhouette_iou':sum(vals)/len(vals)}
    return {'passed':not errors,'errors':errors,'revision':manifest['revision'],'fcstd_sha256':mh,'step_sha256':sh,'visible_features':667,'step_solids':1045,'step_diffuse_colors':colors['distinct_diffuse_rgb'],'comparisons':scores,'physical_validation':False,'limitations':['measured planar screen is retained','reference may use curved screen','no physical, optical, manufacturing, assembly, electrical, acoustic or thermal acceptance']}
if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]; result=verify(root); (root/'cad/drone-concept/delivery-verification-current.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); print(json.dumps(result,indent=2,ensure_ascii=False)); raise SystemExit(0 if result['passed'] else 1)
