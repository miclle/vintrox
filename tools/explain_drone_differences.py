"""Show the complete shell traces and the source of the two large residuals."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

from measure_drone_details import Observations, digest, interpolate


def read(path):
    return json.loads(path.read_bytes())


def on_black(path):
    with Image.open(path) as source:
        composite = Image.new("RGB", source.size)
        composite.paste(source, mask=source.getchannel("A"))
        return composite


def inspect(model, review, presentation, package):
    """Draw unwarped 1:1 crops. Match the numerical measurement before labelling."""
    obs = Observations(package, review, model, 'video')
    marks = read(package/'landmarks/details.json')
    report = read(review/'visible-details.json')
    if any(report[k] != v for k, v in obs.binding.items()):
        raise ValueError('Mismatched detail report')
    members = np.array([s.startswith(tuple(marks['families']['shell']))
                        for s in obs.names]+[False])
    board = Image.new("RGB", (1452, 968), "#101519")
    draw = ImageDraw.Draw(board)
    draw.text((25, 17), 'VINTROX    /    REAR CORNERS', fill='white', font_size=30)
    for i, txt in enumerate(('VIDEO', 'SAVED CAD', '50% OVERLAY', 'VISIBLE EDGE')):
        draw.text((25+354*i, 74), txt, fill='#B9C7CA', font_size=18)
    rows = []
    for idx, frame in enumerate((60, 180)):
        owners, width = obs.image(frame)
        mask = ndimage.binary_fill_holes(members[owners])
        y, x = np.nonzero(mask ^ ndimage.binary_erosion(mask))
        edge = np.column_stack((x, y))
        traced, = [q['xy'] for q in marks['views'] if q['frame'] == frame and q['part'] == 'shell']
        samples = interpolate(np.asarray(traced), False)
        distances, nearest = cKDTree(edge).query(samples)
        k = int(distances.argmax())
        point, end = tuple(samples[k]), tuple(edge[nearest[k]])
        actual, = [r for r in report['views'] if r['frame'] == frame and r['part'] == 'shell']
        if abs(distances[k]/width-actual['max_screen_fraction']) > 1e-10:
            raise ValueError('Inconsistent visible distance')
        original = Image.open(obs.reference_dir/f'frame-{frame//30+1:02d}.png').convert('RGB')
        render = on_black(review/'video-renders'/f'video-{frame//30:02d}.png')
        overlay = Image.blend(original, render, .5)
        annotated = overlay.copy()
        pen = ImageDraw.Draw(annotated)
        pen.point([tuple(p) for p in edge.tolist()], fill='#0CFAFF')
        pen.line([tuple(p) for p in traced], fill='#FF5286', width=2)
        pen.line([point, end], fill='#FFE262', width=2)
        for u, v in (point, end):
            pen.ellipse((u-3, v-3, u+3, v+3), fill='#FFE262')
        crop = (157, 254, 503, 598) if frame == 60 else (348, 271, 694, 660)
        top = 141 + idx*391
        for col, tile in enumerate((original, render, overlay, annotated)):
            board.paste(tile.crop(crop), (25+354*col, top))
        owner = owners[round(point[1]), round(point[0])]
        border = owners[end[1], end[0]]
        if min(owner, border) < 0:
            raise ValueError('Expected identified parts at the two shell positions')
        fraction = float(distances[k]/width)
        rows.append(dict(frame=frame, reference_xy=list(map(float, point)),
                         nearest_xy=list(map(int, end)), owner=obs.names[owner],
                         nearest_owner=obs.names[border], crop_xyxy=list(crop),
                         max_px=float(distances[k]), screen_width_px=width, fraction=fraction))
        text = (f'FRAME {frame:03d}      {distances[k]:.2f} px   /   {width:.2f} px'
                f'      {fraction:.2%}       {obs.names[owner]}    to    {obs.names[border]}')
        draw.text((25, top-32), text, fill='white', font_size=19)
    for x, txt, color in ((25, 'Reference trace', '#FF5286'), (320, 'Visible CAD boundary', '#0CFAFF'),
                          (712, 'Maximum distance', '#FFE262')):
        draw.text((x, 934), txt, fill=color, font_size=19)
    path = presentation/'shell-boundaries.png'
    board.save(path)
    return dict(**obs.binding, board_sha256=digest(path), observations=rows)


def compare_finishes(review, presentation):
    """Compare raster coverage without substituting a presentation score."""
    a, b = review/'video-renders', presentation/'studio-renders'
    src, studio = [read(folder/'render-manifest.json') for folder in (a, b)]
    for key in ('fcstd_sha256', 'camera_config_sha256', 'rendered_cad_objects',
                'excluded_cad_objects', 'added_artwork', 'renderer_script_sha256'):
        if src[key] != studio[key]:
            raise ValueError(f'Inconsistent surface comparison: {key}')
    measurements = []
    for x, y in zip(src['images'], studio['images'], strict=True):
        if x['view'] != y['view']:
            raise ValueError('Studio pose differs')
        masks = []
        for folder, item in ((a, x), (b, y)):
            path = folder/item['path']
            if digest(path) != item['sha256']:
                raise ValueError('Inconsistent studio comparison image')
            with Image.open(path) as im:
                masks.append(np.asarray(im.getchannel('A')) > 127)
        measurements.append(dict(view=x['view'], alpha_mask_change_px=int((masks[0]^masks[1]).sum())))
    return measurements


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('review', type=Path)
    parser.add_argument('presentation', type=Path)
    parser.add_argument('--package', type=Path, default=Path('cad/comparison'))
    args = parser.parse_args()
    result = inspect(args.model, args.review, args.presentation, args.package)
    result['presentation_vs_original'] = compare_finishes(args.review, args.presentation)
    result['script_sha256'] = digest(Path(__file__))
    (args.presentation/'shell-boundaries.json').write_text(json.dumps(result, indent=2)+'\n')
