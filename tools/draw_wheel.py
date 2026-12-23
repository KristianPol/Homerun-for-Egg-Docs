"""Draws icons/lucky_wheel.png: one slice per prize of Hud.Wheel, as wide as its chance.

If you change a Weight in Shared.Config.Hud, change WEIGHTS here too, run this, upload the picture as an
Image asset, put its id on Spinner in MainHUD.Windows.WheelWindow, and set the Spinner's "Weights" attribute.
"""
from pathlib import Path
import numpy as np
from PIL import Image

WEIGHTS = [1, 23, 10, 22, 4, 10, 10, 20]  # clockwise; the middle of the first one is at the top
COLORS = [  # inner, outer
    ("fff6d0", "ff5ad8"), ("ff4a50", "d81e30"), ("ff9a3c", "f56a14"), ("58d84a", "26a83a"),
    ("c050ff", "8a24dc"), ("3ce0d0", "12a8a4"), ("ffe04a", "f8b81c"), ("4ab4ff", "1f74e6"),
]
SIZE, SCALE = 1024, 2
N = SIZE * SCALE


def rgb(code):
    return np.array([int(code[i:i + 2], 16) for i in (0, 2, 4)], float)


y, x = np.mgrid[0:N, 0:N].astype(np.float32)
dx, dy = x - N / 2 + .5, y - N / 2 + .5
r = np.hypot(dx, dy) / (N / 2)  # 1 at the edge of the picture
turn = np.degrees(np.arctan2(dx, -dy))  # 0 at the top, clockwise
total = sum(WEIGHTS)
half = WEIGHTS[0] / total * 180
turn = (turn + half) % 360 - 0  # 0 where the first slice starts
picture = np.zeros((N, N, 4), np.float32)
start, edges = 0.0, []
for weight, (inner, outer) in zip(WEIGHTS, COLORS):
    end = start + weight / total * 360
    inside = (turn >= start) & (turn < end)
    mix = np.clip(r / .92, 0, 1)[..., None]
    picture[..., :3] = np.where(inside[..., None], rgb(inner) * (1 - mix) + rgb(outer) * mix, picture[..., :3])
    edges.append(start)
    start = end
ink = rgb("12101c")
for edge in edges:  # thin lines between the slices
    a = np.radians(edge - half)
    along, across = dx * np.sin(a) - dy * np.cos(a), dx * np.cos(a) + dy * np.sin(a)
    picture[(along > 0) & (np.abs(across) < 2.6 * SCALE)] = [*ink, 0]
picture[(r > .895)] = [*ink, 0]
picture[(r > .91) & (r < .975)] = [255, 255, 255, 0]
picture[r < .1] = [*ink, 0]
picture[r < .06] = [*rgb("ffc834"), 0]
picture[..., 3] = np.where(r < .995, 255, 0)
image = Image.fromarray(picture.astype("uint8"), "RGBA").resize((SIZE, SIZE), Image.LANCZOS)
image.save(Path(__file__).parent.parent / "icons" / "lucky_wheel.png")
