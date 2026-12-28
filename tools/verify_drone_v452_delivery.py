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
    cad = Path(root) / 'cad'; errors = []
    def req(condition,message):
        if not condition: errors.append(message)
    model = cad / 'vintrox.FCStd'; step = cad / 'vintrox.step'; mh = digest(model); sh = digest(step)
    pkg = cad / 'comparison'
    manifest = read(cad / 'concept-manifest.json'); rb = read(cad / 'readback-verification.json'); colors = read(pkg / 'step-colors.json')
    req(manifest.get('status', '').startswith('candidate promoted'),
        'manifest is not a promoted formal appearance delivery')
    req(manifest['screen_panel_mm'] == [210, 160, 2]
        and manifest['active_area_mm'] == [200, 150],
        'measured display dimensions differ')
    req(bool(manifest.get('revision')), 'missing manifest revision'); req(manifest['fcstd_sha256']==mh and manifest['step_sha256']==sh,'manifest hashes differ'); req(rb['fcstd_sha256']==mh and rb['step_sha256']==sh,'readback hashes differ')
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
    render_dir = cad/'renders'
    preview = read(render_dir/'render-manifest.json')
    req(preview['fcstd_sha256'] == mh and preview['cad_geometry_features'] == rb['visible_objects'],
        'preview model binding differs')
    images = preview.get('images')
    single_hero = (isinstance(images, list) and len(images) == 1
                   and isinstance(images[0], dict) and images[0].get('view') == 'hero')
    req(single_hero, 'preview manifest must declare only the hero image in images')
    req('turntable' not in preview, 'preview manifest must not declare a turntable')
    retained_previews = [('orbit-board.png', preview.get('review_board'))]
    if single_hero:
        retained_previews.append(('hero.png', images[0]))
    for name, item in retained_previews:
        path = render_dir/name
        req(isinstance(item, dict) and item.get('path') == name
            and path.is_file() and digest(path) == item.get('sha256'),
            f'preview differs: {name}')
    reference_dir = Path(root)/'references/alexander-shevchuk-drone'
    video_hash = digest(reference_dir/'video-cam.mp4')
    reference_images = {path.relative_to(root).as_posix() for path in reference_dir.iterdir()
                        if path.suffix.lower() in {'.jpg', '.jpeg', '.png'}}
    excluded_supports = ['SupportShaft', 'SupportFoot', 'SupportSocket', 'CentralSupportSeat']
    used_images = set()
    scores={}
    for group,expected in (('video',10),('stills',7),('sheet',10)):
        rep=read(pkg/f'{group}-comparison/comparison-report.json'); vals=[x['silhouette_iou'] for x in rep['views']]; req(rep['fcstd_sha256']==mh,f'stale {group} comparison'); req(rep.get('reference_mask_threshold_rgb') == 10, f'{group} comparison uses an unapproved reference mask threshold'); req(len(vals)==expected,f'wrong {group} view count'); req(math.isclose(sum(vals)/len(vals),rep['mean_silhouette_iou'],abs_tol=1e-12),f'bad {group} mean'); scores[group]={'views':len(vals),'mean_silhouette_iou':sum(vals)/len(vals)}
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
        req((folder/'comparison-board.png').is_file(), f'{group} missing comparison board')
    req(used_images == reference_images, 'reference image coverage differs')
    orbit = pkg / 'dense-video-audit'
    expected_orbit_views = manifest.get('dense_video_views')
    if expected_orbit_views is not None:
        req(orbit.is_dir(), 'missing dense video audit')
    if orbit.is_dir():
        camera_path = orbit / 'cameras.json'
        render_path = orbit / 'render-manifest.json'
        cameras = read(camera_path)
        renders = read(render_path)
        report = read(orbit / 'comparison-report.json')
        req(report['fcstd_sha256'] == renders['fcstd_sha256'] == mh,
            'stale dense video comparison')
        req(report.get('reference_mask_threshold_rgb') == 10,
            'dense video comparison uses an unapproved reference mask threshold')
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
    if lip:
        annotations_path = pkg / 'side-ring-fit.json'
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
