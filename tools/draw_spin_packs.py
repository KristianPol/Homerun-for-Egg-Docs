"""Draws icons/spins_2.png and icons/spins_5.png from the gold wheel in icons/spins_3.png."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ICONS = Path(__file__).parent.parent / "icons"
N = 1024
source = Image.open(ICONS / "spins_3.png").convert("RGBA").resize((N, N), Image.LANCZOS)
mask = Image.new("L", (N * 2, N * 2))
draw = ImageDraw.Draw(mask)
cx, cy, r = 510, 524, 263
draw.ellipse([2 * (cx - r), 2 * (cy - r), 2 * (cx + r), 2 * (cy + r)], fill=255)
draw.polygon([2 * v for v in (464, 238, 556, 238, 560, 300, 464, 300)], fill=255)
wheel = source.copy()
wheel.putalpha(mask.resize((N, N), Image.LANCZOS))
wheel = wheel.crop((cx - 300, cy - 300, cx + 300, cy + 300))


def background(inner, outer, ray):
    y, x = np.mgrid[0:N, 0:N]
    dx, dy = x - 512, y - 500
    far = np.clip(np.hypot(dx, dy) / 700, 0, 1)[..., None]
    base = np.array(inner) * (1 - far) + np.array(outer) * far
    rays = np.clip(np.sin(np.arctan2(dy, dx) * 14) * np.hypot(dx, dy) * .1 + .5, 0, 1)[..., None] * .45
    glow = np.clip(1 - np.hypot(dx, dy) / 520, 0, 1)[..., None] ** 1.3 * .7
    out = (base * (1 - rays) + np.array(ray) * rays) * (1 - glow) + np.array((255, 246, 200)) * glow
    image = Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")
    d, rng = ImageDraw.Draw(image), np.random.default_rng(7)
    for _ in range(30):
        px, py, s = *rng.integers(40, N - 40, 2), rng.integers(9, 26)
        q = s / 4
        d.polygon([(px, py - s), (px + q, py - q), (px + s, py), (px + q, py + q), (px, py + s), (px - q, py + q), (px - s, py), (px - q, py - q)], fill=(255, 250, 215, 255))
    return image


def words(text, top, bottom):
    font = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", 132)
    layer = Image.new("RGBA", (N, N))
    d = ImageDraw.Draw(layer)
    at = ((N - d.textlength(text, font=font)) / 2, 780)
    d.text((at[0], at[1] + 12), text, font=font, fill=(10, 14, 34, 150), stroke_width=22, stroke_fill=(10, 14, 34, 150))
    d.text(at, text, font=font, fill=(18, 20, 40), stroke_width=20, stroke_fill=(18, 20, 40))
    letters = Image.new("L", (N, N))
    ImageDraw.Draw(letters).text(at, text, font=font, fill=255)
    y0, y1 = letters.getbbox()[1], letters.getbbox()[3]
    mix = np.clip((np.arange(N) - y0) / (y1 - y0), 0, 1)[:, None, None]
    fill = np.broadcast_to(np.array(top) * (1 - mix) + np.array(bottom) * mix, (N, N, 3)).astype("uint8")
    layer.paste(Image.fromarray(fill).convert("RGBA"), (0, 0), letters)
    return layer


def pack(name, text, colors, places):
    image = background(*colors)
    for x, y, size in places:
        w = wheel.resize((size, size), Image.LANCZOS)
        shade = Image.new("RGBA", (N, N))
        shade.paste((20, 20, 60, 130), (x - size // 2, y - size // 2 + 14), w.getchannel("A"))
        image.alpha_composite(shade.filter(ImageFilter.GaussianBlur(12)))
        image.alpha_composite(w, (x - size // 2, y - size // 2))
    image.alpha_composite(words(text, (255, 248, 190), (255, 186, 40)))
    image.convert("RGB").resize((512, 512), Image.LANCZOS).save(ICONS / name)


pack("spins_2.png", "2 SPINS", ((70, 220, 170), (10, 130, 130), (150, 245, 200)), [(680, 400, 560), (350, 460, 650)])
pack("spins_5.png", "5 SPINS", ((255, 150, 70), (215, 50, 70), (255, 200, 110)), [(190, 350, 360), (834, 350, 360), (270, 540, 440), (754, 540, 440), (512, 450, 660)])
