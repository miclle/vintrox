"""Compare manual loop edges to final opaque CAD masks with real occlusion."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

from study_drone_source_registration import initial_pose
from study_drone_still_focal import project


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def boundary(folder, frame, side):
    manifest = json.loads((folder/'object-id-manifest.json').read_text())
    item = next(i for i in manifest['images'] if i['view'] == f'video-{frame//30:02d}')
    path = folder/item['path']
    assert digest(path) == item['sha256']
    rgba = np.asarray(Image.open(path).convert('RGBA'))
    distance, index = cKDTree([o['rgb'] for o in manifest['objects']]).query(rgba[:, :, :3].reshape(-1, 3))
    name = 'UnderbodyLoop1' if side == 1 else 'UnderbodyLoop0'
    family = np.asarray([o['name'] == name for o in manifest['objects']])
    mask = family[index].reshape(rgba.shape[:2]) & (distance.reshape(rgba.shape[:2]) < 6) & (rgba[:, :, 3] > 127)
    edge = mask ^ ndimage.binary_erosion(mask)
    y, x = np.nonzero(edge)
    assert len(x)
    return manifest, mask, np.column_stack([x, y])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--work-dir', type=Path,
                        help='Directory containing rebuilt meshes.json and video-ids, also used for output')
    parser.add_argument('--baseline-ids', type=Path, help='Include baseline ID renders in the comparison')
    parser.add_argument('--baseline', type=Path, help='Baseline FCStd; defaults to v69')
    parser.add_argument('--previous-ids', type=Path, help='Include the previous v81 ID renders')
    args = parser.parse_args()
    if args.baseline and not args.baseline_ids:
        parser.error('--baseline requires --baseline-ids')
    candidate = args.candidate
    work_dir = args.work_dir or candidate
    root = Path(__file__).resolve().parents[1]
    baseline = args.baseline or root/'cad/drone-concept/comparison/v69-underbody-loop-radius2p2/candidate.FCStd'
    fit = json.loads((candidate/'path-fit.json').read_text())
    camera_path = candidate/'video-comparison/cameras.json'
    cameras = json.loads(camera_path.read_text())
    assert digest(camera_path) == fit['camera_config_sha256']
    model_hash = digest(candidate/'candidate.FCStd')
    mesh = json.loads((work_dir/'meshes.json').read_text())
    if mesh['fcstd_sha256'] != model_hash:
        raise ValueError('Mesh does not match candidate FCStd')
    screen = np.asarray(next(o['vertices'] for o in mesh['objects'] if o['name'] == 'ScreenPanel210x160x2'))
    sources = []
    if args.baseline_ids:
        sources.append(('baseline' if args.baseline else 'v69', args.baseline_ids, digest(baseline)))
    if args.previous_ids:
        sources.append(('v81', args.previous_ids,
                        digest(root/'cad/drone-concept/comparison/v81-smooth-loop-radius5/candidate.FCStd')))
    label = 'v82' if args.baseline_ids and not args.baseline else 'candidate'
    sources.append((label, work_dir/'video-ids', model_hash))
    records, rows = [], []
    for obs in fit['fitted']:
        frame, side = obs['source_frame'], obs['side']
        reference = Image.open(candidate/'video-comparison/reference-frames'/f'frame-{frame//30+1:02d}.png').convert('RGB')
        xy = np.asarray(obs['reference_px'])
        pose = next(item for item in cameras['views'] if item['source_frame'] == frame)
        size = pose.get('resolution', cameras['resolution'])
        focal = pose['lens_mm'] / pose['sensor_width_mm'] * size[0]
        span = float(np.ptp(project(screen, initial_pose(pose), focal, size)[:, 0]))
        box = (int(xy[:, 0].min())-18, int(xy[:, 1].min())-18,
               int(xy[:, 0].max())+18, int(xy[:, 1].max())+18)
        row = Image.new('RGB', (480*len(sources), 360), (20, 20, 20))
        draw = ImageDraw.Draw(row)
        measurements = []
        for i, (label, folder, expected) in enumerate(sources):
            manifest, mask, points = boundary(folder, frame, side)
            assert manifest['fcstd_sha256'] == expected
            assert manifest['camera_config_sha256'] == digest(camera_path)
            distances, index = cKDTree(points).query(xy)
            item = next(i for i in manifest['images'] if i['view'] == f'video-{frame//30:02d}')
            rgba = np.asarray(Image.open(folder/item['path']).convert('RGBA'))
            sampled = rgba[xy[:, 1], xy[:, 0]]
            color_distance, object_index = cKDTree([o['rgb'] for o in manifest['objects']]).query(sampled[:, :3])
            owners = [manifest['objects'][int(j)]['name'] if a[3] > 127 and d < 6 else 'background'
                      for a, d, j in zip(sampled, color_distance, object_index)]
            data = {'model': label, 'fcstd_sha256': expected,
                    'id_manifest_sha256': digest(folder/'object-id-manifest.json'),
                    'rms_px': float(np.sqrt(np.mean(distances**2))),
                    'max_px': float(max(distances)), 'distance_px': distances.tolist(),
                    'max_fraction_projected_screen_width': float(max(distances)/span),
                    'visible_object_at_observation': owners,
                    'nearest_visible_boundary_px': points[index].tolist()}
            measurements.append(data)
            rgb = np.asarray(reference).copy()
            rgb[mask] = (.5*rgb[mask]+.5*np.asarray([255, 60, 60])).astype('uint8')
            im = Image.fromarray(rgb)
            d = ImageDraw.Draw(im)
            for x, y in xy:
                d.ellipse((x-1, y-1, x+1, y+1), fill=(0, 255, 255))
            crop = im.crop(box)
            crop.thumbnail((450, 310))
            scale = min(450/crop.width, 310/crop.height)
            crop = crop.resize((int(crop.width*scale), int(crop.height*scale)))
            row.paste(crop, (i*480, 38))
            draw.text((i*480+4, 5), f'{label} frame {frame} side {side}: RMS {data["rms_px"]:.2f}px', fill='white')
        rows.append(row)
        records.append({'source_frame': frame, 'side': side, 'reference_px': xy.tolist(),
                        'projected_screen_horizontal_span_px': span, 'measurements': measurements})
    board = Image.new('RGB', (480*len(sources), len(rows)*360))
    for i, row in enumerate(rows):
        board.paste(row, (0, i*360))
    board.save(work_dir/'visible-loop-edges.png')
    report = {'fcstd_sha256': model_hash,
              'fit_sha256': digest(candidate/'path-fit.json'), 'camera_config_sha256': digest(camera_path),
              'script_sha256': digest(Path(__file__)), 'views': records,
              'method': 'nearest observed pixels to per-loop opaque visible mask boundary; fixed cameras',
              'limitations': ['manual uncertain dark-material edge observations, same data as fitting',
                             'opaque ID boundaries include occlusion edges and hidden-root boundaries',
                             'observation-to-CAD distances only; no complete contour or held-out acceptance',
                             'mask attribution is approximate at antialiasing and transparency',
                             'original whole-model IoU and segmentation remain unchanged']}
    (work_dir/'visible-loop-edges.json').write_text(json.dumps(report, indent=2)+'\n')
    print([(r['source_frame'], r['side'], [(m['model'], m['rms_px'], m['max_fraction_projected_screen_width']) for m in r['measurements']]) for r in records])


if __name__ == '__main__':
    main()
