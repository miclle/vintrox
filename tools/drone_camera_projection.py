"""Project saved CAD points through the fixed Drone reference cameras."""

import math

import numpy as np


def initial_pose(pose):
    """Return the eye position and azimuth, elevation, and roll in degrees."""
    outward = np.array(pose['eye_mm']) - pose['target_mm']
    outward /= np.linalg.norm(outward)
    return np.r_[pose['eye_mm'], math.degrees(math.atan2(outward[1], outward[0])),
                 math.degrees(math.asin(outward[2])), pose.get('roll_degrees', 0)]


def _basis(pose):
    az, el, roll = np.radians(pose[3:6])
    toward = np.array([np.cos(az)*np.cos(el), np.sin(az)*np.cos(el), np.sin(el)])
    right = np.array([-np.sin(az), np.cos(az), 0])
    up = np.cross(toward, right)
    return toward, np.cos(roll)*right + np.sin(roll)*up, -np.sin(roll)*right + np.cos(roll)*up


def project(world, pose, focal, size):
    """Return pixel coordinates for world points using a focal length in pixels."""
    toward, right, up = _basis(pose)
    delta = world - pose[:3]
    depth = -(delta @ toward)
    return np.stack([size[0]/2 + focal*(delta @ right)/depth,
                     size[1]/2 - focal*(delta @ up)/depth], axis=1)
