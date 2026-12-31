"""Check a published CAD package without starting a GUI or writing to it.

The result describes evidence integrity. The two visual goals are reported
independently, including missed observations.
"""
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import mean
import struct
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

if __package__:
    from .drone_nozzle_checks import COWLS_UNCHANGED, LIMIT, PRESERVED_MESH, nozzle_counts, refitted, seats
else:
    from drone_nozzle_checks import COWLS_UNCHANGED, LIMIT, PRESERVED_MESH, nozzle_counts, refitted, seats


BASE = "fea5d5f4fbd977d995bacf46c6e6f8ee66e2e5de90e90c49db32586b0c430dde"
FLUSH_FINISH = "32a46fce292b0d19ae75b736c24e1d923fa073f0c24612b14637a997cf1ab2c4"
FLUSH_IDS = "e927e6bf36c2375f6e816c738a811c97e2963c6cc578fcc36d71397062a8310c"
# The previous feature table plus two one-solid plates in the original clamp colour.
ARCHIVED_NOZZLE_SCRIPT = "479adde79f3a2b2c8d00c9b8c51959b366026e50da009fd45df02028156d7214"
FEATURES = "6702d46e4769519ca0e773303760a68c966b9a856c8c5e267ef21685abb0dbee"
HOUSING_MARKS = "df208591b5d55fd4cf16d775c32739ff0f201a3988b47ad01d78c098c8dd0f7f"
MASKS = "ab5a80b0ade2c088c2135d97baf375f3f4b44e8bce3938f61a455ca97aa401db"
PINS = {
    "baseline/orbit-diagnostics.json": "dc8e813be9741ed393d11abba9c5b0a4695abcefedc115cffcf9df32355e4754",
    "landmarks/loops.json": "6e94954f6eadd60276b2ddce38b03ef15bc86fa8b37d19a448cfac0666d3e981",
    "landmarks/details.json": "cf222dab967061d5f83b72a359d0a873b6090fbb36646d3e1b8a53f66b232f7c",
    "landmarks/components.json": "db5de86b6eec79b83a30b706f646d915cc6144eb3c5f2a5b72ccb8f6670408c2",
    "landmarks/nozzles.json": "9c0530339af827c52cbfca04f37d29f229f160fce2c994984c39c8e1ae774be6",
    "nozzles/before/measurements.json": "0db2f6c3600753c5573f785bfef378987cc98c756f02a5d446d59b5637320db5",
    "nozzles/screening.json": "365e45dc097120bcd2289d002ae9c500823e06d6af83d39631dfb48289c12938",
    "side-ring-fit.json": "0a08b231da85b7508fa38800766a92b8b51dc418c114da6874ac2c32167cfb60",
}
SUPPORTS = ["SupportShaft", "SupportFoot", "SupportSocket", "CentralSupportSeat"]
TRIALS = ("fittings", "seat", "pods", "rim", "trim", "loops", "panel", "hubs", "tactile",
          "switch", "saddles", "keys", "flush", "nozzles", "cowls", "sleeves")
REPLAY_REPORTS = [
    'concept-manifest.json', 'readback-verification.json', 'comparison/step-colors.json',
    'comparison/formal-87-audit.json', 'comparison/orbit-diagnostics.json',
    'comparison/native-display/native-display-verification.json',
    'comparison/current-component-contours.json', 'comparison/side-lip/visible-lip.json',
    'comparison/visible-loop-edges.json', 'comparison/visible-details.json',
    'comparison/nozzles/after/measurements.json',
] + ['comparison/'+name+'/comparison-report.json' for name in
     ('video-comparison', 'stills-comparison', 'sheet-comparison', 'dense-video-audit')]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(x, y):
    return math.isclose(x, y, rel_tol=0, abs_tol=1e-12)


def native_colors(path):
    """Recover the actual visible RGB triples from the FreeCAD archive."""
    result = {}
    with ZipFile(path) as z:
        gui = ElementTree.fromstring(z.read('GuiDocument.xml'))
        tree = ElementTree.fromstring(z.read('Document.xml'))
        labels = {o.get('name'): o.find('./Properties/Property[@name="Label"]/String').get('value')
                  for o in tree.findall('./ObjectData/Object')}
        for provider in gui.findall('.//ViewProvider'):
            props = provider.find('./Properties')
            if props.find('./Property[@name="Visibility"]/Bool[@value="true"]') is None:
                continue
            name = provider.attrib['name']
            material = props.find('./Property[@name="ShapeAppearance"]/MaterialList')
            payload = z.read(material.attrib['file'])
            require(material.get('version') == '3' and len(payload) == 40
                    and struct.unpack_from('<I', payload)[0] == 1, f"Unexpected material on {name}")
            rgba = struct.unpack_from('<I', payload, 8)[0]
            result[name] = [(rgba >> shift) & 255 for shift in (24, 16, 8)]
    return result, labels


def check_detail_seats(contacts, visible):
    """Verify the reports cover both clamp seats and every new control and shoulder joint."""
    pairs = {
        ('UtilityCapLeft', 'UtilityFrontLensLeft'), ('UtilityCapLeft', 'UtilityIndicatorLeft'),
        ('UtilityControlInsetLeft', 'UtilityBarrelLeft'), ('UtilityControlInsetLeft', 'UtilitySwitchLeft'),
        ('UtilityControlLeft', 'UtilityBarrelLeft'), ('UtilityControlLeft', 'UtilityCollarLeft1'),
        ('UtilityControlLeft', 'UtilityControlInsetLeft'), ('UtilitySwitchLeft', 'UtilitySwitchIndexLeft'),
        ('UtilitySwitchPlateLeft', 'UtilityBarrelLeft'), ('UtilitySwitchRedLeft', 'UtilityBarrelLeft'),
        ('CheekDialLeft', 'CheekButtonLeft'), ('CheekDialRight', 'CheekKnobRight'),
        ('CheekKnobRight', 'CheekKnobIndicatorRight'),
    }
    for i in range(4):
        pairs.add(('CheekDialLeft', 'CheekArrowLeft'+str(i)))
        for stem in ('UtilityCapRibLeft', 'UtilityLEDLeft'):
            pairs.add(('UtilityCapLeft', stem+str(i)))
    for side, clamp in [('Left', 'LowerPodClamp_1'), ('Right', 'LowerPodClamp_001')]:
        body, backing = 'FrontCheek'+side, 'VentBacking'+side
        pairs.update([(body, backing), (body, 'CheekDial'+side)])
        for i in range(10):
            rib = 'CheekVentRib'+side+str(i)
            pairs.update([(body, rib), (backing, rib)])
            if i:
                pairs.add(('CheekVentRib'+side+str(i-1), rib))
        for seat in ('SideFrontSpineLiner'+side, clamp):
            pairs.add(('SideFrontSpine'+side, seat))
        for i in range(4):
            stripe = 'HoodMark_1_'+(str(i) if side == 'Left' else f'{i+1:03d}')
            pairs.update([(stripe, 'HoodShoulderCrown'+side), (stripe, 'ProjectingBrow')])
    rows = contacts['details']
    require(len(rows) == len(pairs) and {tuple(row['pair']) for row in rows} == pairs
            and all(a in visible and b in visible for a, b in pairs), 'Missing or duplicate detail contact')
    require(all(0 <= r['gap_mm'] <= 1e-5 and abs(r['common_mm3']) <= 1e-5 for r in rows),
            'Gap or overlap at detail contact')
    clearance = contacts['grille_clearance']
    checks = {tuple(r['pair']): r for r in clearance}
    require(len(clearance) == len(checks) == 12, 'Incomplete side panel check')
    for side in ('Left', 'Right'):
        body = 'FrontCheek'+side
        for name in ('VentBacking'+side, 'CheekDial'+side, 'BezelLip',
                     'ScreenBezel', 'BrowUnderside', 'ProjectingBrow'):
            row = checks[body, name]
            require(0 <= row['common_mm3'] <= row['before_common_mm3']+.001,
                    'Increased side panel overlap')
            if name == 'BezelLip':
                require(row['gap_mm'] > 1e-5 and row['common_mm3'] == 0, 'Bezel lip contact')
            if (body, name) in pairs:
                sample, = [r for r in rows if tuple(r['pair']) == (body, name)]
                require(all(same(sample[k], row[k]) for k in ('common_mm3', 'gap_mm')),
                        'Side panel and contact checks disagree')


