"""Check whether fixed 3D points near a loop annotation project into the video masks."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

from compare_drone_reference import reference_mask
from study_drone_source_registration import initial_pose
from study_drone_still_focal import basis, project


def orbit_fields(config, video, directory):
    subprocess.run([
        'ffmpeg', '-v', 'error', '-i', str(video), '-vf', "select='not(mod(n,5))'",
        '-fps_mode', 'vfr', str(directory / 'frame-%02d.png'),
    ], check=True)
    width, height = config['resolution']
    poses = {view['source_frame']: view for view in config['views']}
    fields = []
    frames = sorted(directory.glob('frame-*.png'))
    if len(frames) != 60:
        raise ValueError('Expected 60 samples from the 300-frame turntable')
    for index, path in enumerate(frames):
        frame = 5 * index
        source = poses[frame - frame % 30]
        angle = np.deg2rad(-1.2 * (frame % 30))
        c, s = np.cos(angle), np.sin(angle)
        rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        target = np.asarray(source['target_mm'])
        eye = target + rotation @ (np.asarray(source['eye_mm']) - target)
        camera = initial_pose(dict(source, eye_mm=eye.tolist()))
        focal = source['lens_mm'] * max(width, height) / source['sensor_width_mm']
        with Image.open(path) as image:
            if image.size != (width, height):
                raise ValueError('Source frame and camera resolutions differ')
            mask = reference_mask(np.asarray(image.convert('RGB')))
        fields.append((camera, focal, distance_transform_edt(~mask).astype(np.float32)))
    return fields


def sample_points(xy, radius, camera, focal, size):
    width, height = size
    limit = int(radius)
    dy, dx = np.mgrid[-limit:limit+1, -limit:limit+1]
    inside = dx**2 + dy**2 <= radius**2
    x, y = xy[0] + dx[inside], xy[1] + dy[inside]
    toward, right, up = basis(camera)
    rays = -toward + ((x[:, None] + .5 - width/2) * right
                      - (y[:, None] + .5 - height/2) * up) / focal
    depths = np.arange(860., 1351.)
    points = (camera[:3] + depths[None, :, None] * rays[:, None, :]).reshape(-1, 3)
    lower, upper = [-165, 20, -32], [165, 206, 88]
    return points[np.all((points > lower) & (points < upper), axis=1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    camera_file = args.package / 'video-comparison/cameras.json'
    config = json.loads(camera_file.read_text())
    video = Path(__file__).resolve().parents[1] / 'references/alexander-shevchuk-drone/video-cam.mp4'
    if hashlib.sha256(video.read_bytes()).hexdigest() != config['reference_video_sha256']:
        raise ValueError('Source video differs from the archived camera input')
    source = json.loads((args.package / 'loop-outlier-rays.json').read_text())
    camera_hash = hashlib.sha256(camera_file.read_bytes()).hexdigest()
    if camera_hash != source['camera_config_sha256']:
        raise ValueError('Loop observations and fixed cameras differ')
    with TemporaryDirectory() as directory:
        fields = orbit_fields(config, video, Path(directory))
    width, height = config['resolution']
    frames = {v['name']: v['source_frame'] for v in config['views']}
    records = []
    for mark in source['records']:
        frame = frames[mark['view']]
        camera, focal, _ = fields[frame // 5]
        points = sample_points(mark['reference_px'], mark['tolerance_px'], camera, focal, (width, height))
        if not len(points):
            raise ValueError(f'No depth samples for {mark}')
        counts = np.zeros((len(points), 3), dtype=np.int16)
        for pose, lens, distance in fields:
            pixels = np.floor(project(points, pose, lens, (width, height))).astype(int)
            x, y = pixels.T
            inside = (x >= 0) & (x < width) & (y >= 0) & (y < height)
            errors = np.full(len(points), np.inf)
            errors[inside] = distance[y[inside], x[inside]]
            counts += errors[:, None] > [1, 3, 5]
        records.append(dict(frame=frame, reference_px=mark['reference_px'], tolerance_px=mark['tolerance_px'],
                            sampled_points=len(points), min_frames_outside=counts.min(axis=0).tolist()))
    report = dict(camera_sha256=camera_hash, video_sha256=config['reference_video_sha256'],
                  frame_stride=5, depth_range_mm=[860, 1350], depth_step_mm=1, pixel_bands=[1, 3, 5],
                  bounds_mm=[[-165, 20, -32], [165, 206, 88]], records=records)
    args.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
