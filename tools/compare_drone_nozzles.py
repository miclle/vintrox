"""Inspect the three nozzle mouths at the source resolution of stills 04/05/06."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

from drone_camera_projection import initial_pose, project
from verify_drone_current_delivery import SUPPORTS, digest, read, require

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'cad/comparison'
STILLS = PACKAGE / 'stills-comparison/cameras.json'
MARKS = PACKAGE / 'landmarks/nozzles.json'
PARTS = {
    'rear': {'mouth': ('BassNozzleShell', 'BassNozzleRolledLip'), 'tips': ('NozzlePetal',)},
    'lower': {'mouth': ('LowerPod_',), 'tips': ('LowerPodRib_', 'LowerPodEdgeRail_', 'LowerPodPetalRidge_')},
}


def cameras():
    """Restore only the pixel dimensions. Keep every parameter of the fixed cameras."""
    config = read(STILLS)
    config['views'] = [v for v in config['views'] if v['name'] in read(MARKS)['views']]
    for pose in config['views']:
        source = ROOT / pose['source_image']
        with Image.open(source) as image:
            require(digest(source) == pose['source_sha256'] and
                    list(image.size) == [2*n for n in pose['resolution']], 'Unexpected source or size')
            pose['resolution'] = list(image.size)
    config['resolution'] = config['views'][0]['resolution']
    return json.dumps(config, indent=2).encode()


def frames(work, model, meshes):
    """Reject missing parts, edits to the source, stale exports and changed poses."""
    folder = work / 'img'
    layers = work / 'ids'
    render = read(folder / 'render-manifest.json')
    ids = read(layers / 'object-id-manifest.json')
    cfg = cameras()
    mesh = read(meshes)
    names = [o['name'] for o in mesh['objects']]
    screen = np.asarray(next(o['vertices'] for o in mesh['objects'] if o['name'] == 'ScreenPanel210x160x2'))
    excluded = [n for n in names if n.startswith(tuple(SUPPORTS))]
    visible = [n for n in names if n not in excluded]
    plates = {'LowerPodCheek_1', 'LowerPodCheek_001'} & set(names)
    require(len(plates) in (0, 2) and render['fcstd_sha256'] == ids['fcstd_sha256'] == mesh['fcstd_sha256'] == digest(model)
            and render['camera_config_sha256'] == ids['camera_config_sha256'] == hashlib.sha256(cfg).hexdigest()
            and render['surface_pass'] == 'studio' and render['rendered_cad_objects'] == len(visible)
            and not render['added_artwork'] and not render['mesh_validation_repairs']
            and render['excluded_cad_objects'] == excluded and len(excluded) == 13
            and len(set(names)) == len(names) == 671+len(plates)
            and visible == [o['name'] for o in ids['objects']],
            'Inconsistent CAD, object IDs or cameras')
    palette = cKDTree([o['rgb'] for o in ids['objects']])
    for pose, color, layer in zip(json.loads(cfg)['views'], render['images'], ids['images'], strict=True):
        name = pose['name']
        size = pose['resolution']
        images = []
        for row, directory in ((color, folder), (layer, layers)):
            path = directory / (name+'.png')
            require(row['view'] == name and row['path'] == path.name and digest(path) == row['sha256'],
                    'Wrong view or image digest for '+name)
            with Image.open(path) as im:
                require(list(im.size) == size and im.mode == 'RGBA', 'Wrong source image mode or size')
                images.append(im.copy())
        rgba = np.asarray(images[1])
        delta, owners = palette.query(rgba[:, :, :3])
        owners[(delta >= 6) | (rgba[:, :, 3] <= 127)] = -1
        focal = pose['lens_mm']*size[0]/pose['sensor_width_mm']
        width = float(np.ptp(project(screen, initial_pose(pose), focal, size)[:, 0]))
        rgb = Image.new('RGB', tuple(size))
        rgb.paste(images[0], mask=images[0].getchannel('A'))
        with Image.open(ROOT / pose['source_image']) as ref:
            yield name, ref.convert('RGB'), rgb, visible, owners, width


def measure(annotation, families, names, owners, width, preview):
    """Find full-image ID boundaries before cropping. All reference points count."""
    x, y, u, v = annotation['box']
    drawing = ImageDraw.Draw(preview)
    records = {}
    for target, prefixes in families.items():
        mask = np.array([n.startswith(prefixes) for n in names] + [False])[owners]
        edge = mask ^ ndimage.binary_erosion(mask)
        yy, xx = np.nonzero(edge[y:v, x:u])
        points = np.column_stack([xx, yy])
        observed = np.array(annotation[target])
        require(len(points) > 0 and len(observed) >= 8, 'Missing visible edge or landmarks')
        distances, indices = cKDTree(points).query(observed)
        nearest = points[indices]
        drawing.point(list(zip(xx.tolist(), yy.tolist())), fill='#49dce8')
        for (a, b), (c, d) in zip(observed, nearest, strict=True):
            drawing.line((a, b, c, d), fill='#ff5069', width=2)
            drawing.ellipse((a-3, b-3, a+3, b+3), fill='#ffdd66')
        records[target] = dict(nearest_xy=nearest.tolist(), count=len(observed),
                               rms_px=float(np.sqrt(np.mean(distances**2))),
                               max_px=float(distances.max()), max_screen_fraction=float(distances.max()/width))
    return records


def compare(work, model, meshes, output):
    output.mkdir()
    annotations = read(MARKS)['views']
    report = dict(fcstd_sha256=digest(model), mesh_sha256=digest(meshes),
                  script_sha256=digest(Path(__file__)), landmarks_sha256=digest(MARKS),
                  original_camera_sha256=digest(STILLS), native_camera_sha256=hashlib.sha256(cameras()).hexdigest(),
                  render=read(work/'img/render-manifest.json'),
                  ids_sha256=digest(work/'ids/object-id-manifest.json'),
                  method='Visible family ID edges at source resolution. One way, manual landmarks. No image warp.',
                  limitations='Open arcs include occlusions. 06 is a wireframe. Not an independent test or a whole silhouette score.',
                  views={})
    boards = {}
    for row, (name, ref, cad, names, owners, width) in enumerate(frames(work, model, meshes)):
        view = dict(screen_width_px=width)
        report['views'][name] = view
        for part, families in PARTS.items():
            data = annotations[name][part]
            source, result = (image.crop(data['box']) for image in (ref, cad))
            w, h = source.size
            blended = Image.blend(source, result, .5)
            marked = Image.blend(Image.new('RGB', source.size), source, .65)
            view[part] = measure(data, families, names, owners, width, marked)
            if row == 0:
                boards[part] = Image.new('RGB', (4*(w+10)+30, 3*(h+42)+72), '#0e151b')
            board = boards[part]
            draw = ImageDraw.Draw(board)
            top = 60+row*(h+42)
            draw.text((20, top), name.upper()+'   /   '+part.upper(), font_size=17, fill='#82d5cb')
            for j, (title, patch) in enumerate(zip(('Reference', 'CAD', 'Overlay 50%', 'Edges and distances'),
                                                   (source, result, blended, marked), strict=True)):
                x = 20+j*(w+10)
                draw.text((x, 15), title, font_size=24, fill='white')
                board.paste(patch, (x, top+28))
    require(report['views'].keys() == annotations.keys(), 'Missing nozzle view')
    report['boards'] = {}
    for part, board in boards.items():
        path = output/(part+'.png')
        board.save(path)
        report['boards'][path.name] = digest(path)
    (output/'measurements.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    sub.add_parser('cameras').add_argument('path', type=Path)
    review = sub.add_parser('compare')
    for arg in ('work', 'model', 'meshes', 'output'):
        review.add_argument(arg, type=Path)
    args = parser.parse_args()
    if args.action == 'cameras':
        args.path.write_bytes(cameras())
    else:
        compare(args.work, args.model, args.meshes, args.output)