def check_nozzle_seats(contacts, visible, changed):
    """Check each leaf separately, including the inner solid of every pair."""
    expected = nozzle_counts(r['name'] for r in visible)
    require(expected.keys() <= set(changed) and all(r['solids'] == expected[r['name']]
            for r in visible if r['name'] in expected), 'Wrong nozzle topology')
    report = contacts['nozzles']
    faces = report['seats_child_index_parent_gap_mm_area_mm2']
    require(report['objects'] == len(expected) == 235 and report['solids'] == sum(expected.values()) == 275
            and report['dual_leaf_pairs'] == 40 and report['seated_solids'] == 274
            and report['checked_joints'] == len(faces) == 286 and report['exact_intersections'] == 2726
            and [tuple(r[:3]) for r in faces] == list(seats(expected))
            and all(0 <= gap <= LIMIT and area > LIMIT for _, _, _, gap, area in faces)
            and max(r[3] for r in faces) == report['max_gap_mm']
            and min(r[4] for r in faces) == report['min_contact_area_mm2'], 'Invalid nozzle seating faces')
    retained = report['retained_root_intersections']
    allowed = {'BassNozzleRearCollar', 'BassWarningPlaque', 'BassWarningTriangle', 'MainEnclosureShell',
               'RearLowerSlope', 'RearRailCarrier', 'RearRecessLiner', 'RearServicePanel', 'RearStructuralFrame'}
    allowed.update(f'BassNeckFastener{i}' for i in range(8))
    allowed.update(f'NozzleRootClamp{i}' for i in range(6))
    replaced = [tuple(sorted(r['pair'])) for r in contacts['replaced_contacts']]
    require(len(replaced) == len(set(replaced)) == 373
            and len(retained) == len(allowed) and {r['other'] for r in retained} == allowed
            and all(LIMIT < row['after_mm3'] <= row['before_mm3']*1.001 for row in retained)
            and all(refitted(*row['pair'], expected) and row['gap_mm'] > LIMIT
                    for row in contacts['replaced_contacts']), 'Invalid prior nozzle contacts')
    gaps = report['barrel_gaps_mm']
    require(gaps.keys() == {'UtilityCapLeft', 'UtilityCapRibLeft3', 'UtilityCollarLeft0'}
            and min(*gaps.values(), report['cone_to_woofer_mm']) > LIMIT, 'No nozzle clearance')


def check_pod_mirror(report, visible):
    expected = {(k, i) for k, n in nozzle_counts(r['name'] for r in visible).items()
                if k.startswith('LowerPod') for i in range(n)}
    pairs = report['pairs']
    bodies = {tuple(row[side]) for row in pairs for side in ('left', 'right')}
    require(report['plane'] == 'X=0' and bodies == expected
            and report['directed_cuts_without_solids'] == 2*len(pairs) == len(bodies) == 148,
            'Incomplete pod mirror comparison')
    for row in pairs:
        family = row['left'][0].split('_')[0]
        # The shells have separate trimmed surfaces. Keep their integration deltas visible.
        shell = family == 'LowerPod'
        require(row['right'][0].split('_')[0] == family
                and 0 <= row['centre_delta_mm'] <= (.001 if shell else LIMIT)
                and 0 <= row['relative_volume_delta'] <= (.0002 if shell else 1e-8)
                and 0 <= row['relative_area_delta'] <= (LIMIT if shell else 1e-8),
                'Inconsistent mirrored pod pair')


def check_solids(cad, info, mesh, rb, colors, archive):
    model, step = cad/'vintrox.FCStd', cad/'vintrox.step'
    mh, sh = digest(model), digest(step)
    for obj in (info, rb, colors):
        require(obj['fcstd_sha256'] == mh and obj['step_sha256'] == sh, 'CAD pair hash mismatch')
    require(info['status'].startswith('candidate promoted') and not info['physical_validation'],
            'Expected an appearance study')
    require(info['screen_panel_mm'] == [210, 160, 2] and info['active_area_mm'] == [200, 150]
            and rb['panel_bounds_mm'] == [-105, -1, 70, 105, 1, 230]
            and rb['active_area_bounds_mm'] == [-100, -9, 75, 100, -8.2, 225],
            'Measured screen or active area changed')
    require(info['baseline_fcstd_sha256'] == rb['baseline_fcstd_sha256'] == BASE,
            'Wrong source model')
    require(all(rb[key] for key in ('all_shapes_closed', 'all_shapes_valid', 'step_valid', 'step_closed'))
            and not any(rb[key] for key in ('invalid_objects', 'open_objects', 'unexpected_shape_changes',
                                            'changed_labels', 'new_advanced_check_failures')),
            'Failed CAD readback')
    require(rb['relative_volume_error'] < .001 and rb['bbox_delta_mm'] < .01
            and same(rb['relative_volume_error'], abs(rb['step_volume_mm3']-rb['visible_volume_mm3'])
                     / rb['visible_volume_mm3']), 'STEP geometric discrepancy')
    require(all(info[k] == rb[k] for k in ('bbox_min_mm', 'bbox_max_mm'))
            and info['bbox_mm'] == [round(b-a, 8) for a, b in zip(rb['bbox_min_mm'], rb['bbox_max_mm'])],
            'Stale model bounds')
    contacts = rb['interfaces']
    require(not contacts['opened'] and contacts['original_contacts'] == 831
            and contacts['max_gap_mm'] <= 1e-5 and len(contacts['added_contact_gaps_mm']) == 7
            and max(contacts['added_contact_gaps_mm']) <= 1e-5, 'Contacts opened')
    hub_pairs = {('SpeakerHubNeck'+side, 'Speaker'+part+side)
                 for side in ('Left', 'Right') for part in ('Centre', 'VisualCone')}
    seats = contacts['hub_seats']
    require({tuple(r['pair']) for r in seats} == hub_pairs and len(seats) == 4
            and all(r['gap_mm'] <= 1e-5 and abs(r['common_mm3']) <= 1e-5
                    and r['before_common_mm3'] > 0 for r in seats), 'Speaker seat discrepancy')
    saved, labels = native_colors(model)
    check_detail_seats(contacts, saved)
    table = info['features']
    visible = [r for r in table if r['visible']]
    require(len(labels) == rb['saved_objects'] and len(table) == info['color_resources']
            and len({r['name'] for r in table}) == len(table)
            and all(r['valid'] and r['solids'] > 0 and labels[r['name']] == r['label'] for r in table),
            'Saved labels or feature records differ')
    require({r['name'] for r in table if not r['visible']} == {'WooferEnvelope_D88_Depth40', 'CDInsertionStudy_D120'},
            'Unexpected hidden features')
    require(len(saved) == len(visible) == info['visible_features'] == rb['visible_objects']
            == mesh['visible_features'] and saved == {r['name']: r['rgb8'] for r in visible},
            'Native RGB or visibility differs')
    require(len({labels[k] for k in saved}) == len(saved)
            and all(re.search('[一-鿿]', labels[k]) and not re.search('[?�]', labels[k]) for k in saved),
            'Visible Chinese labels missing, duplicated or corrupted')
    supports = sorted(k for k in saved if k.startswith(tuple(SUPPORTS)))
    expected = ['CentralSupportSeat']+[prefix+end+side for prefix in SUPPORTS[:3]
                                      for end in ('Front', 'Rear') for side in ('Left', 'Right')]
    require(supports == sorted(expected) and info['supports'] == 4, 'Four complete supports required')
    required = {'UtilityBarrelLeft', 'UtilitySwitchPlateLeft', 'UtilitySwitchTextLeft',
                'ScreenPanel210x160x2', 'ActiveArea200x150', 'ScreenCurvedCover',
                'Antenna', 'UnderbodyLoop0', 'UnderbodyLoop1', 'CheekButtonLeft', 'CheekKnobRight'}
    for side in ('Left', 'Right'):
        required.update({'CheekDial'+side, 'CheekPerforatedPanel'+side, 'VentBacking'+side})
        required.update(f'CheekVentRib{side}{i}' for i in range(10))
    require(required <= saved.keys() and sum(k.startswith("UtilityBarrel") for k in saved) == 1,
            'Missing or duplicated controls, grille, screen, barrel or antenna')
    require(not set(info['change']['objects']) & set(supports+['ScreenPanel210x160x2', 'ActiveArea200x150',
                                                               'ScreenCurvedCover']),
            'Edits to preserved geometry')
    count = sum(r['solids'] for r in visible)
    check_nozzle_seats(contacts, visible, info['change']['objects'])
    check_pod_mirror(info['lower_pod_mirror'], visible)
    features = json.dumps(sorted(table, key=lambda r: r['name']), sort_keys=True)
    require(archive['build']['nested_nozzles'] and len(visible) == 673 and mesh['non_nozzle_mesh_sha256'] == PRESERVED_MESH
            and mesh['preserved_cowls_mesh_sha256'] == COWLS_UNCHANGED
            and hashlib.sha256(features.encode()).hexdigest() == FEATURES, 'Unexpected feature table')
    require(count == info['step_solids'] == rb['visible_solids'] == rb['step_solids']
            == colors['checked_solids'] == colors['expected_solids']
            and count == 878 and colors['checked_faces'] == 12917
            and not colors['unmatched_solids'] and colors['max_center_delta_mm'] <= .02,
            'STEP solid count, colours or centroid verification differs')
    step_bytes = step.read_bytes()
    for key, expected_count in ((b'STYLED_ITEM', count), (b'MANIFOLD_SOLID_BREP', count),
                                (b'ADVANCED_FACE', colors['checked_faces'])):
        require(len(re.findall(rb'^#\d+\s*=\s*'+key+rb'\s*\(', step_bytes, re.M)) == expected_count,
                f'Wrong STEP count for {key!r}')
    require(re.search(rb'^#\d+\s*=\s*COLOUR_RGB\s*\(', step_bytes, re.M)
            and colors['screenshot_sha256'] == digest(cad/'comparison/step-isometric.png'),
            'Missing STEP styles or import preview')
    palette = len({tuple(c) for c in saved.values()})
    require(palette == mesh['color_triples'] == colors['distinct_diffuse_rgb'] == 74
            and rb['palette'] == dict(baseline_matched=667, current_features=len(saved),
                                      distinct_rgb=palette, changed_native_rgb=[]), 'Palette changed')
    require(archive['saved_readback'] == rb and archive['step_colors'] == colors
            and archive['build']['fitted_clamps'] and archive['build']['fitted_controls']
            and archive['build']['full_side_rims']
            and archive['build']['fcstd_sha256'] == mh and archive['build']['recessed_hubs']
            and archive['build']['changed'] == info['change']['objects']
            and len(set(info['change']['objects'])) == rb['changed_objects']
            and archive['build']['added'] == info['change']['added'], 'Selected trial differs')
    return supports


