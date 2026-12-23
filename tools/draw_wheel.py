"""Draws tools/ui_icons/lucky_wheel.svg: one flat slice per prize of Hud.Wheel, as wide as its Wide.

The small chances are drawn wider than they are, so that their prize can be seen; the odds are written on the slices.
If you change a Wide in Shared.Config.Hud, change WIDE here too, run this and ui_icons/render.sh, upload
icons/lucky_wheel.png as an Image asset, put its id on Spinner in MainHUD.Windows.WheelWindow, and set the
Spinner's "Wide" attribute. The places of its Segments follow by themselves (PanelController).
"""
import math
from pathlib import Path

WIDE = [5.5, 17.5, 11.5, 17, 9.5, 11.5, 11.5, 16]  # clockwise; the middle of the first one is at the top
COLORS = ["#ff4fd0", "#f0283c", "#ff8a1e", "#2fc24a", "#a03cf0", "#14bdb4", "#ffc21f", "#2f86f6"]
INK, EDGE = "#12101c", 458


def point(degrees):
    turn = math.radians(degrees)
    return f"{512 + EDGE * math.sin(turn):.1f},{512 - EDGE * math.cos(turn):.1f}"


parts = [f'<circle cx="512" cy="512" r="{r}" fill="{c}"/>' for r, c in ((509, INK), (499, "#fff"), (466, INK))]
start = -WIDE[0] / sum(WIDE) * 180
for wide, color in zip(WIDE, COLORS):
    end = start + wide / sum(WIDE) * 360
    parts.append(f'<path d="M512,512 L{point(start)} A{EDGE},{EDGE} 0 0 1 {point(end)} Z" fill="{color}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
    start = end
parts += [f'<circle cx="512" cy="512" r="{r}" fill="{c}"/>' for r, c in ((52, INK), (32, "#ffc834"))]
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">\n' + "\n".join(parts) + "\n</svg>\n"
(Path(__file__).parent / "ui_icons" / "lucky_wheel.svg").write_text(svg, encoding="utf8", newline="\n")
