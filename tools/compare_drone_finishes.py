"""Measure full-frame colour changes under two shared lighting rigs.

Both sets use the same ten unwarped video cameras and the same saved CAD.
The RGB comparison is independent of the silhouette and local measurements.
"""
import argparse
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

from compare_drone_reference import extract_video_frames
from verify_drone_current_delivery import digest, read, require

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT/'cad/comparison'
BEFORE = 'bad19f06c656acdcf6f0b05ae8e6c048921be77e331bed36485189ce4b027d20'
# Top left in the original 940 x 800 frames. No resampling or registration.
CROPS = {30: (180, 392), 60: (139, 301), 120: (222, 274),
         180: (281, 301), 210: (216, 364), 270: (230, 333)}
WIDTH, HEIGHT = 480, 258


def load_renders(folder, material, cameras):
    manifest = read(folder/'render-manifest.json')
    official = read(PKG/'video-comparison/render-manifest.json')
    for key in ('fcstd_sha256', 'camera_config_sha256', 'renderer_script_sha256',
                'rendered_cad_objects', 'excluded_cad_objects', 'added_artwork', 'mesh_validation_repairs'):
        require(manifest[key] == official[key], 'Render differs from fixed input: '+key)
    require(manifest['surface_pass'] == 'studio' and manifest['compute_device'] == 'METAL'
            and manifest['material_script_sha256'] == material
            and manifest['camera_config_sha256'] == digest(cameras), 'Unexpected lighting or camera')
    rendered = {}
    for row in manifest['images']:
        path = folder/row['path']
        require(path.name == row['view']+'.png' and digest(path) == row['sha256'], 'Invalid render image')
        rendered[row['view']] = path
    require(len(rendered) == len(manifest['images']) == 10, 'Expected ten unique renders')
    return rendered


def on_black(path):
    with Image.open(path) as im:
        require(im.size == (940, 800), 'Expected original resolution')
        black = Image.new('RGBA', im.size, (0, 0, 0, 255))
        return Image.alpha_composite(black, im.convert('RGBA')).convert('RGB')


def rgb_error(reference, image):
    return float(np.abs(np.array(image, dtype=np.int16)-np.array(reference, dtype=np.int16)).mean())


def compare(before, after, output):
    camera = PKG/'video-comparison/cameras.json'
    config = read(camera)
    video = ROOT/'references/alexander-shevchuk-drone/video-cam.mp4'
    require(digest(video) == config['reference_video_sha256'], 'Video differs from camera fit')
    current = digest(ROOT/'tools/drone_materials.py')
    old = load_renders(before, BEFORE, camera)
    new = load_renders(after, current, camera)
    output.mkdir()
    board = Image.new('RGB', (3*(WIDTH+12)+24, 107+len(CROPS)*(HEIGHT+42)), '#11181c')
    draw = ImageDraw.Draw(board)
    draw.text((18, 12), 'VINTROX    /    SURFACE STUDY', font_size=29, fill='white')
    for i, heading in enumerate(('SOURCE VIDEO', 'PREVIOUS FINISH', 'SELECTED FINISH')):
        draw.text((18+i*(WIDTH+12), 61), heading, font_size=18, fill='#bfd2d5')
    rows = []
    with TemporaryDirectory() as tmp:
        decoded = extract_video_frames(video, config['views'], Path(tmp))
        for pose in config['views']:
            k, v = pose['source_frame'], pose['name']
            images = [on_black(p) for p in (decoded[k], old[v], new[v])]
            prior, final = [rgb_error(images[0], img) for img in images[1:]]
            row = dict(frame=k, before=prior, after=final)
            if k in CROPS:
                x, y = CROPS[k]
                top = 92+list(CROPS).index(k)*(HEIGHT+42)
                row['crop_xyxy'] = [x, y, x+WIDTH, y+HEIGHT]
                draw.text((18, top), f'FRAME {k:03d}     /     Full-frame RGB MAE   {prior:.2f}  to  {final:.2f}',
                          font_size=16, fill='#88d2c8')
                for i, image in enumerate(images):
                    board.paste(image.crop(row['crop_xyxy']), (18+i*(WIDTH+12), top+28))
            rows.append(row)
    board.save(output/'finishes.png', optimize=True)
    result = dict(method='RGB8 mean absolute channel difference over every pixel, render composited on black',
                  limitations='Same source video, geometry and cameras. Presentation only. No silhouette adjustment.',
                  fcstd_sha256=digest(ROOT/'cad/vintrox.FCStd'), video_sha256=digest(video),
                  camera_sha256=digest(camera), script_sha256=digest(Path(__file__)),
                  previous_material_sha256=BEFORE, material_sha256=current,
                  previous_render_manifest_sha256=digest(before/'render-manifest.json'),
                  render_manifest_sha256=digest(after/'render-manifest.json'),
                  board_sha256=digest(output/'finishes.png'), views=rows,
                  mean_before=mean(r['before'] for r in rows), mean_after=mean(r['after'] for r in rows))
    (output/'finishes.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result['mean_before'], result['mean_after'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path, help='Studio renders with the finish from commit 212e679')
    parser.add_argument('after', type=Path, help='Studio renders with the current finish')
    parser.add_argument('output', type=Path, help='New directory for the board and full-frame measurements')
    args = parser.parse_args()
    compare(args.before, args.after, args.output)
