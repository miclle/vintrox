"""Collect one verified FreeCAD run in a new directory, leaving the checkout intact."""
import FreeCAD as App

import argparse
import hashlib
import json
from pathlib import Path
import shutil
from statistics import mean
from zipfile import ZipFile

from PIL import Image, ImageDraw

from drone_nozzle_checks import compare_pods, preserved_mesh_digests
from export_candidate_drone_meshes import saved_colors

ROOT = Path(__file__).resolve().parents[1]
BASE = "4e9bba4b4a963f8a145e8e6688d718e727a4292c"
GROUPS = ("video", "stills", "sheet", "dense")


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


def copy(source, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    if digest(output) != digest(source):
        raise ValueError(f'Copy differs: {output}')


def nozzle_board(work, output):
    """Compare both complete saved models in the same light at the original pixel scale."""
    source = work/'closeup/boards'
    marks = read(ROOT/'cad/comparison/landmarks/nozzles.json')['views']
    camera = read(ROOT/'cad/comparison/stills-comparison/cameras.json')
    poses = {v['name']: v for v in camera['views']}
    for name in ('rear.png', 'lower.png', 'measurements.json'):
        copy(source/name, output/'after'/name)
    previous = work/'previous-nozzles'
    copy(previous/'render-manifest.json', output/'previous-render-manifest.json')
    old = read(output/'previous-render-manifest.json')
    new = read(source/'measurements.json')['render']
    before = read(ROOT/'cad/comparison/nozzles/before/measurements.json')
    if (old['fcstd_sha256'] != before['fcstd_sha256']
            or old['rendered_cad_objects'] != 658 or new['rendered_cad_objects'] != 660
            or sorted(old['excluded_cad_objects']) != sorted(new['excluded_cad_objects'])
            or any(old[k] != new[k] for k in ('camera_config_sha256', 'surface_pass', 'compute_device',
                                               'renderer_script_sha256', 'material_script_sha256',
                                               'added_artwork', 'mesh_validation_repairs'))):
        raise ValueError('The nozzle comparison requires identical lighting, camera and object coverage')
    board = Image.new('RGB', (2304, 1970), '#10161b')
    pen = ImageDraw.Draw(board)
    pen.text((32, 22), 'VINTROX    /    NOZZLE PROFILES', fill='white', font_size=32)
    pen.text((2272, 29), '1 : 1 CROPS    /    FIXED CAMERAS    /    MATCHED CAD LIGHTING',
             anchor='rt', fill='#b8c8d2', font_size=20)
    for column, view in enumerate(('still-04', 'still-05')):
        left = 32+1136*column
        side = 'RIGHT' if column == 0 else 'LEFT'
        pen.text((left, 90), view.upper()+'     /     REAR', fill='#84d8cb', font_size=22)
        pen.text((left+676, 90), side+' POD', fill='#84d8cb', font_size=22)
        pose = poses[view]
        paths = [(ROOT/pose['source_image'], pose['source_sha256'])]
        for folder, manifest in ((previous, old), (work/'closeup/img', new)):
            entry, = [r for r in manifest['images'] if r['view'] == view]
            paths.append((folder/(view+'.png'), entry['sha256']))
        for row, title in enumerate(('REFERENCE', 'PREVIOUS CAD', 'REBUILT CAD')):
            path, expected = paths[row]
            if digest(path) != expected:
                raise ValueError('Changed image: '+str(path))
            y = 132+row*608
            pen.line((left, y-7, left+1096, y-7), fill='#485461')
            pen.text((left, y), title, fill='white', font_size=20)
            with Image.open(path) as im:
                if list(im.size) != [2*n for n in pose['resolution']] or (row and im.mode != 'RGBA'):
                    raise ValueError('Wrong frame size or missing CAD alpha')
                for part, x in (('rear', left), ('lower', left+676)):
                    crop = im.crop(marks[view][part]['box'])
                    if row:
                        rgb = Image.new('RGB', crop.size)
                        rgb.paste(crop, mask=crop.getchannel('A'))
                        crop = rgb
                    board.paste(crop, (x, y+31+(560-crop.height)//2))
    board.save(output/'comparison.png')


def saved_features(model, readback):
    """Recover native feature records and check both small outlets in the saved document."""
    with ZipFile(model) as archive:
        colors = saved_colors(archive)
    doc = App.openDocument(str(model.resolve()))
    features = []
    try:
        for obj in doc.Objects:
            if not hasattr(obj, 'Shape') or obj.Shape.isNull():
                continue
            shape = obj.Shape
            item = dict(name=obj.Name, label=obj.Label, solids=len(shape.Solids),
                        valid=shape.isValid(), visible=obj.Name in colors)
            if item['visible']:
                item['rgb8'] = [round(c*255) for c in colors[obj.Name]]
            features.append(item)
        checks = {}
        if 'nozzles' in readback['interfaces']:
            checks['lower_pod_mirror'] = compare_pods(doc, colors)
    finally:
        App.closeDocument(doc.Name)
    if (sum(r['solids'] for r in features if r['visible']) != readback['visible_solids']
            or len(colors) != readback['visible_objects'] or not all(r['valid'] for r in features)
            or digest(model) != readback['fcstd_sha256']):
        raise ValueError('Native feature table disagrees with solid verification')
    return features, checks


def orbit_progress(rows):
    """Keep per-frame improvements, setbacks and all three sources of lost IoU."""
    base = read(ROOT/'cad/comparison/baseline/orbit-diagnostics.json')['orbit']
    if [r['frame'] for r in rows] != [r['frame'] for r in base]:
        raise ValueError('Orbit frames differ from the original')
    deltas = {r['frame']: r['iou']-b['iou'] for r, b in zip(rows, base, strict=True)}
    levels = [dict(threshold=level, frames=sum(r['iou'] >= level for r in rows),
                   mean_reached=mean(r['iou'] for r in rows) >= level)
              for level in (.92, .93, .94, .95)]
    return dict(baseline_mean=mean(b['iou'] for b in base), mean_delta=mean(deltas.values()),
                improved=sum(d > 0 for d in deltas.values()), unchanged=sum(d == 0 for d in deltas.values()),
                regressions=[dict(frame=k, delta=v) for k, v in deltas.items() if v < 0],
                milestones=levels,
                mean_other_cad_only=mean((r['cad_only_px']-r['cad_only_in_enclosed_dark_regions_px'])
                                         /r['union_px'] for r in rows),
                mean_reference_only=mean(r['reference_only_px']/r['union_px'] for r in rows))


def audit_summary(orbit, details, main, loops, lip, rb):
    """Keep the 60-frame mean separate from the overlapping set of 87 views."""
    rows = orbit['orbit']
    groups = orbit['groups']
    view_summary = {('dense_video' if name == 'dense' else name):
                    dict(count=value['views'], mean_iou=value['mean_iou'])
                    for name, value in groups.items()}
    return dict(
        fcstd_sha256=rb['fcstd_sha256'], step_sha256=rb['step_sha256'],
        reference_mask_threshold_rgb=10, views=view_summary,
        registration="Fixed cameras with no image warp, per-part registration or silhouette retouch",
        excluded_prefixes=orbit['excluded_supports'],
        formal_87_weighted_mean_iou=orbit['weighted_87_mean_iou'],
        video_orbit_mean_iou=groups['dense']['mean_iou'],
        progress=orbit_progress(rows),
        orbit_goal=.95, orbit_goal_met=groups['dense']['mean_iou'] >= .95,
        views_at_95_percent=sum(row['iou'] >= .95 for row in rows),
        worst_frame=min(rows, key=lambda row: row['iou'])['frame'],
        cad_only_px=sum(row['cad_only_px'] for row in rows),
        reference_only_px=sum(row['reference_only_px'] for row in rows),
        inside_dark_regions_px=sum(row['cad_only_in_enclosed_dark_regions_px'] for row in rows),
        mean_dark_fraction_of_union=mean(row['cad_only_in_enclosed_dark_regions_px']/row['union_px']
                                         for row in rows),
        component_contours=main['summary'], supplementary_traces=details['summary'],
        loop_max_fraction=max(r['measurements'][-1]['max_fraction_projected_screen_width']
                              for r in loops['views']),
        lip_max_fraction=max(r['objects']['SpeakerOuterLip'+r['side']]['max_screen_fraction']
                             for r in lip['views']),
        limitations=["The 10 video frames are repeated within the 60-view orbit.",
                     "Dark areas can include holes and shadows. All are scored.",
                     "The flat measured panel is retained. The external cover is a styling assumption.",
                     "This is a visual study only. No physical or manufacturing acceptance."])


def collect(work, iteration, output):
    review, finished = work/'review', work/'finished'
    pkg = output/'comparison'
    native = work/'capture/native-display'
    model = work/'model/candidate.FCStd'
    step = work/'export/candidate.step'
    name = iteration.name
    archive = read(iteration/'audit.json')
    build = read(work/'model/build.json')
    rb = read(work/'readback-verification.json')
    if (archive['build'] != build or archive['saved_readback'] != rb
            or archive['step_colors'] != read(work/'export/step-colors.json')
            or digest(model) != build['fcstd_sha256'] or digest(step) != rb['step_sha256']
            or digest(iteration/'parameters.json') != build['recipe_sha256']
            or not all(rb[k] for k in ('all_shapes_valid', 'all_shapes_closed', 'step_valid', 'step_closed'))
            or rb['interfaces']['opened'] or rb['new_advanced_check_failures']
            or rb['unexpected_shape_changes'] or rb['changed_labels']):
        raise ValueError("Run is inconsistent with the chosen archive or failed readback")
    output.mkdir(parents=True, exist_ok=False)
    copy(model, output/'vintrox.FCStd')
    copy(step, output/'vintrox.step')
    copy(work/'readback-verification.json', output/'readback-verification.json')
    for file in ('step-colors.json', 'step-isometric.png'):
        copy(work/'export'/file, pkg/file)
    for file in ('hero.png', 'orbit-board.png', 'render-manifest.json'):
        copy(finished/'renders'/file, output/'renders'/file)
    native_record, = read(native/'native-display-verification.json')['models']
    for file in ['native-display-verification.json']+[img['path'] for img in native_record['views']]:
        copy(native/file, pkg/'native-display'/file)
    for file in ('orbit-diagnostics.json', 'current-component-contours.json', 'visible-loop-edges.json',
                 'visible-details.json', 'detail-board.png'):
        copy(review/file, pkg/file)
    for file in ('shell-boundaries.png', 'shell-boundaries.json'):
        copy(finished/file, pkg/file)
    stable = {}
    if build.get('nested_nozzles'):
        stable.update(preserved_mesh_digests(review/'meshes.json'))
        nozzle_board(work, pkg/'nozzles')
    copy(review/'visible-lip.json', pkg/'side-lip/visible-lip.json')
    orbit = read(pkg/'orbit-diagnostics.json')
    summary = audit_summary(orbit, read(pkg/'visible-details.json'),
                            read(pkg/'current-component-contours.json'), read(pkg/'visible-loop-edges.json'),
                            read(pkg/'side-lip/visible-lip.json'), rb)
    write(pkg/'formal-87-audit.json', summary)
    for group in (*GROUPS, 'studio'):
        src = finished if group == 'studio' else review
        out = pkg/('dense-video-audit' if group == 'dense' else group+'-comparison')
        source = src/(group+'-comparison')
        copy(source/'comparison-report.json', out/'comparison-report.json')
        copy(src/(group+'-renders')/'render-manifest.json', out/'render-manifest.json')
        if group == 'dense':
            board = orbit['groups'][group]['worst']+'-comparison.png'
        else:
            board = 'comparison-board.png'
        copy(source/board, out/board)
    files = ('export_candidate_drone_meshes.py', 'refine_drone.FCMacro', 'drone_fairings.py',
             'drone_nozzles.py', 'drone_nozzle_checks.py', 'compare_drone_nozzles.py',
             'collect_drone_delivery.py',
             'drone_front.py', 'check_drone_solids.py', 'export_drone_colored_step.FCMacro',
             'verify_drone_native_display.FCMacro', 'drone_camera_projection.py',
             'render_drone_object_ids.py', 'measure_drone_visible_lip.py',
             'recompute_drone_component_contours.py', 'measure_drone_details.py',
             'audit_drone_silhouettes.py', 'render_drone_concept.py', 'drone_materials.py',
             'compare_drone_reference.py', 'explain_drone_differences.py')
    write(pkg/'mesh-archive.json',
          dict(method="rebuild-from-saved-fcstd", fcstd_sha256=digest(model),
               visible_features=rb['visible_objects'], mesh_sha256=digest(review/'meshes.json'),
               color_triples=rb['palette']['distinct_rgb'], deflection_mm=.12,
               exporter="tools/export_candidate_drone_meshes.py", **stable,
               tool_sha256={n: digest(ROOT/'tools'/n) for n in files},
               id_manifests={g: digest(review/(g+'-ids/object-id-manifest.json'))
                             for g in ('video', 'stills', 'lip')}))
    table, checks = saved_features(output/'vintrox.FCStd', rb)
    bounds = [round(v-u, 8) for u, v in zip(rb['bbox_min_mm'], rb['bbox_max_mm'])]
    manifest = dict(
        revision=name, status='candidate promoted after fixed-camera screening',
        baseline_revision=BASE, baseline_fcstd_sha256=build['baseline_fcstd_sha256'],
        recipe='comparison/iterations/'+name+'/parameters.json', recipe_sha256=build['recipe_sha256'],
        audit_sha256=digest(iteration/'audit.json'), freecad_version=build['freecad_version'],
        fcstd_sha256=digest(model), step_sha256=digest(step),
        visible_features=rb['visible_objects'], step_solids=rb['step_solids'],
        color_resources=len(table), screen_panel_mm=[210, 160, 2], active_area_mm=[200, 150],
        supports=4, restored_reference_modules=['single-side utility barrel', 'screen-side controls', 'grilles'],
        change=dict(objects=build['changed'], added=build['added']),
        registration=summary['registration'], physical_validation=False,
        limitations=summary['limitations']+["Occluded internal details cannot be recovered from the images."],
        features=table, **checks, bbox_mm=bounds, bbox_min_mm=rb['bbox_min_mm'], bbox_max_mm=rb['bbox_max_mm'],
        bounds_basis='optimal bounds of visible saved BReps', tree_structure='flat', group_count=0,
        nozzle_petals=12, lower_pod_petals_per_side=14, dense_video_views=60,
        side_lip_contour_report='side-lip/visible-lip.json', reference_mask_threshold_rgb=10,
        formal_87_weighted_iou=orbit['weighted_87_mean_iou'],
        dense_video_mean_iou=summary['video_orbit_mean_iou'],
        evidence_sha256={p.relative_to(output).as_posix(): digest(p) for p in sorted(output.rglob('*'))
                         if p.is_file() and p.suffix in ('.png', '.json')})
    write(output/'concept-manifest.json', manifest)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('work', 'iteration', 'new_output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    collect(args.work, args.iteration, args.new_output)
