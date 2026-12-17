"""Apply independently timed local deformations to layered illustrated shots."""
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image


def sample_poses(scenes, positions):
    tracks = [scene.get("motion", []) for scene in scenes]
    if not any(tracks):
        return [[] for _ in scenes]
    data = [{"tracks": track, "positions": position} for track, position in zip(tracks, positions)]
    script = Path(__file__).with_name("pose-timeline.cjs")
    result = subprocess.check_output(["node", str(script)], input=json.dumps(data), text=True)
    return json.loads(result)


class Region:
    """An ellipse with a solid center and a smooth, fixed outer edge."""

    def __init__(self, region, width, height):
        cx, cy, rx, ry = region
        if not 0 < cx < 1 or not 0 < cy < 1 or not 0 < rx <= .5 or not 0 < ry <= .5:
            raise ValueError("Motion regions use normalized center and positive radii.")
        cx, rx = cx*width, rx*width
        cy, ry = cy*height, ry*height
        l, r = max(0, int(cx-rx)-1), min(width, int(cx+rx)+2)
        t, b = max(0, int(cy-ry)-1), min(height, int(cy+ry)+2)
        self.bounds = l, t, r, b
        self.x, self.y = np.meshgrid(np.arange(l, r, dtype=np.float32),
                                     np.arange(t, b, dtype=np.float32))
        self.dx, self.dy = self.x-cx, self.y-cy
        distance = np.hypot(self.dx/rx, self.dy/ry)
        taper = np.clip((1-distance)/.66, 0, 1)
        self.weight = taper*taper*(3-2*taper)

    def displace(self, source, output, pose):
        x, y, degrees = pose
        angle = np.deg2rad(degrees)
        sine, cosine = np.sin(angle), np.cos(angle)
        moved_x = (cosine-1)*self.dx + sine*self.dy - x
        moved_y = (cosine-1)*self.dy - sine*self.dx - y
        l, t, r, b = self.bounds
        a = self.x + self.weight*moved_x
        bmap = self.y + self.weight*moved_y
        warped = cv2.remap(source, a.astype(np.float32), bmap.astype(np.float32),
                           cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        np.copyto(output[t:b, l:r], warped, where=(self.weight > 0)[:, :, None])


class CharacterMotion:
    def __init__(self, panel, tracks, poses):
        self.panel = panel
        self.poses = poses
        self.regions = [Region(track["region"], *panel.size) for track in tracks]
        self.source = np.array(panel) if tracks else None

    def frame(self, index):
        if not self.regions:
            return self.panel
        source = self.source
        for region, frames in zip(self.regions, self.poses):
            output = source.copy()
            region.displace(source, output, frames[index])
            source = output
        return Image.fromarray(source)
