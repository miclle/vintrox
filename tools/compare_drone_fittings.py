"""Show the controls at the fixed still camera scale, with unmodified reference crops."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

from verify_drone_current_delivery import SUPPORTS, digest, read, require

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT/'cad/comparison'
CAMERA = PKG/'stills-comparison/cameras.json'
TRIALS = ('hubs', 'tactile', 'keys', 'flush')
WINDOWS = (
    ('still-01', 108, 547, 'Barrel controls'),
    ('still-05', 479, 393, 'Switch and legend'),
    ('still-02', 68, 499, 'Front lens and four lights'),
    ('still-01', 242, 235, 'Shoulder return'),
    ('still-03', 414, 253, 'Opposite shoulder'),
    ('still-closeup', 194, 274, 'Directional pad'),
    ('still-closeup', 194, 399, 'Grille and backing'),
    ('still-closeup', 190, 498, 'Lower rim'),
)
WIDTH, HEIGHT = 248, 161


def inputs(name, folder):
    """Allow a fresh save of the same recipe, but never mix files from different trials."""
    build = read(folder/'model/build.json')
    model = digest(folder/'model/candidate.FCStd')
    run = folder/'detail-studio'
    ids = folder/'review/stills-ids'
    meta = read(run/'render-manifest.json')
    owners = read(ids/'object-id-manifest.json')
    require(model == build['fcstd_sha256'] == meta['fcstd_sha256'] == owners['fcstd_sha256']
            and build['recipe_sha256'] == digest(PKG/'iterations'/name/'parameters.json')
            and meta['camera_config_sha256'] == owners['camera_config_sha256'] == digest(CAMERA)
            and meta['material_script_sha256'] == digest(ROOT/'tools/drone_materials.py')
            and meta['renderer_script_sha256'] == digest(ROOT/'tools/render_drone_concept.py')
            and meta['rendered_cad_objects'] == len(owners['objects']) == 667+len(build['added'])-13
            and not any(meta[k] for k in ('added_artwork', 'mesh_validation_repairs'))
            and meta['surface_pass'] == 'studio' and meta['compute_device'] == 'METAL'
            and len(meta['excluded_cad_objects']) == 13
            and all(n.startswith(tuple(SUPPORTS)) for n in meta['excluded_cad_objects']),
            'Inconsistent inputs for '+name)
    names = [item['name'] for item in owners['objects']]
    palette = cKDTree([item['rgb'] for item in owners['objects']])
    result = dict(trial=name, fcstd_sha256=model, recipe_sha256=build['recipe_sha256'],
                  render_sha256=digest(run/'render-manifest.json'),
                  id_manifest_sha256=digest(ids/'object-id-manifest.json'), visible_pixels={})
    for pose, image, layer in zip(read(CAMERA)['views'], meta['images'], owners['images'], strict=True):
        key = pose['name']
        require(key == image['view'] == layer['view'] and image['path'] == layer['path'] == key+'.png'
                and digest(run/image['path']) == image['sha256'] and digest(ids/layer['path']) == layer['sha256'],
                'Stale still or ID render')
        with Image.open(ids/layer['path']) as im:
            require(list(im.size) == pose['resolution'], 'Unexpected ID size')
            data = np.array(im.convert('RGBA'))
        distance, index = palette.query(data[:, :, :3])
        counts = np.bincount(index[(distance < 6) & (data[:, :, 3] > 127)], minlength=len(names))
        result['visible_pixels'][key] = {n: int(v) for n, v in zip(names, counts, strict=True)
                                         if n.startswith(('UtilityLEDLeft', 'UtilitySwitchTextLeft',
                                                          'UtilitySwitchIndexLeft', 'CheekButtonLeft'))}
    return result


def compare(paths, output):
    records = [inputs(name, folder) for name, folder in zip(TRIALS, paths, strict=True)]
    cameras = {row['name']: row for row in read(CAMERA)['views']}
    board = Image.new('RGB', (5*(WIDTH+12)+24, 105+len(WINDOWS)*(HEIGHT+39)), '#11181c')
    draw = ImageDraw.Draw(board)
    draw.text((18, 12), 'VINTROX    /    FITTINGS', font_size=28, fill='white')
    for i, header in enumerate(('REFERENCE', 'INITIAL FIT', 'FOUR LENSES', 'INSET CONTROLS', 'FULL SIDE RIM')):
        draw.text((18+i*(WIDTH+12), 57), header, font_size=17, fill='#bfd2d5')
    crops = []
    for i, (key, x, y, caption) in enumerate(WINDOWS):
        pose = cameras[key]
        source = ROOT/pose['source_image']
        size = tuple(pose['resolution'])
        box = (x, y, x+WIDTH, y+HEIGHT)
        require(digest(source) == pose['source_sha256'] and box[2] <= size[0] and box[3] <= size[1],
                'Invalid source or crop')
        top = 87+i*(HEIGHT+39)
        draw.text((18, top), key.upper()+'    /    '+caption, font_size=16, fill='#88d2c8')
        with Image.open(source) as im:
            require(abs(im.width/im.height-size[0]/size[1]) < .001, 'Changed reference aspect')
            ref = im.resize(size, Image.Resampling.LANCZOS)
        board.paste(ref.crop(box), (18, top+26))
        for j, folder in enumerate(paths, 1):
            with Image.open(folder/'detail-studio'/(key+'.png')) as im:
                require(im.size == size, 'Render size differs from camera')
                patch = im.crop(box).convert('RGBA')
                black = Image.new('RGBA', patch.size, (0, 0, 0, 255))
                board.paste(Image.alpha_composite(black, patch), (18+j*(WIDTH+12), top+26))
        crops.append(dict(view=key, xyxy=box))
    output.mkdir()
    board.save(output/'fittings.png', optimize=True)
    report = dict(script_sha256=digest(Path(__file__)), camera_sha256=digest(CAMERA),
                  material_sha256=digest(ROOT/'tools/drone_materials.py'),
                  board_sha256=digest(output/'fittings.png'), trials=records, crops=crops,
                  method='Matched original still projection and identical crop. ID alpha > 127 and RGB distance < 6.',
                  scope='Pixel counts cover full ID images. They measure visibility only, not lettering accuracy.')
    (output/'fittings.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for trial in TRIALS:
        parser.add_argument(trial, type=Path, help='Trial root containing model, review and detail-studio')
    parser.add_argument('output', type=Path, help='New output directory')
    args = parser.parse_args()
    compare([getattr(args, n) for n in TRIALS], args.output)
