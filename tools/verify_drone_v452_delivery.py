"""Verify the v452 Drone appearance package and fixed-camera evidence."""
from pathlib import Path
import hashlib,json,math
from zipfile import ZipFile
from xml.etree import ElementTree

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def verify(root):
 cad=root/'cad/drone-concept'; pkg=cad/'comparison/v452-petal-tangential-0p90'; errors=[]
 def req(c,m):
  if not c: errors.append(m)
 model=cad/'vintrox-drone-concept.FCStd'; step=cad/'vintrox-drone-concept.step'; mh=digest(model); sh=digest(step)
 manifest=read(pkg/'concept-manifest.json'); rb=read(pkg/'readback-verification.json'); colors=read(pkg/'step-colors.json')
 req(manifest['revision']=='v452-petal-tangential-0p90','wrong package revision')
 req(manifest['fcstd_sha256']==mh and manifest['step_sha256']==sh,'manifest hashes differ')
 req(rb['fcstd_sha256']==mh and rb['step_sha256']==sh,'readback hashes differ')
 req(rb['all_fcstd_shapes_valid'] and rb['all_fcstd_shapes_closed'] and rb['step']['valid'] and rb['step']['closed'],'invalid or open saved geometry')
 req(rb['visible_features']==667 and rb['visible_names_from_gui']==667 and rb['step']['solids']==1045,'entity counts differ')
 req(rb['protected_supports_equal'],'support geometry changed')
 req(rb['visible_export_relative_volume_error'] < .001,'STEP volume error exceeds recorded bound')
 req(colors['fcstd_sha256']==mh and colors['step_sha256']==sh and colors['checked_solids']==1045 and colors['expected_solids']==1045 and colors['unmatched_solids']==0,'STEP color readback incomplete')
 with ZipFile(model) as z:
  req('GuiDocument.xml' in z.namelist(),'GuiDocument.xml missing')
  gui=ElementTree.fromstring(z.read('GuiDocument.xml'))
  visible=[n for n in gui.findall('.//ViewProvider') if n.find('./Properties/Property[@name="Visibility"]/Bool[@value="true"]') is not None]
  req(len(visible)==667,'saved GUI visibility differs')
  req(sum(1 for n in gui.findall('.//ViewProvider') if n.find('./Properties/Property[@name="ShapeAppearance"]/MaterialList') is not None)>=667,'saved color resources missing')
 previews=read(cad/'renders/render-manifest.json'); req(previews['fcstd_sha256']==mh and previews['cad_geometry_features']==667,'presentation render stale')
 for item in [*previews['images'],previews['review_board'],previews['turntable']]: req(digest(cad/'renders'/item['path'])==item['sha256'],'presentation media hash mismatch')
 native=read(pkg/'native-display/native-display-verification.json'); nm=native['models'][0]
 req(native['status'] in ('native-open-and-view-audit-completed','native-open-and-view-capture-completed') and nm['fcstd_sha256']==mh and nm['visible_objects']==667 and nm['native_visibility_equals_mesh'] and (nm.get('shape_valid', True)) and (nm.get('shape_closed', True)),'native display audit incomplete')
 contours=cad/pkg/'current-component-contours.json'
 req(contours.is_file(),'current component contour report missing')
 if contours.is_file():
  contour=read(contours); req(contour['fcstd_sha256']==mh and contour['mesh_sha256']==read(cad/'comparison/v452-petal-tangential-0p90/mesh-archive.json')['mesh_sha256'],'current component contour report stale')
  req(contour['summary']['observations']==17 and contour['summary']['reference_points']==140,'current component contour coverage differs')
  for group in ('video','stills'):
   ids=cad/pkg/'component-ids'/group; manifest=read(ids/'object-id-manifest.json'); req(manifest['fcstd_sha256']==mh,'component ID model stale '+group)
   req(manifest['camera_config_sha256']==digest(pkg/f'{group}-comparison/cameras.json'),'component ID camera stale '+group)
   for item in manifest['images']: req(digest(ids/item['path'])==item['sha256'],'component ID image hash mismatch '+item['view'])
 scores={}
 for group in ('video','stills','sheet'):
  rep=read(pkg/f'{group}-comparison/comparison-report.json'); req(rep['fcstd_sha256']==mh,'stale '+group+' comparison')
  vals=[x['silhouette_iou'] for x in rep['views']]; mean=sum(vals)/len(vals); req(math.isclose(mean,rep['mean_silhouette_iou'],abs_tol=1e-12),'bad '+group+' mean')
  expected={'video':10,'stills':7,'sheet':10}[group]; req(len(vals)==expected,'wrong '+group+' view count'); scores[group]={'views':len(vals),'mean_silhouette_iou':mean}
 result={'passed':not errors,'errors':errors,'revision':'v452-petal-tangential-0p90','fcstd_sha256':mh,'step_sha256':sh,'visible_features':667,'step_solids':1045,'step_diffuse_colors':colors['distinct_diffuse_rgb'],'comparisons':scores,'physical_validation':False,'limitations':['measured planar screen is retained','reference may use curved screen','headless native audit has no new GUI screenshots','no physical, optical, manufacturing, assembly, electrical, acoustic or thermal acceptance']}
 return result
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args(); root=Path(__file__).resolve().parents[1]; r=verify(root); out=a.output or root/'cad/drone-concept/delivery-verification-current.json'; out.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n'); print(json.dumps(r,indent=2,ensure_ascii=False)); raise SystemExit(0 if r['passed'] else 1)
