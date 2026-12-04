"""Verify the current VINTROX Drone appearance package and fixed-camera evidence."""
from pathlib import Path
import hashlib
import json
import math
import re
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
    entry_manifest = read(cad/'concept-manifest.json')
    req(all(entry_manifest.get(key) == manifest[key]
            for key in ('revision', 'fcstd_sha256', 'step_sha256', 'visible_features')),
        'entry model manifest differs from the formal package')
    req(read(cad/'readback-verification.json') == rb,
        'entry readback differs from the formal package')
    req(entry_manifest['screen_panel_mm'] == manifest['screen_panel_mm'] == [210, 160, 2]
        and entry_manifest['active_area_mm'] == manifest['active_area_mm'] == [200, 150],
        'measured display dimensions differ')
    req(manifest['revision']==pkg.name,'wrong package revision'); req(manifest['fcstd_sha256']==mh and manifest['step_sha256']==sh,'manifest hashes differ'); req(rb['fcstd_sha256']==mh and rb['step_sha256']==sh,'readback hashes differ')
    visible = manifest['visible_features']
    solids = manifest['step_solids']
    req(rb['all_shapes_valid'] and rb['all_shapes_closed'] and rb['step_valid'] and rb['step_closed'],'invalid or open saved geometry')
    req(visible > 0 and solids > 0 and rb['visible_objects'] == visible
        and rb['visible_solids'] == rb['step_solids'] == solids, 'entity counts differ')
    req(rb['relative_volume_error'] < .001, 'STEP volume error exceeds bound')
    req(colors['fcstd_sha256'] == mh and colors['step_sha256'] == sh
        and colors['checked_solids'] == colors['expected_solids'] == solids
        and colors['unmatched_solids'] == 0, 'STEP color readback incomplete')
    step_data = step.read_bytes()
    exported_styles = len(re.findall(rb'^#\d+\s*=\s*STYLED_ITEM\s*\(', step_data, re.MULTILINE))
    exported_colors = len(re.findall(rb'^#\d+\s*=\s*COLOUR_RGB\s*\(', step_data, re.MULTILINE))
    req(exported_styles > 0 and exported_colors > 0, 'STEP contains no explicit RGB surface styles')
    color_preview = pkg/'step-isometric.png'
    req(color_preview.is_file() and digest(color_preview) == colors.get('screenshot_sha256'),
        'STEP color readback preview differs')
    with ZipFile(model) as z:
        req('GuiDocument.xml' in z.namelist(),'GuiDocument.xml missing')
        if 'GuiDocument.xml' in z.namelist():
            gui = ElementTree.fromstring(z.read('GuiDocument.xml'))
            providers = gui.findall('.//ViewProvider')
            shown = [n for n in providers if n.find('./Properties/Property[@name="Visibility"]/Bool[@value="true"]') is not None]
            req(len(shown) == visible, 'saved GUI visibility differs')
            req(all(n.find('./Properties/Property[@name="ShapeAppearance"]/MaterialList') is not None
                    for n in shown), 'saved color resources missing')
            visible_names = {node.attrib['name'] for node in shown}
            supports = {name for name in visible_names if name.startswith('SupportShaft')}
            req(len(supports) == manifest['supports'] == 4, 'missing visible support shaft')
            req(len([name for name in visible_names if name.startswith('UtilityBarrel')]) == 1,
                'expected one visible external barrel')
            for side in ('Left', 'Right'):
                req({f'CheekDial{side}', f'CheekPerforatedPanel{side}', f'VentBacking{side}'}
                    <= visible_names
                    and any(name.startswith(f'CheekVentRib{side}') for name in visible_names),
                    f'missing visible {side.lower()} controls or grille')
    nm = read(pkg/'native-display/native-display-verification.json')['models'][0]
    req(nm['fcstd_sha256'] == mh and nm['visible_objects'] == visible
        and nm['native_visibility_equals_mesh']
        and nm['native_color_triples'] == colors['distinct_diffuse_rgb'], 'native display audit incomplete')
    for item in nm.get('views', []):
        path = pkg/'native-display'/item['path']
        req(path.is_file() and digest(path) == item['sha256'], f'native preview differs: {path.name}')
    req(digest(pkg/'candidate.FCStd') == mh and digest(pkg/'candidate.step') == sh,
        'comparison package CAD differs from the formal delivery')
    render_dir = cad/'renders'
    preview = read(render_dir/'render-manifest.json')
    req(preview['fcstd_sha256'] == mh and preview['cad_geometry_features'] == rb['visible_objects'],
        'preview model binding differs')
    req({item['view'] for item in preview['images']} ==
        {'hero', 'front', 'right', 'rear', 'closeup', 'top', 'underside', 'armour-detail', 'nozzle-detail'},
        'missing formal preview views')
    req(preview['turntable']['unique_angles'] >= 8, 'insufficient turntable coverage')
    for item in [*preview['images'], preview['turntable'], preview['review_board']]:
        path = render_dir/item['path']
        req(path.is_file() and digest(path) == item['sha256'], f'preview differs: {path.name}')
    reference_dir = Path(root)/'references/alexander-shevchuk-drone'
    video_hash = digest(reference_dir/'video-cam.mp4')
    reference_images = {path.relative_to(root).as_posix() for path in reference_dir.iterdir()
                        if path.suffix.lower() in {'.jpg', '.jpeg', '.png'}}
    excluded_supports = ['SupportShaft', 'SupportFoot', 'SupportSocket', 'CentralSupportSeat']
    used_images = set()
    scores={}
    for group,expected in (('video',10),('stills',7),('sheet',10)):
        rep=read(pkg/f'{group}-comparison/comparison-report.json'); vals=[x['silhouette_iou'] for x in rep['views']]; req(rep['fcstd_sha256']==mh,f'stale {group} comparison'); req(len(vals)==expected,f'wrong {group} view count'); req(math.isclose(sum(vals)/len(vals),rep['mean_silhouette_iou'],abs_tol=1e-12),f'bad {group} mean'); scores[group]={'views':len(vals),'mean_silhouette_iou':sum(vals)/len(vals)}
        folder = pkg/f'{group}-comparison'
        camera_path = folder/'cameras.json'
        cameras = read(camera_path)
        req(rep['camera_config_sha256'] == digest(camera_path), f'{group} camera file differs')
        req(rep['reference_video_sha256'] == cameras['reference_video_sha256'] == video_hash,
            f'{group} reference video differs')
        req(rep['excluded_from_cad'] == excluded_supports,
            f'{group} silhouette exclusion differs')
        req([(view['view'], view.get('source_image'), view.get('source_frame')) for view in rep['views']]
            == [(pose['name'], pose.get('source_image'), pose.get('source_frame')) for pose in cameras['views']],
            f'{group} source views differ')
        for pose in cameras['views']:
            if 'source_image' in pose:
                source = Path(root)/pose['source_image']
                req(source.is_file() and digest(source) == pose['source_sha256'],
                    f'{group} source image differs: {source.name}')
                used_images.add(pose['source_image'])
            for suffix in ('overlay', 'edges', 'difference'):
                req((folder/f"{pose['name']}-{suffix}.png").is_file(),
                    f"{group} missing {pose['name']} {suffix}")
    req(used_images == reference_images, 'reference image coverage differs')
    orbit = pkg / 'dense-video-audit'
    expected_orbit_views = manifest.get('dense_video_views')
    if expected_orbit_views is not None:
        req(entry_manifest.get('dense_video_views') == expected_orbit_views,
            'entry model orbit coverage differs')
        req(orbit.is_dir(), 'missing dense video audit')
    if orbit.is_dir():
        camera_path = orbit / 'cameras.json'
        render_path = orbit / 'render-manifest.json'
        cameras = read(camera_path)
        renders = read(render_path)
        report = read(orbit / 'comparison-report.json')
        req(report['fcstd_sha256'] == renders['fcstd_sha256'] == mh,
            'stale dense video comparison')
        req(report['camera_config_sha256'] == renders['camera_config_sha256']
            == digest(camera_path), 'dense video camera file differs')
        req(report['render_manifest_sha256'] == digest(render_path),
            'dense video render manifest differs')
        req(report['reference_video_sha256'] == cameras['reference_video_sha256'] == video_hash,
            'dense video reference differs')
        req(report['excluded_from_cad'] == renders['excluded_added_support_prefixes']
            == excluded_supports,
            'dense video silhouette exclusion differs')
        frames = [(pose['name'], pose['source_frame']) for pose in cameras['views']]
        req(frames == [(view['view'], view['source_frame']) for view in report['views']]
            and [name for name, _ in frames] == [image['view'] for image in renders['images']]
            and len({frame for _, frame in frames}) == len(frames) >= 8,
            'dense video orbit coverage differs')
        if expected_orbit_views is not None:
            req(len(frames) == expected_orbit_views, 'wrong dense video view count')
        values = [view['silhouette_iou'] for view in report['views']]
        mean = sum(values) / len(values) if values else 0
        req(math.isclose(mean, report['mean_silhouette_iou'], abs_tol=1e-12),
            'bad dense video mean')
        scores['dense_video'] = {'views': len(values), 'mean_silhouette_iou': mean}
    contours = read(pkg/'current-component-contours.json')
    rows = contours['views']
    summary = {'observations': len(rows),
               'reference_points': sum(len(row['reference_px']) for row in rows),
               'within_5_percent': sum(row['max_screen_fraction'] <= .05 for row in rows),
               'max_screen_fraction': max(row['max_screen_fraction'] for row in rows)}
    req(contours['fcstd_sha256'] == mh
        and contours['mesh_sha256'] == read(pkg/'mesh-archive.json')['mesh_sha256']
        and contours['summary'] == summary, 'component contour report differs')
    loop_path = pkg/'visible-loop-edges.json'
    loop_summary = None
    if loop_path.is_file():
        loops = read(loop_path)
        req(loops['fcstd_sha256'] == mh
            and loops['camera_config_sha256'] == digest(pkg/'video-comparison/cameras.json'),
            'underbody loop report differs')
        fractions = [row['measurements'][-1]['max_fraction_projected_screen_width']
                     for row in loops['views']]
        loop_summary = {'observations': len(fractions),
                        'reference_points': sum(len(row['reference_px']) for row in loops['views']),
                        'within_5_percent': sum(value <= .05 for value in fractions),
                        'max_screen_fraction': max(fractions)}
    result = {'passed':not errors,'errors':errors,'revision':manifest['revision'],'fcstd_sha256':mh,'step_sha256':sh,'visible_features':visible,'step_solids':solids,'step_diffuse_colors':colors['distinct_diffuse_rgb'],'comparisons':scores,'component_contours':summary,'underbody_loop_contours':loop_summary,'physical_validation':False,'limitations':['measured planar screen is retained','reference may use curved screen','no physical, optical, manufacturing, assembly, electrical, acoustic or thermal acceptance']}
    lip = manifest.get('side_lip_contour_report')
    req(entry_manifest.get('side_lip_contour_report') == lip, 'entry model side lip report differs')
    if lip:
        annotations_path = pkg.parent / 'side-ring-fit.json'
        annotations = read(annotations_path)['observations']
        lip_path = pkg / lip
        report = read(lip_path)
        lip_cameras_path = lip_path.with_name('cameras.json')
        lip_cameras = read(lip_cameras_path)
        video_cameras = read(pkg / 'video-comparison/cameras.json')
        fixed_poses = {pose['name']: pose for pose in video_cameras['views']}
        lip_poses = {pose['name']: pose for pose in lip_cameras['views']}
        req(report['camera_sha256'] == digest(lip_cameras_path)
            and lip_cameras['resolution'] == video_cameras['resolution']
            and lip_cameras['reference_video_sha256'] == video_hash
            and all(lip_poses.get(row['view']) == fixed_poses.get(row['view'])
                    and row['view'] in fixed_poses
                    and fixed_poses[row['view']]['source_frame'] == row['source_frame']
                    for row in report['views']), 'side lip cameras differ')
        req(report['fcstd_sha256'] == mh
            and report['source_annotations_sha256'] == digest(annotations_path),
            'stale side lip contour report')
        rows = report['views']
        req([(row['source_frame'], row['side'], row['reference_px']) for row in rows]
            == [(row['source_frame'], 'Left' if row['side'] == -1 else 'Right',
                 row['reference_px']) for row in annotations], 'side lip observations differ')
        fractions = []
        for row in rows:
            edge = row['objects']['SpeakerOuterLip' + row['side']]
            distances = edge['distance_px']
            if len(distances) != len(row['reference_px']) or not distances or row['screen_width_px'] <= 0:
                errors.append('side lip distances or screen width differ')
                continue
            fraction = max(distances) / row['screen_width_px']
            req(all(math.isfinite(distance) and distance >= 0 for distance in distances)
                and math.isclose(fraction, edge['max_screen_fraction'], abs_tol=1e-12),
                'side lip screen fraction differs')
            fractions.append(fraction)
        result['side_lip_contours'] = {
            'observations': len(rows),
            'reference_points': sum(len(row['reference_px']) for row in rows),
            'within_5_percent': sum(fraction <= .05 for fraction in fractions),
            'max_screen_fraction': max(fractions, default=None),
        }
    result['passed'] = not errors
    return result
if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]; result=verify(root); (root/'cad/drone-concept/delivery-verification-current.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); print(json.dumps(result,indent=2,ensure_ascii=False)); raise SystemExit(0 if result['passed'] else 1)
