from collections import Counter, defaultdict
import json
import sys
import math
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

study = Path(sys.argv[-2]).resolve()
package = Path('cad/drone-concept/comparison/v506-right-cheek-lower-edge')
work = Path(sys.argv[-1]).resolve()
config = json.loads((package/'dense-video-audit/cameras.json').read_text())
mesh = json.loads((work/'meshes.json').read_text())
manifest = json.loads((work/'dense-renders/render-manifest.json').read_text())
vertices, faces, names, ends = [], [], [], []
for obj in mesh.pop('objects'):
    name = obj['name']
    if name.startswith(tuple(manifest['excluded_added_support_prefixes'])):
        continue
    offset = len(vertices)
    vertices.extend(obj['vertices'])
    faces.extend(tuple(i+offset for i in face) for face in obj['faces'])
    names.append(name)
    ends.append(len(faces))
tree = BVHTree.FromPolygons(vertices, faces, all_triangles=True)
del vertices, faces
print('BVH built', ends[-1], flush=True)

scene = bpy.context.scene
scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
camera = bpy.data.cameras.new('DiagnosticCamera')
camera.type = 'PERSP'
cameras = []
for pose in config['views']:
    width, height = pose.get('resolution', config['resolution'])
    scene.render.resolution_x, scene.render.resolution_y = width, height
    eye = Vector(pose['eye_mm'])
    rotation = (Vector(pose['target_mm'])-eye).to_track_quat('-Z','Y').to_euler()
    rotation.rotate_axis('Z', math.radians(pose.get('roll_degrees', 0)))
    camera.lens = pose['lens_mm']
    camera.sensor_width = pose['sensor_width_mm']
    top_right, bottom_right, bottom_left, top_left = camera.view_frame(scene=scene)
    focal = -top_left.z*width/(top_right.x-top_left.x)
    cameras.append((eye, rotation.to_matrix(), focal, width, height))
fields = np.load(study/'fields.npy')
samples = json.loads((study/'samples.json').read_text())
rows = []
miss = 0
names = np.array(names)
for index, pixels in enumerate(samples):
    eye, rot, focal, width, height = cameras[index]
    for x,y in pixels:
        direction = rot @ Vector(((x+.5-width/2)/focal, (height/2-y-.5)/focal, -1))
        point, normal, face, distance = tree.ray_cast(eye, direction.normalized())
        if point is None:
            miss += 1
            continue
        source = fields[index,:,y,x]
        visits = []
        for step in (-3,-2,-1,1,2,3):
            neighbor = (index+step) % len(cameras)
            eye2, rot2, f2, w2, h2 = cameras[neighbor]
            delta = point-eye2
            local = rot2.transposed() @ delta
            col = int(np.floor(w2/2 - f2*local.x/local.z))
            row = int(np.floor(h2/2 + f2*local.y/local.z))
            if not (0 <= col < w2 and 0 <= row < h2):
                continue
            values = fields[neighbor,:,row,col]
            if values[0] <= 12:
                continue
            reach = delta.length
            location, _, _, _ = tree.ray_cast(eye2, delta.normalized(), reach-.25)
            if location is None:
                visits.append([neighbor, col, row, *map(int,values)])
        rows.append([index,x,y,str(names[np.searchsorted(ends,face,side='right')]), *point, *map(int,source), visits])
    if index % 10 == 0:
        print(index,len(rows),miss,flush=True)
(study/'rays.json').write_text(json.dumps(dict(misses=miss,records=rows)))
for channel in range(3):
    outside = [row for row in rows if row[7+channel]>12 and sum(v[3+channel]>12 for v in row[-1]) >= 2]
    print(channel,len(outside),Counter(row[3] for row in outside).most_common(20),flush=True)
