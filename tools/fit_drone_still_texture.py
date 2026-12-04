"""Estimate a diagnostic still camera using only video and photo texture correspondences."""
import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

from study_drone_source_registration import digest, initial_pose
from study_drone_still_focal import basis, project


def orbit_projection(anchor, frame, width, height):
    target = np.array(anchor['target_mm'])
    angle = np.radians(-1.2 * (frame - anchor['source_frame']))
    c, s = np.cos(angle), np.sin(angle)
    rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    eye = target + rotation @ (np.array(anchor['eye_mm']) - target)
    toward, right, up = basis(initial_pose(dict(anchor, eye_mm=eye.tolist())))
    axes = np.stack([right, -up, -toward])
    focal = width * anchor['lens_mm'] / anchor['sensor_width_mm']
    intrinsics = np.array([[focal, 0, width/2], [0, focal, height/2], [0, 0, 1]])
    return intrinsics @ np.column_stack([axes, -axes @ eye])


def triangulate(matrices, observations):
    equations = []
    for frame, x, y in observations:
        matrix = matrices[frame]
        equations.extend([x * matrix[2] - matrix[0], y * matrix[2] - matrix[1]])
    _, _, vectors = np.linalg.svd(equations, full_matrices=False)
    return vectors[-1, :3] / vectors[-1, 3]


def residuals(matrices, observations, point):
    projected = np.stack([matrices[f] for f, _, _ in observations]) @ np.r_[point, 1]
    xy = np.array(observations)[:, 1:]
    return np.linalg.norm(projected[:, :2] / projected[:, 2:3] - xy, axis=1)


def reconstruct(points, matches, matrices):
    tracks = []
    occupied = set()
    for index, observations in sorted(matches.items(), key=lambda item: -len(item[1])):
        uv = np.array(points[index].pt)
        cell = tuple((uv // 15).astype(int))
        if cell in occupied or len(observations) < 4:
            continue
        best = []
        for a, b in combinations(observations, 2):
            if b[0] - a[0] < 10:
                continue
            point = triangulate(matrices, [a, b])
            errors = residuals(matrices, observations, point)
            inliers = [obs for obs, error in zip(observations, errors) if error < 1.6]
            if len(inliers) > len(best):
                best = inliers
        if len(best) < 4 or best[-1][0] - best[0][0] < 10:
            continue
        point = triangulate(matrices, best)
        rms = np.sqrt(np.mean(residuals(matrices, best, point)**2))
        if rms <= 1.1:
            tracks.append(dict(uv=uv.tolist(), xyz=point.tolist(), observations=best, video_rms=rms))
            occupied.add(cell)
    return tracks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--view', choices=['still-03', 'still-04', 'still-05'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    folder = root / 'cad/drone-concept/comparison'
    orbit = json.loads((folder/'cameras.json').read_bytes())
    stills = json.loads((folder/'still-cameras.json').read_bytes())
    still = next(v for v in stills['views'] if v['name'] == args.view)
    video = root / 'references/alexander-shevchuk-drone/video-cam.mp4'
    source = root / still['source_image']
    if digest(video) != orbit['reference_video_sha256'] or digest(source) != still['source_sha256']:
        raise ValueError('Source hash differs from the reference cameras')
    # These intervals place each photograph between multiple known video poses.
    anchor_frame, frames = {
        'still-03': (240, range(221, 260, 2)),
        'still-04': (150, range(135, 176, 2)),
        'still-05': (60, range(39, 86, 2)),
    }[args.view]
    anchor = next(v for v in orbit['views'] if v['source_frame'] == anchor_frame)
    size = still['resolution']
    sift = cv2.SIFT_create(nfeatures=5000, contrastThreshold=.015)
    with Image.open(source) as image:
        reference = image.convert('L').resize(tuple(size), Image.Resampling.LANCZOS)
    points, descriptors = sift.detectAndCompute(np.asarray(reference), None)
    matches, matrices = defaultdict(list), {}
    matcher = cv2.BFMatcher()
    capture = cv2.VideoCapture(str(video))
    try:
        for frame in frames:
            capture.set(cv2.CAP_PROP_POS_FRAMES, frame)
            ok, pixels = capture.read()
            if not ok or list(pixels.shape[:2][::-1]) != orbit['resolution']:
                raise ValueError(f'Cannot read calibrated video frame {frame}')
            matrices[frame] = orbit_projection(anchor, frame, *orbit['resolution'])
            features, vectors = sift.detectAndCompute(cv2.cvtColor(pixels, cv2.COLOR_BGR2GRAY), None)
            for first, second in matcher.knnMatch(descriptors, vectors, k=2):
                if first.distance < .66 * second.distance:
                    matches[first.queryIdx].append((frame, *features[first.trainIdx].pt))
    finally:
        capture.release()
    tracks = reconstruct(points, matches, matrices)
    xy = np.array([track['uv'] for track in tracks])
    world = np.array([track['xyz'] for track in tracks])
    train = (xy[:, 0]//100 + xy[:, 1]//100) % 2 == 0
    if train.sum() < 6 or not (~train).any():
        raise ValueError('Insufficient correspondences for fitting and independent evaluation')
    start = np.r_[initial_pose(still), size[0] * still['lens_mm'] / still['sensor_width_mm']]

    def offsets(q):
        return project(world, q[:6], q[6], size) - xy

    fit_tracks = train.copy()
    if args.view == 'still-05':
        # Repeated grille patterns produce false matches. Use the rough camera
        # to screen fitting tracks and keep every spatially held-out track.
        fit_tracks &= np.linalg.norm(offsets(start), axis=1) < 25
        if fit_tracks.sum() < 6:
            raise ValueError('Insufficient nearby texture matches for fixed-focal fitting')
        def fixed_focal(pose):
            return np.r_[pose, start[6]]
        result = least_squares(lambda pose: offsets(fixed_focal(pose))[fit_tracks].ravel(),
                               start[:6], loss='soft_l1', f_scale=2)
        q = fixed_focal(result.x)
    else:
        result = least_squares(lambda q: offsets(q)[fit_tracks].ravel(), start,
                               loss='soft_l1', f_scale=1.5,
                               bounds=([-5500]*3 + [-360, -89, -30, 800],
                                       [5500]*3 + [360, 89, 30, 9000]), max_nfev=1500)
        q = result.x
    if not result.success:
        raise RuntimeError(result.message)
    toward, _, _ = basis(q[:6])
    camera = dict(still, eye_mm=q[:3].tolist(), target_mm=(q[:3]-1000*toward).tolist(),
                  roll_degrees=q[5], lens_mm=q[6]*still['sensor_width_mm']/size[0])
    camera['score_interpretation'] = 'Reference-texture diagnostic camera'
    report = dict(tracks=tracks, train=train.tolist(), base=start.tolist(), diagnostic=q.tolist(),
                  base_error=np.linalg.norm(offsets(start), axis=1).tolist(),
                  diagnostic_error=np.linalg.norm(offsets(q), axis=1).tolist(), camera=camera,
                  source_sha256=still['source_sha256'], video_sha256=orbit['reference_video_sha256'],
                  orbit_sha256=digest(folder/'cameras.json'), opencv=cv2.__version__)
    if args.view == 'still-05':
        report.update(fit_tracks=fit_tracks.tolist(), fixed_focal_px=float(start[6]),
                      fitting_track_max_initial_error_px=25)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/'registration.json').write_text(json.dumps(report, indent=2) + '\n')
    (args.output/'cameras.json').write_text(json.dumps(dict(stills, views=[camera],
        status='Reference-texture diagnostic camera'), indent=2) + '\n')


if __name__ == '__main__':
    main()