def check_display(cad, mesh, info):
    folder = cad/'comparison/native-display'
    audit = read(folder/'native-display-verification.json')
    native, = audit['models']
    count = info['visible_features']
    tools = mesh['tool_sha256']
    require(native['model'] == 'vintrox.FCStd' and audit['macro_sha256'] == tools['verify_drone_native_display.FCMacro']
            and native['fcstd_sha256'] == native['mesh_fcstd_sha256'] == info['fcstd_sha256']
            and native['native_visibility_equals_mesh'] and native['file_unchanged_after_native_close']
            and native['unique_chinese_labels'] == native['visible_objects'] == count
            and native['native_color_triples'] == native['mesh_color_triples'] == mesh['color_triples']
            and native['max_native_vs_mesh_channel_difference'] < .5/255+1e-6
            and native['palette_contract_sha256'] == mesh['mesh_sha256'], 'Native display mismatch')
    require({r['view'] for r in native['views']} ==
            {'front', 'rear', 'left', 'right', 'isometric', 'rear-left', 'rear-right'}
            and all(digest(folder/r['path']) == r['sha256'] for r in native['views']),
            'Incomplete native captures')
    renders = cad/'renders'
    preview = read(renders/'render-manifest.json')
    hero, = preview['images']
    board = preview['review_board']
    require(preview['fcstd_sha256'] == info['fcstd_sha256'] and preview['surface_pass'] == 'studio'
            and preview['renderer_script_sha256'] == tools['render_drone_concept.py']
            and preview['material_script_sha256'] == tools['drone_materials.py']
            and preview['rendered_cad_objects'] == preview['cad_geometry_features'] == count
            and not any(preview[k] for k in ('added_artwork', 'excluded_cad_objects', 'mesh_validation_repairs'))
            and 'turntable' not in preview and hero['view'] == 'hero'
            and board['azimuth_degrees'] == [(-121+45*i)%360 for i in range(8)]
            and board['min_cad_margin_fraction'] >= .04999, 'Stale or incomplete studio presentation')
    for record, name in [(hero, 'hero.png'), (board, 'orbit-board.png')]:
        require(record['path'] == name and digest(renders/name) == record['sha256'], 'Stale '+name)


