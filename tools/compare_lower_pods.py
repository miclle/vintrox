"""Compare the two lower housings at fixed native pixels, with the mouths unchanged."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

from compare_drone_nozzles import MARKS, PACKAGE, ROOT, cameras
from compare_drone_reference import extract_video_frames
from verify_drone_current_delivery import SUPPORTS, digest, read, require

# Visible enamel arcs on the original photographs. Pixel origins are those of
# the existing 420 px nozzle crops. The wireframe is a visual cross-check only.
ARCS = {
    "still-04": [(134, 176), (146, 161), (161, 146), (179, 130), (198, 114), (217, 102),
                 (235, 95), (248, 94), (265, 97), (280, 105), (295, 116), (307, 134),
                 (300, 156), (292, 174), (287, 193), (287, 206), (295, 227), (307, 254),
                 (318, 281), (325, 306), (323, 328), (314, 343), (297, 357)],
    "still-05": [(241, 82), (259, 99), (276, 116), (293, 135), (308, 153), (321, 174),
                 (331, 196), (336, 219), (333, 238), (99, 126), (98, 147), (92, 168),
                 (87, 192), (85, 215), (85, 236), (89, 262), (97, 282), (110, 303),
                 (128, 321), (146, 333), (165, 342)],
}
# Top left of 210 x 210 px windows in the original 940 x 800 turntable frames.
WINDOWS = [(283, 590), (454, 590), (582, 582), (613, 545), (175, 514),
           (117, 546), (152, 582), (281, 590), (451, 590), (152, 583)]


# Visible sides, shoulders and plate boundaries, in original turntable pixels.
# Each crop contains the near pod. The opposite pod may be occluded.
VIDEO_ARCS = [
    [(50, 110), (66, 103), (81, 91), (96, 76), (129, 74), (139, 93), (134, 117), (137, 138), (151, 161), (143, 180)],
    [(49, 117), (48, 133), (53, 151), (115, 63), (135, 70), (153, 83), (164, 98), (166, 119), (169, 142), (164, 156)],
    [(60, 106), (58, 120), (58, 137), (64, 149), (72, 157), (157, 60), (162, 70), (166, 83), (168, 96), (169, 108)],
    [(73, 118), (78, 131), (79, 142), (85, 154), (88, 144), (94, 135), (101, 125), (112, 117), (123, 111), (134, 106)],
    [(93, 50), (81, 60), (70, 70), (60, 82), (58, 92), (90, 85), (85, 105), (91, 121), (103, 136), (119, 148)],
    [(53, 87), (63, 72), (74, 60), (86, 50), (121, 65), (124, 79), (118, 97), (118, 112), (128, 132), (137, 149)],
    [(44, 100), (50, 80), (60, 64), (76, 52), (96, 46), (116, 49), (137, 62), (149, 81), (150, 107), (154, 134)],
    [(47, 149), (47, 126), (51, 102), (58, 87), (76, 76), (100, 64), (128, 62), (153, 76), (164, 103), (165, 130)],
    [(63, 164), (77, 145), (82, 124), (80, 104), (84, 88), (115, 60), (132, 61), (146, 77), (157, 93), (167, 111)],
    [(53, 86), (59, 79), (65, 72), (71, 67), (74, 82), (83, 94), (91, 101), (89, 111), (87, 124), (87, 135)],
]


def source(folder, config, count, sha):
    record = read(folder/'render-manifest.json')
    require(record['fcstd_sha256'] == sha and record['surface_pass'] == 'studio'
            and record['camera_config_sha256'] == config and record['rendered_cad_objects'] == count
            and len(record['excluded_cad_objects']) == 13 and record['excluded_added_support_prefixes'] == SUPPORTS
            and not record['added_artwork'] and not record['mesh_validation_repairs'], 'Unexpected render inputs')
    paths = {}
    for row in record['images']:
        path = folder/row['path']
        require(path.name == row['view']+'.png' and digest(path) == row['sha256'], 'Stale image')
        paths[row['view']] = path
    return record, paths


def patch(path, box):
    with Image.open(path) as im:
        x, y, u, v = box
        require(0 <= x < u <= im.width and 0 <= y < v <= im.height, 'Window outside source')
        tile = im.crop(box)
        if im.mode == 'RGBA':
            base = Image.new('RGB', tile.size)
            base.paste(tile, mask=tile.getchannel('A'))
            return base
        return tile.convert('RGB')


def measure(folder, manifest, name, box, marks):
    row, = (r for r in manifest['images'] if r['view'] == name)
    path = folder/(name+'.png')
    require(digest(path) == row['sha256'], 'Changed ID image')
    right = name == 'still-04' or 'video-04' <= name <= 'video-08'
    key = 'LowerPod_001' if right else 'LowerPod_1'
    rgb, = (o['rgb'] for o in manifest['objects'] if o['name'] == key)
    with Image.open(path) as im:
        x, y, u, v = box
        data = np.asarray(im.crop((x-1, y-1, u+1, v+1)), dtype=np.int16)
    mask = (np.linalg.norm(data[:, :, :3]-rgb, axis=2) < 6) & (data[:, :, 3] > 127)
    outline = mask ^ ndimage.binary_erosion(mask)
    edge = np.argwhere(outline[1:-1, 1:-1])[:, ::-1]
    dist, idx = cKDTree(edge).query(marks)
    return dict(nearest_xy=edge[idx].tolist(), rms_px=float(np.sqrt(np.mean(dist**2))),
                max_px=float(dist.max()))


def compare(before, after, out):
    out.mkdir()
    still = json.loads(cameras())['views']
    cam = PACKAGE/'video-comparison/cameras.json'
    video = ROOT/'references/alexander-shevchuk-drone/video-cam.mp4'
    conf = read(cam)
    require(digest(video) == conf['reference_video_sha256'], 'Unexpected video')
    config = hashlib.sha256(cameras()).hexdigest()
    info = dict(video_sha256=digest(video), camera_sha256=digest(cam), still_camera_sha256=config,
                script_sha256=digest(Path(__file__)), windows_xy=WINDOWS, arcs=ARCS.copy(), models={})
    turns = {pose['name']: points for pose, points in zip(conf['views'], VIDEO_ARCS, strict=True)}
    info['arcs'].update(turns)
    images = []
    settings = []
    for rev, count, run in [('cowls', 658, before), ('sleeves', 660, after)]:
        sha = digest(run/'vintrox.FCStd')
        build_file = run/'model/build.json'
        build = read(build_file) if build_file.exists() else read(PACKAGE/'iterations'/rev/'audit.json')['build']
        recipe = PACKAGE/'iterations'/rev/'parameters.json'
        require(sha == build['fcstd_sha256'] and build['recipe_sha256'] == digest(recipe), 'Wrong saved model')
        photo, a = source(run/'closeup/img', config, count, sha)
        movie, b = source(run/'finished/studio-renders', digest(cam), count, sha)
        ids = run/'closeup/ids'
        layer = read(ids/'object-id-manifest.json')
        require(layer['fcstd_sha256'] == sha and layer['camera_config_sha256'] == config
                and len(layer['objects']) == count, 'Wrong ID layer')
        settings.extend(tuple(r[k] for k in ('material_script_sha256', 'renderer_script_sha256',
                                             'compute_device')) for r in (photo, movie))
        results = {n: measure(ids, layer, n, read(MARKS)['views'][n]['lower']['box'], points)
                   for n, points in ARCS.items()}
        ids_video = run/'review/video-ids'
        video_layer = read(ids_video/'object-id-manifest.json')
        require(video_layer['fcstd_sha256'] == sha and video_layer['camera_config_sha256'] == digest(cam)
                and len(video_layer['objects']) == count, 'Wrong turntable ID layer')
        for (name, points), (x, y) in zip(turns.items(), WINDOWS, strict=True):
            results[name] = measure(ids_video, video_layer, name, (x, y, x+210, y+210), points)
        info['models'][rev] = dict(video_id_sha256=digest(ids_video/'object-id-manifest.json'),
                                   fcstd_sha256=sha, id_sha256=digest(ids/'object-id-manifest.json'),
                                   stills_sha256=digest(run/'closeup/img/render-manifest.json'),
                                   studio_sha256=digest(run/'finished/studio-renders/render-manifest.json'),
                                   body=results)
        images.append({**a, **b})
    require(len(set(settings)) == 1, 'Different materials, renderers or devices')
    for mode, width, height in [('body', 420, 3), ('turntable', 210, 10), ('traces', 210, 10)]:
        board = Image.new('RGB', (3*(width+8)+76, 64+height*(width+8)), '#121a20')
        pen = ImageDraw.Draw(board)
        for j, label in enumerate(('Reference', 'Before', 'Revised')):
            pen.text((76+j*(width+8), 16), label, fill='white', font_size=22)
        with TemporaryDirectory() as temp:
            if mode != 'body':
                frames = extract_video_frames(video, conf['views'], Path(temp))
            for i, view in enumerate(still if mode == 'body' else conf['views']):
                name = view['name']
                if mode == 'body':
                    path = ROOT/view['source_image']
                    box = read(MARKS)['views'][name]['lower']['box']
                    tag = name[-2:]
                else:
                    x, y = WINDOWS[i]
                    box = x, y, x+width, y+width
                    path = frames[view['source_frame']]
                    tag = f"{view['source_frame']:03}"
                top = 56+i*(width+8)
                pen.text((14, top+6), tag, fill='#8ce0d3', font_size=20)
                for j, p in enumerate((path, images[0][name], images[1][name])):
                    tile = patch(p, box)
                    if mode == 'traces':
                        line = ImageDraw.Draw(tile)
                        points = turns[name]
                        if j:
                            model = info['models'][('cowls', 'sleeves')[j-1]]
                            row = model['body'][name]
                            for point, nearest in zip(points, row['nearest_xy'], strict=True):
                                end = tuple(nearest)
                                line.line((point, end), fill='#ff5179')
                                line.circle(end, 1.8, fill='#58f2ff')
                            line.text((5, 4), f"RMS {row['rms_px']:.1f} px", fill='white', font_size=14,
                                      stroke_width=1, stroke_fill='black')
                        for point in points:
                            line.circle(point, 1.3, fill='#ffda42')
                    board.paste(tile, (76+j*(width+8), top))
        path = out/(mode+'.png')
        board.save(path)
        info[mode+'_sha256'] = digest(path)
    (out/'housing.json').write_text(json.dumps(info, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('before', 'after', 'out'):
        parser.add_argument(arg, type=Path)
    compare(**vars(parser.parse_args()))
