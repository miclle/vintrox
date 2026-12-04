"""Estimate reference-video nozzle point depths with fixed orbit cameras."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

from compare_drone_reference import extract_video_frames
from study_drone_source_registration import initial_pose
from study_drone_still_focal import basis, project


OFFSETS = (-8, -6, -4, 4, 6, 8)
WINDOWS = (7, 9, 13)
DEPTHS = np.arange(860., 1351.)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def orbit_pose(pose, offset):
    """Interpolate the calibrated circular orbit at the source frame rate."""
    angle = np.deg2rad(-1.2 * offset)
    cosine, sine = np.cos(angle), np.sin(angle)
    rotation = np.array([[cosine, -sine, 0], [sine, cosine, 0], [0, 0, 1]])
    target = np.asarray(pose['target_mm'])
    eye = target + rotation @ (np.asarray(pose['eye_mm']) - target)
    return initial_pose(dict(pose, eye_mm=eye.tolist()))


def peak(scores):
    i = int(np.argmax(scores))
    return {
        'depth_mm': float(DEPTHS[i]),
        'correlation': float(scores[i]),
        'at_search_bound': i in (0, len(DEPTHS) - 1),
    }


def measure_pixel(pixel, pose, focal, size, source, neighbors):
    width, height = size
    outward, right, up = basis(pose)
    x, y = pixel
    ray = -outward + right * ((x + .5 - width / 2) / focal) - up * ((y + .5 - height / 2) / focal)
    points = pose[:3] + DEPTHS[:, None] * ray
    measurements = {}
    for window in WINDOWS:
        radius = window // 2
        dy, dx = np.mgrid[-radius:radius + 1, -radius:radius + 1]
        patch = source[y + dy, x + dx].ravel()
        centered = patch - patch.mean()
        if not np.any(centered):
            measurements[str(window)] = None
            continue
        shifts = (dx.ravel()[:, None] * right - dy.ravel()[:, None] * up) / focal
        samples = points[:, None, :] + DEPTHS[:, None, None] * shifts
        scores = []
        for camera, image in neighbors:
            pixels = project(samples.reshape(-1, 3), camera, focal, size) - .5
            cols, rows = pixels.T
            values = map_coordinates(image, [rows, cols], order=1, mode='constant', cval=np.nan)
            values = values.reshape(len(DEPTHS), -1)
            values -= values.mean(axis=1, keepdims=True)
            norm = np.linalg.norm(values, axis=1) * np.linalg.norm(centered)
            correlation = np.divide(values @ centered, norm,
                                    out=np.full(len(DEPTHS), np.nan), where=norm > 0)
            scores.append(correlation)
        scores = np.array(scores)
        averages = [part.mean(axis=0) for part in (scores, scores[:3], scores[3:])]
        if not all(np.isfinite(values).any() for values in averages):
            measurements[str(window)] = None
            continue
        estimates = {key: peak(np.where(np.isfinite(values), values, -np.inf))
                     for key, values in zip(('joint', 'earlier', 'later'), averages)}
        index = int(estimates['joint']['depth_mm'] - DEPTHS[0])
        measurements[str(window)] = {
            'source_luminance_std': float(patch.std()),
            'point_mm': points[index].tolist(),
            **estimates,
        }
    return measurements


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('cameras', 'video', 'observations', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(args.cameras.read_text())
    video_hash = digest(args.video)
    if video_hash != config['reference_video_sha256']:
        raise ValueError('Video differs from the calibrated source')
    poses = {pose['name']: pose for pose in config['views']}
    observations = [item for item in json.loads(args.observations.read_text())['views']
                    if item['view'] in poses]
    if not observations:
        raise ValueError('No observations match the video cameras')
    frames = sorted({poses[item['view']]['source_frame'] + offset
                     for item in observations for offset in (0, *OFFSETS)})
    requests = [{'name': f'frame-{frame}', 'source_frame': frame} for frame in frames]
    with TemporaryDirectory() as directory:
        paths = extract_video_frames(args.video, requests, Path(directory))
        images = {}
        for frame, path in paths.items():
            with Image.open(path) as image:
                images[frame] = np.asarray(image.convert('L'), dtype=float)
    records = []
    for item in observations:
        name = item['view']
        pose = poses[name]
        frame = pose['source_frame']
        size = pose.get('resolution', config['resolution'])
        focal = pose['lens_mm'] * size[0] / pose['sensor_width_mm']
        camera = orbit_pose(pose, 0)
        neighbors = [(orbit_pose(pose, offset), images[frame + offset]) for offset in OFFSETS]
        for pixel in item['reference_px']:
            x, y = pixel
            radius = max(WINDOWS) // 2
            if not (radius <= x < size[0] - radius and radius <= y < size[1] - radius):
                raise ValueError(f'Patch extends beyond the reference image: {name} {pixel}')
            measurements = measure_pixel(pixel, camera, focal, size, images[frame], neighbors)
            records.append({'view': name, 'source_frame': frame, 'reference_px': pixel,
                            'windows': measurements})
    report = {
        'camera_sha256': digest(args.cameras),
        'reference_video_sha256': video_hash,
        'observations_sha256': digest(args.observations),
        'script_sha256': digest(Path(__file__)),
        'orbit_degrees_per_frame': -1.2,
        'neighbor_frame_offsets': list(OFFSETS),
        'search_depth_mm': [float(DEPTHS[0]), float(DEPTHS[-1])],
        'depth_step_mm': 1,
        'method': 'Zero-mean normalized luminance correlation in patches projected at each axial depth',
        'limitations': ['Silhouette pixels can jump between surfaces as the camera turns.',
                        'Shadows, low contrast and reflections can bias the inferred depth.',
                        'Earlier/later and patch-size sensitivity use the same source video.'],
        'records': records,
    }
    args.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