def check_trials(pkg, info, original):
    start = pkg/'baseline'
    index = read(start/'board.json')
    require(index['fcstd_sha256'] == original['fcstd_sha256'] == BASE
            and [r['frame'] for r in index['frames']] == [0, 30, 60, 90, 120, 150, 160, 180, 210, 270]
            and all(r['iou'] == original['orbit'][r['frame']//5]['iou'] for r in index['frames'])
            and index['board_sha256'] == digest(start/'comparison.png')
            and read(start/'visible-details.json')['board_sha256'] == digest(start/'detail-board.png'),
            'Baseline board mismatch')
    for name in TRIALS:
        folder = pkg/'iterations'/name
        audit = read(folder/'audit.json')
        build = audit['build']
        require(build['baseline_fcstd_sha256'] == BASE and build['recipe_sha256'] == digest(folder/'parameters.json')
                and audit['board_sha256'] == digest(folder/'comparison.png')
                and audit['step_colors']['fcstd_sha256'] == audit['saved_readback']['fcstd_sha256']
                == build['fcstd_sha256'] and audit['saved_readback']['step_sha256'] == audit['step_colors']['step_sha256']
                and audit['marks_sha256'] == PINS['landmarks/details.json'], f'Invalid trial binding: {name}')
        groups = audit['fixed_camera_groups']
        require(all(groups[g]['camera_sha256'] == row['camera_sha256'] and groups[g]['views'] == row['views']
                    for g, row in original['groups'].items()), 'Trial camera mismatch: '+name)
        require([r[0] for r in audit['orbit']] == list(range(0, 300, 5))
                and same(mean(r[1] for r in audit['orbit']), groups['dense']['mean_iou'])
                and same(sum(g['views']*g['mean_iou'] for g in groups.values())/87, audit['weighted_87'])
                and [r['frame'] for r in audit['frames']] == [r['frame'] for r in index['frames']]
                and all(r['iou'] == audit['orbit'][r['frame']//5][1] for r in audit['frames']),
                f'Invalid orbit: {name}')
    chosen = pkg/'iterations'/info['revision']
    require(info['revision'] in TRIALS and info['audit_sha256'] == digest(chosen/'audit.json')
            and info['recipe'] == 'comparison/iterations/'+info['revision']+'/parameters.json'
            and info['recipe_sha256'] == digest(chosen/'parameters.json'), 'Wrong selected trial')
    return read(chosen/'audit.json')


def check_comparisons(root, info, mesh, original, supports, chosen, summary):
    pkg = root/'cad/comparison'
    sources = root/'references/alexander-shevchuk-drone'
    video_sha = digest(sources/'video-cam.mp4')
    images = {p.relative_to(root).as_posix(): digest(p) for p in sources.iterdir()
              if p.suffix.lower() in ('.jpg', '.jpeg', '.png')}
    orbit = read(pkg/'orbit-diagnostics.json')
    tools = mesh['tool_sha256']
    require(orbit['fcstd_sha256'] == mesh['fcstd_sha256'] == summary['fcstd_sha256'] == info['fcstd_sha256']
            and summary['step_sha256'] == info['step_sha256']
            and orbit['mesh_sha256'] == mesh['mesh_sha256'] == chosen['mesh_sha256']
            and orbit['method'] == original['method'] and orbit['primary_group'] == 'dense'
            and orbit['reference_mask_threshold_rgb'] == summary['reference_mask_threshold_rgb']
            == info['reference_mask_threshold_rgb'] == 10
            and orbit['excluded_supports'] == summary['excluded_prefixes'] == SUPPORTS,
            'Inconsistent geometry or scoring protocol')
    used, groups, records, scores = set(), {}, {}, []
    for group, count in [('video', 10), ('stills', 7), ('sheet', 10), ('dense', 60), ('studio', 10)]:
        folder = pkg/('dense-video-audit' if group == 'dense' else group+'-comparison')
        studio = group == 'studio'
        camera = (pkg/'video-comparison' if studio else folder)/'cameras.json'
        poses = read(camera)
        report = read(folder/'comparison-report.json')
        render = read(folder/'render-manifest.json')
        pinned = original['groups']['video' if studio else group]['camera_sha256']
        require(digest(camera) == pinned == render['camera_config_sha256'] == report['camera_config_sha256']
                and poses['reference_video_sha256'] == report['reference_video_sha256'] == video_sha
                and report['render_manifest_sha256'] == digest(folder/'render-manifest.json')
                and report['fcstd_sha256'] == render['fcstd_sha256'] == info['fcstd_sha256']
                and render['renderer_script_sha256'] == tools['render_drone_concept.py']
                and report['comparison_script_sha256'] == tools['compare_drone_reference.py'],
                'Camera, source, script or model mismatch: '+group)
        require(render['surface_pass'] == ('studio' if studio else 'original')
                and (render.get('material_script_sha256') == tools['drone_materials.py']
                     if studio else render['compute_device'] == 'CPU')
                and report['excluded_from_cad'] == render['excluded_added_support_prefixes'] == SUPPORTS
                and sorted(render['excluded_cad_objects']) == supports
                and render['rendered_cad_objects'] == info['visible_features']-len(supports)
                and not render['added_artwork'] and not render['mesh_validation_repairs']
                and report['registration'] == 'camera projection only; no image warp, stretch or per-part alignment'
                and report['reference_mask_threshold_rgb'] == 10
                and report['mask_method'] == ('reference max(RGB)>10; one-pixel closing; '
                                               'fill holes smaller than 100 pixels; CAD alpha>127'),
                'Changed renderer, omissions or masks: '+group)
        rows = records[group] = report['views']
        require(len(rows) == len(poses['views']) == len(render['images']) == count, 'Missing views: '+group)
        for pose, row, image in zip(poses['views'], rows, render['images']):
            keys = ('source_frame', 'source_image', 'source_crop', 'matched_video_frame', 'time_seconds')
            require(row['view'] == pose['name'] == image['view']
                    and all(row.get(k) == pose.get(k) for k in keys), 'View alignment: '+group)
            if 'source_image' in pose:
                src = pose['source_image']
                require(images[src] == pose['source_sha256'], 'Reference changed: '+src)
                used.add(src)
            # The sum of both mask areas equals union plus intersection.
            areas = row['reference_foreground_px'], row['cad_foreground_px']
            iou = row['silhouette_iou']
            union = round(sum(areas)/(1+iou))
            require(0 < min(areas) <= max(areas) <= union and 0 <= iou <= 1
                    and same((sum(areas)-union)/union, iou), 'Inconsistent pixel counts: '+row['view'])
        values = [r['silhouette_iou'] for r in rows]
        require(same(mean(values), report['mean_silhouette_iou']), 'Wrong mean: '+group)
        worst = rows[values.index(min(values))]['view']
        board = worst+'-comparison.png' if group == 'dense' else 'comparison-board.png'
        require((folder/board).relative_to(root/'cad').as_posix() in info['evidence_sha256'],
                'Board not bound: '+group)
        if not studio:
            groups[group] = dict(camera_sha256=pinned, views=count, mean_iou=mean(values),
                                 min_iou=min(values), max_iou=max(values), worst=worst,
                                 views_at_95_percent=sum(s >= .95 for s in values))
            scores.extend(values)
    require(used == images.keys() and len(used) == 8, 'Incomplete source image coverage')
    require(groups == orbit['groups'] == chosen['fixed_camera_groups']
            and records['video'] == records['dense'][::6] and info['dense_video_views'] == 60,
            'Overlapping views or fixed-camera summaries differ')
    require(all(same(mean(scores), v) for v in (info['formal_87_weighted_iou'], chosen['weighted_87'],
                orbit['weighted_87_mean_iou'], summary['formal_87_weighted_mean_iou'])),
            'Weighted 87 mean differs')
    frames = orbit['orbit']
    require([[r['frame'], r['iou']] for r in frames] == chosen['orbit'], 'Dense archive differs')
    for row, frame in zip(records['dense'], frames, strict=True):
        u, c, r = frame['union_px'], frame['cad_only_px'], frame['reference_only_px']
        require(row['source_frame'] == frame['frame'] and row['reference_foreground_px'] == u-c
                and row['cad_foreground_px'] == u-r and 0 <= frame['cad_only_in_enclosed_dark_regions_px'] <= c
                and r >= 0 and row['silhouette_iou'] == frame['iou'] == (u-c-r)/u,
                'Broken orbit mask accounting at frame '+str(frame['frame']))
    dense = groups['dense']
    require(summary['video_orbit_mean_iou'] == info['dense_video_mean_iou'] == dense['mean_iou']
            and summary['orbit_goal'] == .95 and summary['orbit_goal_met'] is (dense['mean_iou'] >= .95)
            and summary['views_at_95_percent'] == dense['views_at_95_percent']
            and summary['worst_frame'] == min(frames, key=lambda f: f['iou'])['frame']
            and summary['cad_only_px'] == sum(f['cad_only_px'] for f in frames)
            and summary['reference_only_px'] == sum(f['reference_only_px'] for f in frames)
            and summary['inside_dark_regions_px'] == sum(f['cad_only_in_enclosed_dark_regions_px'] for f in frames)
            and same(summary['mean_dark_fraction_of_union'],
                     mean(f['cad_only_in_enclosed_dark_regions_px']/f['union_px'] for f in frames)),
            'Orbit diagnostics or goal differs')
    delta = [(r['frame'], r['iou']-b['iou']) for r, b in zip(frames, original['orbit'], strict=True)]
    progress = summary['progress']
    require(same(progress['baseline_mean'], original['groups']['dense']['mean_iou'])
            and same(progress['mean_delta'], dense['mean_iou']-progress['baseline_mean'])
            and progress['improved'] == sum(d > 0 for _, d in delta)
            and progress['unchanged'] == sum(d == 0 for _, d in delta)
            and progress['regressions'] == [dict(frame=f, delta=d) for f, d in delta if d < 0]
            and same(progress['mean_reference_only'], mean(r['reference_only_px']/r['union_px'] for r in frames))
            and same(dense['mean_iou']+summary['mean_dark_fraction_of_union']
                     +progress['mean_other_cad_only']+progress['mean_reference_only'], 1.0),
            'Orbit improvement or loss accounting differs')
    for item, level in zip(progress['milestones'], (.92, .93, .94, .95), strict=True):
        require(item['threshold'] == level and item['mean_reached'] is (dense['mean_iou'] >= level)
                and item['frames'] == sum(r['iou'] >= level for r in frames), 'Orbit milestone differs')
    expected = {('dense_video' if k == 'dense' else k): dict(count=g['views'], mean_iou=g['mean_iou'])
                for k, g in groups.items()}
    require(summary['views'] == expected, 'Inconsistent score summaries')
    return {k: dict(views=r['count'], mean_silhouette_iou=r['mean_iou']) for k, r in expected.items()}


def panel_span(pose, resolution):
    """Independently project the eight corners of the measured panel with camera roll."""
    eye = pose['eye_mm']
    delta = [a-b for a, b in zip(eye, pose['target_mm'])]
    x, y, z = [v/math.hypot(*delta) for v in delta]
    xy = math.hypot(x, y)
    roll = math.radians(pose.get('roll_degrees', 0))
    right = [a*math.cos(roll)+b*math.sin(roll)
             for a, b in zip((-y/xy, x/xy, 0), (-z*x/xy, -z*y/xy, xy))]
    focal = pose['lens_mm']*pose.get('resolution', resolution)[0]/pose['sensor_width_mm']
    pixels = []
    for u in (-105, 105):
        for v in (-1, 1):
            for h in (70, 230):
                dx, dy, dz = u-eye[0], v-eye[1], h-eye[2]
                pixels.append(focal*(dx*right[0]+dy*right[1]+dz*right[2])/(-dx*x-dy*y-dz*z))
    return max(pixels)-min(pixels)


def check_points(ref, nearest, distances, width, projected, fraction):
    require(len(ref) == len(nearest) == len(distances) > 0 and same(width, projected)
            and all(same(math.dist(p, q), d) for p, q, d in zip(ref, nearest, distances))
            and same(max(distances)/width, fraction), 'Incorrect point distances or projected panel width')


def nozzle_settings(pkg):
    """Restore the full pixel count without fitting any new camera parameters."""
    marks = read(pkg/'landmarks/nozzles.json')['views']
    camera = pkg/'stills-comparison/cameras.json'
    settings = read(camera)
    settings['views'] = [v for v in settings['views'] if v['name'] in marks]
    for pose in settings['views']:
        pose['resolution'] = [2*n for n in pose['resolution']]
    settings['resolution'] = settings['views'][0]['resolution']
    return settings, marks, hashlib.sha256(json.dumps(settings, indent=2).encode()).hexdigest()


def nozzle_results(settings, marks, views):
    """Recompute both assemblies' distances from the same marks and projected panel."""
    require(list(marks) == list(views), 'Missing nozzle views')
    total, maxima = 0, []
    for pose in settings['views']:
        view = pose['name']
        row = views[view]
        width = panel_span(pose, settings['resolution'])
        require(same(width, row['screen_width_px']), 'Wrong nozzle screen projection')
        for family in ('rear', 'lower'):
            annotation = marks[view][family]
            x, y, u, v = annotation['box']
            require(row[family].keys() == {'mouth', 'tips'}, 'Missing nozzle profile')
            for part, data in row[family].items():
                edges = data['nearest_xy']
                distances = [math.dist(a, b) for a, b in zip(annotation[part], edges, strict=True)]
                require(len(distances) == data['count'] and all(0 <= a < u-x and 0 <= b < v-y for a, b in edges)
                        and same(max(distances), data['max_px'])
                        and same(math.sqrt(mean(d*d for d in distances)), data['rms_px'])
                        and same(max(distances)/width, data['max_screen_fraction']),
                        'Nozzle edge distances differ: '+view+' '+family+' '+part)
                total += len(edges)
                maxima.append(data['max_screen_fraction'])
    require(total == 158 and len(maxima) == 12, 'Missing nozzle landmarks')
    return dict(marks=total, profiles=len(maxima), within_5_percent=sum(x <= .05 for x in maxima),
                max_screen_fraction=max(maxima))


def check_nozzle_profiles(pkg, mesh, supports):
    camera = pkg/'stills-comparison/cameras.json'
    settings, marks, enlarged = nozzle_settings(pkg)
    screening = read(pkg/'nozzles/screening.json')
    trials = screening['trials']
    prior = read(pkg/'iterations/nozzles/audit.json')
    require(screening['script_sha256'] == ARCHIVED_NOZZLE_SCRIPT
            and screening['landmarks_sha256'] == PINS['landmarks/nozzles.json']
            and screening['original_camera_sha256'] == digest(camera)
            and screening['native_camera_sha256'] == enlarged
            and list(trials) == ['arc', 'flute', 'spline', 'camber', 'nozzles']
            and trials['nozzles']['fcstd_sha256'] == prior['build']['fcstd_sha256']
            and trials['nozzles']['mesh_sha256'] == prior['mesh_sha256']
            and trials['nozzles']['parameters_sha256'] == prior['build']['recipe_sha256']
            and trials['nozzles']['loop_max_screen_fraction'] == max(r[2] for r in prior['loop_maxima'])
            and all(nozzle_results(settings, marks, t['views']) == t['summary'] for t in trials.values()),
            'Inconsistent nozzle trial measurements')
    previous = read(pkg/'iterations/flush/audit.json')
    results = {}
    reports = {stage: read(pkg/'nozzles'/stage/'measurements.json') for stage in ('before', 'after')}
    for stage, model, triangles, finish in (
            ('before', previous['build']['fcstd_sha256'], previous['mesh_sha256'], FLUSH_FINISH),
            ('after', mesh['fcstd_sha256'], mesh['mesh_sha256'], mesh['tool_sha256']['drone_materials.py'])):
        folder = pkg/'nozzles'/stage
        script = ARCHIVED_NOZZLE_SCRIPT if stage == 'before' else mesh['tool_sha256']['compare_drone_nozzles.py']
        report = reports[stage]
        render = report['render']
        require(report['fcstd_sha256'] == render['fcstd_sha256'] == model
                and report['mesh_sha256'] == triangles and report['landmarks_sha256'] == PINS['landmarks/nozzles.json']
                and report['script_sha256'] == script
                and render['renderer_script_sha256'] == mesh['tool_sha256']['render_drone_concept.py']
                and render['surface_pass'] == 'studio' and render['material_script_sha256'] == finish
                and report['original_camera_sha256'] == digest(camera)
                and report['native_camera_sha256'] == render['camera_config_sha256'] == enlarged
                and not render['added_artwork'] and not render['mesh_validation_repairs']
                and sorted(render['excluded_cad_objects']) == supports and render['rendered_cad_objects'] == (658 if stage == 'before' else 660)
                and render['excluded_added_support_prefixes'] == SUPPORTS
                and [r['view'] for r in render['images']] == list(marks) == list(report['views'])
                and re.fullmatch('[0-9a-f]{64}', report['ids_sha256']), 'Stale nozzle views: '+stage)
        require(report['boards'] == {k: digest(folder/k) for k in ('rear.png', 'lower.png')},
                'Nozzle board mismatch: '+stage)
        results[stage] = nozzle_results(settings, marks, report['views'])
    matched = read(pkg/'nozzles/previous-render-manifest.json')
    current = reports['after']['render']
    require(matched['fcstd_sha256'] == previous['build']['fcstd_sha256']
            and matched['rendered_cad_objects'] == 658 and sorted(matched['excluded_cad_objects']) == supports
            and [r['view'] for r in matched['images']] == list(marks)
            and all(matched[k] == current[k] for k in ('camera_config_sha256', 'surface_pass', 'compute_device',
                                                       'renderer_script_sha256', 'material_script_sha256',
                                                       'added_artwork',
                                                       'mesh_validation_repairs', 'excluded_added_support_prefixes')),
            'Nozzle comparison lighting or geometry mismatch')
    return results


def stats(rows, results, count, marks):
    fractions = [r[-1] for r in results]
    require(len(fractions) == count and sum(len(row['reference_px']) for row in rows) == marks,
            'Changed local sample count')
    return dict(observations=count, reference_points=marks, within_5_percent=sum(f <= .05 for f in fractions),
                max_screen_fraction=max(fractions))


def check_measurements(pkg, mesh, chosen, summary):
    ids, tools = mesh['id_manifests'], mesh['tool_sha256']
    widths, frames, cameras = {}, {}, {}
    for group in ('video', 'stills'):
        path = pkg/(group+'-comparison/cameras.json')
        cameras[group] = digest(path)
        config = read(path)
        for p in config['views']:
            widths[p['name']] = panel_span(p, config['resolution'])
            if group == 'video':
                frames[p['source_frame']] = p['name']
    video = cameras['video']
    model = mesh['fcstd_sha256']
    binding = dict(fcstd_sha256=model, mesh_sha256=mesh['mesh_sha256'],
                   camera_config_sha256=video, id_manifest_sha256=ids['video'])
    main = read(pkg/'current-component-contours.json')
    lip = read(pkg/'side-lip/visible-lip.json')
    loops = read(pkg/'visible-loop-edges.json')
    traces = read(pkg/'visible-details.json')
    shell = read(pkg/'shell-boundaries.json')
    require(main['fcstd_sha256'] == lip['fcstd_sha256'] == model
            and main['mesh_sha256'] == mesh['mesh_sha256']
            and main['script_sha256'] == tools['recompute_drone_component_contours.py']
            and lip['source_annotations_sha256'] == PINS['side-ring-fit.json']
            and lip['camera_sha256'] == digest(pkg/'side-lip/cameras.json') == video
            and lip['id_manifest_sha256'] == ids['lip']
            and loops['script_sha256'] == traces['script_sha256'] == tools['measure_drone_details.py']
            and loops['source_annotations_sha256'] == PINS['landmarks/loops.json']
            and traces['source_annotations_sha256'] == PINS['landmarks/details.json']
            and traces['board_sha256'] == digest(pkg/'detail-board.png')
            and shell['board_sha256'] == digest(pkg/'shell-boundaries.png')
            and shell['script_sha256'] == tools['explain_drone_differences.py']
            and all(binding.items() <= doc.items() for doc in (loops, traces, shell)),
            'Unbound contour evidence')

    components, rims, returns = [], [], []
    for r, mark in zip(main['views'], read(pkg/'landmarks/components.json')['views'], strict=True):
        name = r['view']
        group = 'video' if name.startswith('video-') else 'stills'
        require(mark.items() <= r.items() and r['source_annotations_sha256'] == PINS['landmarks/components.json']
                and r['camera_sha256'] == cameras[group] and r['id_manifest_sha256'] == ids[group],
                'Component marks, camera or object IDs differ')
        check_points(r['reference_px'], r['nearest_visible_edge_px'], r['distance_px'],
                     r['projected_screen_width_px'], widths[name], r['max_screen_fraction'])
        components.append([name, r['component'], r['max_screen_fraction']])
    for r, mark in zip(lip['views'], read(pkg/'side-ring-fit.json')['observations'], strict=True):
        name = r['view']
        require(name == frames[mark['source_frame']] == frames[r['source_frame']]
                and r['side'] == ('Left' if mark['side'] == -1 else 'Right')
                and r['reference_px'] == mark['reference_px'], 'Side lip annotations differ')
        for edge in r['objects'].values():
            check_points(r['reference_px'], edge['nearest_px'], edge['distance_px'],
                         r['screen_width_px'], widths[name], edge['max_screen_fraction'])
        rims.append([name, r['objects']['SpeakerOuterLip'+r['side']]['max_screen_fraction']])
    for r, mark in zip(loops['views'], read(pkg/'landmarks/loops.json')['views'], strict=True):
        m, = r['measurements']
        require(mark.items() <= r.items() and binding.items() <= m.items()
                and same(m['max_px'], max(m['distance_px'])), 'Loop marks or maxima differ')
        check_points(r['reference_px'], m['nearest_visible_boundary_px'], m['distance_px'],
                     r['projected_screen_horizontal_span_px'], widths[frames[r['source_frame']]],
                     m['max_fraction_projected_screen_width'])
        returns.append([r['source_frame'], r['side'], m['max_fraction_projected_screen_width']])
    parts = stats(main['views'], components, 17, 140)
    lips = stats(lip['views'], rims, 4, 56)
    bends = stats(loops['views'], returns, 6, 96)
    require(components == chosen['component_maxima'] and rims == chosen['lip_maxima']
            and returns == chosen['loop_maxima'] and parts == main['summary'] == chosen['components']
            == summary['component_contours'] and lips['max_screen_fraction'] == summary['lip_max_fraction']
            and bends['max_screen_fraction'] == summary['loop_max_fraction'], 'Contour summary differs')

    results, misses = [], []
    rows = traces['views']
    for row, mark in zip(rows, read(pkg/'landmarks/details.json')['views'], strict=True):
        frame, part = mark['frame'], mark['part']
        closed = bool(mark.get('closed'))
        points = mark['xy'] + mark['xy'][:int(closed)]
        n = sum(max(2, math.ceil(math.dist(a, b))+1) for a, b in zip(points, points[1:]))
        require((frame, part) == (row['frame'], row['part']) and row['closed'] == closed
                and row['check'] == bool(mark.get('check')) and row['marks'] == len(mark['xy'])
                and row['samples'] == n and 0 <= row['max_mark_px'] <= row['max_trace_px']
                and 0 <= row['trace_p95_px'] <= row['max_trace_px']
                and ('max_reverse_px' in row) == closed
                and (not closed or 0 <= row['reverse_p95_px'] <= row['max_reverse_px']),
                'Missing trace, marks, samples or reverse measurement')
        width = row['screen_width_px']
        maximum = max(row['max_trace_px'], row.get('max_reverse_px', 0))
        fraction = row['max_screen_fraction']
        require(same(width, widths[frames[frame]]) and same(fraction, maximum/width),
                'Invalid detail error or projected panel width')
        results.append([frame, part, fraction])
        if fraction > .05:
            misses.append(row)
    details = dict(traces=len(rows), marks=sum(r['marks'] for r in rows), closed=sum(r['closed'] for r in rows),
                   within_5_percent=len(rows)-len(misses), max_screen_fraction=max(r[-1] for r in results))
    require(details == traces['summary'] == chosen['details'] == summary['supplementary_traces']
            and chosen['detail_maxima'] == results and len({r['frame'] for r in rows}) == 8,
            'Supplementary summary differs')
    for r, miss in zip(shell['observations'], misses, strict=True):
        require(miss['part'] == 'shell' and miss['frame'] == r['frame']
                and miss['worst_reference_xy'] == r['reference_xy']
                and same(math.dist(r['reference_xy'], r['nearest_xy']), r['max_px'])
                and r['max_px'] == miss['max_trace_px'] and r['screen_width_px'] == miss['screen_width_px']
                and r['fraction'] == miss['max_screen_fraction'], 'Unexplained shell discrepancy')
    return dict(component_contours=parts, side_lip_contours=lips, underbody_loop_contours=bends,
                supplementary_traces=details,
                missed_traces=[[r['frame'], r['part'], r['max_screen_fraction']] for r in misses],
                local_goal_met=not misses and all(s['observations'] == s['within_5_percent']
                                                  for s in (parts, lips, bends)))


def check_delivery(root):
    cad = root/'cad'
    pkg = cad/'comparison'
    info = read(cad/'concept-manifest.json')
    mesh = read(pkg/'mesh-archive.json')
    summary = read(pkg/'formal-87-audit.json')
    for rel, expected in PINS.items():
        require(digest(pkg/rel) == expected, 'Baseline or annotation changed: '+rel)
    for folder, hashes, count in [(cad, info['evidence_sha256'], 44),
                                  (root/'tools', mesh['tool_sha256'], 21)]:
        require(len(hashes) == count, 'Incomplete evidence or tool inventory')
        for rel, expected in hashes.items():
            require(not Path(rel).is_absolute() and '..' not in Path(rel).parts
                    and digest(folder/rel) == expected, 'Hash mismatch: '+rel)
    original = read(pkg/'baseline/orbit-diagnostics.json')
    chosen = check_trials(pkg, info, original)
    supports = check_solids(cad, info, mesh, read(cad/'readback-verification.json'),
                            read(pkg/'step-colors.json'), chosen)
    check_display(cad, mesh, info)
    groups = check_comparisons(root, info, mesh, original, supports, chosen, summary)
    details = check_measurements(pkg, mesh, chosen, summary)
    profiles = check_nozzle_profiles(pkg, mesh, supports)
    return dict(passed=True, errors=[], scope='saved package integrity, not visual acceptance',
                revision=info['revision'], fcstd_sha256=info['fcstd_sha256'], step_sha256=info['step_sha256'],
                visible_features=info['visible_features'], step_solids=info['step_solids'],
                step_diffuse_colors=mesh['color_triples'], comparisons=groups,
                orbit_goal_met=summary['orbit_goal_met'], nozzle_profiles=profiles, **details,
                physical_validation=False, limitations=info['limitations'])


def check_pod_sections(cad, report):
    info = read(cad/'concept-manifest.json')
    sections = report['sections']
    require(all(report[key] == info[key] for key in ('fcstd_sha256', 'step_sha256', 'recipe_sha256'))
            and report['script_sha256'] == digest(cad.parent/'tools/probe_lower_pods.py')
            and report['samples_per_arc'] == 361 and set(sections) == {'LowerPod_001', 'LowerPod_1'},
            'Unbound housing sections')
    params = read(cad/info['recipe'])['nozzles']['lower']
    if params.get('oval_sections'):
        first, second = sections['LowerPod_001'], sections['LowerPod_1']
        require(len(first) == len(second) == 5
                and [r['label'] for r in first] == [r['label'] for r in second]
                and [r['kind'] for r in first] == ['circle', 'circle', 'circle', 'circle', 'circle']
                and [r['kind'] for r in second] == [r['kind'] for r in first],
                'Missing oval housing stations')
        peak = 0
        for left, right in zip(first, second, strict=True):
            require(left['target_radius_mm'] == right['target_radius_mm'], 'Mismatched oval target')
            for key in ('fcstd', 'step'):
                a, b = left[key], right[key]
                require(a['arcs'] == b['arcs'] > 0 and abs(a['length_mm']-b['length_mm']) < 1e-5,
                        'Mirrored oval section differs')
                require(a['min_radius_mm'] <= a['max_radius_mm']
                        and b['min_radius_mm'] <= b['max_radius_mm'], 'Invalid oval section')
                if left['kind'] == 'circle':
                    target = left['target_radius_mm']
                    for cut in (a, b):
                        require(target-.001 <= cut['min_radius_mm'] <= cut['max_radius_mm'] <= target+.001,
                                'Distorted housing section (circular section)')
                        peak = max(peak, abs(cut['min_radius_mm']-target),
                                   abs(cut['max_radius_mm']-target))
        return peak
    stations = params['tube_sections_xyz_radius_root_weight']
    peak = 0
    for rows in sections.values():
        require(len(rows) == len(stations) == 7, 'Missing housing station')
        for row, (_, _, z, radius, _) in zip(rows, stations):
            require(row['local_z_mm'] == z and row['radius_mm'] == radius, 'Wrong housing station')
            a, b = row['fcstd'], row['step']
            require(a['arcs'] == b['arcs'] > 0 and abs(a['length_mm']-b['length_mm']) < 1e-5,
                    'Changed housing arc')
            for cut in (a, b):
                lo, hi = cut['min_radius_mm'], cut['max_radius_mm']
                fraction = cut['length_mm']/(2*math.pi*radius)
                require((.65 if z < -9 else .999) <= fraction <= 1.001
                        and radius-.001 <= lo <= hi <= radius+.001, 'Distorted housing section')
                peak = max(peak, abs(lo-radius), abs(hi-radius))
    return peak


def check_lower_housings(root):
    """Keep the new body traces independent of the existing mouth measurements."""
    pkg = root/'cad/comparison'
    folder = pkg/'nozzles'
    evidence = read(folder/'housing.json')
    closeup = read(folder/'after/measurements.json')
    current = evidence['models']['sleeves']
    annotations = json.dumps([evidence['windows_xy'], evidence['arcs']], sort_keys=True)
    require(hashlib.sha256(annotations.encode()).hexdigest() == HOUSING_MARKS, 'Changed lower housing marks')
    require(evidence['script_sha256'] == digest(root/'tools/compare_lower_pods.py')
            and evidence['video_sha256'] == read(pkg/'video-comparison/cameras.json')['reference_video_sha256']
            and evidence['camera_sha256'] == digest(pkg/'video-comparison/cameras.json')
            and evidence['still_camera_sha256'] == closeup['native_camera_sha256']
            and current['id_sha256'] == closeup['ids_sha256']
            and current['video_id_sha256'] == read(pkg/'mesh-archive.json')['id_manifests']['video']
            and current['studio_sha256'] == digest(pkg/'studio-comparison/render-manifest.json')
            and len(evidence['windows_xy']) == 10
            and all(0 <= x <= 730 and 0 <= y <= 590 for x, y in evidence['windows_xy'])
            and all(digest(folder/(k+'.png')) == evidence[k+'_sha256'] for k in ('body', 'turntable', 'traces')),
            'Stale lower housing comparison')
    results = {}
    for name in ('cowls', 'sleeves'):
        record = evidence['models'][name]
        require(record['fcstd_sha256'] == read(pkg/'iterations'/name/'audit.json')['build']['fcstd_sha256'],
                'Wrong lower housing model')
        results[name] = {}
        counts = {'still-04': 23, 'still-05': 21, **{f'video-{i:02d}': 10 for i in range(10)}}
        require(counts.keys() == evidence['arcs'].keys() == record['body'].keys(), 'Missing body views')
        for view, count in counts.items():
            width = 210 if view.startswith('video') else 420
            row = record['body'][view]
            points = evidence['arcs'][view]
            nearest = row['nearest_xy']
            require(len(nearest) == len(points) == count
                    and all(0 <= v < width for point in points+nearest for v in point), 'Missing body points')
            distances = [math.dist(a, b) for a, b in zip(points, nearest)]
            require(same(row['rms_px'], math.sqrt(mean(d*d for d in distances)))
                    and same(row['max_px'], max(distances)), 'Incorrect body distances')
            results[name][view] = row['rms_px']
    return results


def check_replay(root, result):
    """Check the independent rebuild record without requiring its temporary workspace."""
    cad = root/'cad'
    pkg = cad/'comparison'
    replay = read(pkg/'replay.json')
    for key in ('fcstd_sha256', 'step_sha256'):
        rebuilt = replay['replay_'+key]
        require(replay[key] == result[key] != rebuilt and re.fullmatch('[0-9a-f]{64}', rebuilt),
                'Replay must use a separate save and export')
    require(replay['passed'] and replay['script_sha256'] == digest(root/'tools/verify_drone_replay.py')
            and replay['presentation_sha256'] == digest(cad/'renders/render-manifest.json')
            and replay['identical_mesh_except_source_hash'] == read(pkg/'mesh-archive.json')['mesh_sha256']
            and replay['compared_reports_excluding_hash_fields'] == REPLAY_REPORTS
            and replay['identical_fixed_views'] == 87 and replay['identical_original_marks'] == 292
            and replay['identical_nozzle_marks'] == 158
            and replay['identical_supplementary_traces'] == 42, 'Stale replay report')
    images = list((pkg/'native-display').glob('vintrox-*.png'))
    images.extend([pkg/'step-isometric.png', cad/'renders/hero.png', cad/'renders/orbit-board.png'])
    changes = replay['display_differences_rgb8']
    require({p.name for p in images} == changes.keys() and len(images) == 10, 'Missing replay captures')
    for path in images:
        row = changes[path.name]
        with path.open('rb') as f:
            f.seek(16)
            size = struct.unpack('>II', f.read(8))
        n, maximum = row['changed_pixels'], row['max_channel_error']
        total = row['mean_abs_channel_error']*row['pixels']*3
        require(row['pixels'] == math.prod(size) and 0 <= n <= row['pixels'] and 0 <= maximum <= 255
                and (n == 0) == (maximum == 0) and n-1e-6 <= total <= 3*n*maximum+1e-6,
                'Invalid replay RGB difference: '+path.name)


def check_shell_rays(root, result):
    pkg = root/'cad/comparison'
    rays = read(pkg/'shell-rays.json')
    observations = read(pkg/'shell-boundaries.json')['observations']
    camera = pkg/'video-comparison/cameras.json'
    views = {v['source_frame']: v for v in read(camera)['views']}
    require(rays['fcstd_sha256'] == result['fcstd_sha256'] and rays['camera_sha256'] == digest(camera)
            and rays['script_sha256'] == digest(root/'tools/probe_drone_shell.py')
            and rays['features'] == result['visible_features']-13, 'Stale shell ray inputs')
    for row, mark in zip(rays['samples'], observations, strict=True):
        tol = .05*mark['screen_width_px']
        radius = math.ceil(tol)
        hits = row['hits']
        require(row['frame'] == mark['frame'] and row['reference_xy'] == mark['reference_xy']
                and same(row['original_fraction'], mark['fraction']) and same(row['tolerance_px'], tol)
                and [h['dx_px'] for h in hits] == list(range(-radius, radius+1))
                and hits[radius]['name'] == mark['owner'], 'Incorrect shell ray coverage')
        eye = views[row['frame']]['eye_mm']
        for h in hits:
            require(h['face'] > 0 and len(h['normal']) == 3 and abs(math.hypot(*h['normal'])-1) < 1e-6
                    and abs(math.dist(eye, h['point_mm'])-h['distance_mm']) < 2e-6,
                    'Invalid shell ray intersection')


def check_finishes(root, result):
    pkg = root/'cad/comparison'
    folder = pkg/'studio-comparison'
    report = read(folder/'finishes.json')
    studies = read(folder/'light-studies.json')
    require(report['fcstd_sha256'] == result['fcstd_sha256']
            and report['camera_sha256'] == studies['source_camera_sha256'] == digest(pkg/'video-comparison/cameras.json')
            and report['video_sha256'] == read(pkg/'video-comparison/cameras.json')['reference_video_sha256']
            and report['script_sha256'] == digest(root/'tools/compare_drone_finishes.py')
            and report['material_sha256'] == digest(root/'tools/drone_materials.py')
            and report['render_manifest_sha256'] == digest(folder/'render-manifest.json')
            and report['board_sha256'] == digest(folder/'finishes.png'), 'Stale finish comparison')
    views = report['views']
    require([r['frame'] for r in views] == list(range(0, 300, 30))
            and all(same(mean(r[k] for r in views), report['mean_'+k])
                    and all(0 <= r[k] <= 255 for r in views) for k in ('before','after')),
            'Incorrect full-frame RGB difference')
    runs = studies['runs']
    require(studies['board_sha256'] == digest(folder/'light-studies.png')
            and studies['fcstd_sha256'] == read(pkg/'iterations/hubs/audit.json')['build']['fcstd_sha256']
            and len(runs) == 10 and studies['common_frames'] == [0,60,90,120,150,180]
            and runs[0]['material_sha256'] == report['previous_material_sha256']
            and runs[-1]['material_sha256'] == FLUSH_FINISH
            and all(same(mean(run['full_frame_rgb8_mae'][str(f)] for f in studies['common_frames']),
                         run['six_common_views_mean']) for run in runs), 'Lighting trials differ')


def check_fittings(root):
    """The archived control comparison ends at flush, before the nozzle redesign."""
    pkg = root/'cad/comparison'
    folder = pkg/'studio-comparison'
    data = read(folder/'fittings.json')
    camera = pkg/'stills-comparison/cameras.json'
    poses = {p['name']: p['resolution'] for p in read(camera)['views']}
    require(data['board_sha256'] == digest(folder/'fittings.png')
            and data['camera_sha256'] == digest(camera)
            and data['script_sha256'] == digest(root/'tools/compare_drone_fittings.py')
            and data['material_sha256'] == FLUSH_FINISH,
            'Fitting study inputs changed')
    require(len(data['crops']) == 8 and all(0 <= x < x2 <= poses[c['view']][0]
            and 0 <= y < y2 <= poses[c['view']][1] and (x2-x, y2-y) == (248, 161)
            for c in data['crops'] for x, y, x2, y2 in [c['xyxy']]), 'Invalid still crops')
    for row, name in zip(data['trials'], ('hubs', 'tactile', 'keys', 'flush'), strict=True):
        trial = read(pkg/'iterations'/name/'audit.json')['build']
        require(row['trial'] == name and row['fcstd_sha256'] == trial['fcstd_sha256']
                and row['recipe_sha256'] == trial['recipe_sha256']
                and row['visible_pixels'].keys() == poses.keys(), 'Stale fitting study')
        expected = {'UtilityLEDLeft0', 'UtilityLEDLeft1', 'UtilityLEDLeft2', 'CheekButtonLeft'}
        expected.update(n for n in trial['added'] if n != 'UtilitySwitchPlateLeft')
        for view, pixels in row['visible_pixels'].items():
            require(pixels.keys() == expected and all(type(n) is int and n >= 0 for n in pixels.values())
                    and sum(pixels.values()) <= math.prod(poses[view]), 'Invalid fitting visibility')
    final = data['trials'][-1]
    require(final['id_manifest_sha256'] == FLUSH_IDS, 'Fittings use different ID images')


def mask_bits(archive: ZipFile, name: str, frame: int) -> int:
    """Read a 940 × 800 P4 bitmap, retaining the zero padding for bitwise comparison."""
    member = f'{name}/{frame:03}.pbm'
    header = b'P4\n940 800\n'
    require(archive.getinfo(member).file_size == len(header)+800*118, 'Mask size differs: '+member)
    raw = archive.read(member)
    require(raw.startswith(header) and not any(b & 15 for b in raw[len(header)+117::118]),
            'Invalid mask header or padding: '+member)
    return int.from_bytes(raw[len(header):], 'big')


def check_orbit_masks(pkg: Path, selected: str) -> dict:
    """Recount every archived trial from its own pixels, without a CAD or image dependency."""
    path = pkg/'orbit-masks.zip'
    require(digest(path) == MASKS, 'Changed orbit mask archive')
    folder = pkg/'dense-video-audit'
    names = ('baseline', *TRIALS)
    frames = range(0, 300, 5)
    with ZipFile(path) as archive:
        sources = json.loads(archive.read('sources.json'))
        require(len(archive.infolist()) == 1+len(frames)*(len(names)+1)
                and list(sources['models']) == list(names)
                and sources['camera_sha256'] == digest(folder/'cameras.json')
                and sources['video_sha256'] == read(folder/'cameras.json')['reference_video_sha256']
                and sources['models'][selected]['render_manifest_sha256'] == digest(folder/'render-manifest.json'),
                'Invalid archived mask inputs')
        refs = {f: mask_bits(archive, 'reference', f) for f in frames}
        base_errors = {}
        corrected = new_errors = 0
        for name in names:
            source = sources['models'][name]
            if name == 'baseline':
                audit = read(pkg/'baseline/orbit-diagnostics.json')
                model = audit['fcstd_sha256']
                rows = [(r['frame'], r['iou']) for r in audit['orbit']]
            else:
                audit = read(pkg/'iterations'/name/'audit.json')
                model = audit['build']['fcstd_sha256']
                rows = audit['orbit']
            require(source['fcstd_sha256'] == model and source['mesh_sha256'] == audit['mesh_sha256']
                    and [f for f, _ in rows] == list(frames), 'Mask inputs differ: '+name)
            for frame, score in rows:
                ref = refs[frame]
                cad = mask_bits(archive, name, frame)
                require((ref & cad).bit_count() / (ref | cad).bit_count() == score,
                        f'Mask IoU differs at {name} frame {frame}')
                if name == 'baseline':
                    base_errors[frame] = ref ^ cad
                elif name == selected:
                    errors = ref ^ cad
                    changed = errors ^ base_errors[frame]
                    corrected += (changed & base_errors[frame]).bit_count()
                    new_errors += (changed & errors).bit_count()
    return dict(orbit_masks_compared=len(names)*len(frames),
                orbit_corrected_px=corrected, orbit_new_errors_px=new_errors)


def verify(root):
    """Always return machine-readable diagnostics for missing or inconsistent files."""
    try:
        root = Path(root)
        result = check_delivery(root)
        result["lower_housing_rms_px"] = check_lower_housings(root)
        result['max_sampled_radius_error_mm'] = check_pod_sections(
            root/'cad', read(root/'cad/comparison/nozzles/sections.json'))
        check_replay(root, result)
        check_shell_rays(root, result)
        check_finishes(root, result)
        check_fittings(root)
        result.update(check_orbit_masks(root/'cad/comparison', result['revision']))
        return result
    except (OSError, KeyError, ValueError, TypeError, AttributeError, IndexError, ArithmeticError,
            BadZipFile, ElementTree.ParseError, struct.error) as exc:
        return dict(passed=False, errors=[f'{type(exc).__name__}: {exc}'])


if __name__ == '__main__':
    result = verify(Path(__file__).resolve().parents[1])
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if result['passed'] else 1)
