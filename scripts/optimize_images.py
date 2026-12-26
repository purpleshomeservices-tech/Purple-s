#!/usr/bin/env python3
"""Convert live-site originals to compressed WebP assets."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

SRC = Path("/tmp/originals")
OUT = Path("/workspace/assets")
META = Path("/workspace/assets/image-meta.json")

# Max edge lengths chosen for display size while staying sharp on retina.
SPECS = {
    "purples-logo.png": ("purples-logo.webp", 720, 82, True),
    "purples-christmas-lights-logo.png": ("purples-christmas-lights-logo.webp", 720, 82, True),
    "ben-owner.jpg": ("ben-owner.webp", 1200, 78, False),
    "walkway-before-after.png": ("walkway-before-after.webp", 1400, 76, False),
    "driveway-cleaning.png": ("driveway-cleaning.webp", 1400, 74, False),
    "google-review-jimmy.png": ("google-review-jimmy.webp", 1200, 78, False),
    "sidewalk-cleaning-progress.jpeg": ("sidewalk-cleaning-progress.webp", 1200, 74, False),
    "surface-cleaning-sidewalk.jpeg": ("surface-cleaning-sidewalk.webp", 1200, 74, False),
    "clean-residential-driveway.jpeg": ("clean-residential-driveway.webp", 1200, 74, False),
    "christmas-lights-porch-huntsville.jpg": ("christmas-lights-porch-huntsville.webp", 1400, 74, False),
    "christmas-lights-roofline-huntsville.jpg": ("christmas-lights-roofline-huntsville.webp", 1600, 74, False),
    "christmas-installation-6373.jpg": ("christmas-installation-6373.webp", 1400, 76, False),
    "christmas-installation-5643.jpg": ("christmas-installation-5643.webp", 1400, 76, False),
}


def fit(im: Image.Image, max_edge: int) -> Image.Image:
    im = ImageOps.exif_transpose(im)
    w, h = im.size
    scale = min(1.0, max_edge / max(w, h))
    if scale < 1.0:
        im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.Resampling.LANCZOS)
    return im


def save_webp(im: Image.Image, dest: Path, quality: int, keep_alpha: bool) -> None:
    if keep_alpha:
        if im.mode != "RGBA":
            im = im.convert("RGBA")
    else:
        if im.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", im.size, (255, 253, 249))
            rgba = im.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[-1])
            im = bg
        elif im.mode != "RGB":
            im = im.convert("RGB")
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "WEBP", quality=quality, method=6)


def compress_until(src_name: str, dest_name: str, max_edge: int, quality: int, keep_alpha: bool, limit: int = 200_000) -> dict:
    im = fit(Image.open(SRC / src_name), max_edge)
    dest = OUT / dest_name
    q = quality
    edge = max_edge
    while True:
        save_webp(im, dest, q, keep_alpha)
        size = dest.stat().st_size
        if size <= limit or (q <= 58 and edge <= 900):
            break
        if q > 58:
            q -= 4
        else:
            edge = int(edge * 0.9)
            im = fit(Image.open(SRC / src_name), edge)
            q = quality
    w, h = Image.open(dest).size
    return {"file": dest_name, "width": w, "height": h, "bytes": dest.stat().st_size, "source": src_name}


def make_favicon() -> dict:
    im = Image.open(SRC / "favicon.png").convert("RGBA")
    dest = Path("/workspace/favicon.png")
    im.save(dest, "PNG", optimize=True)
    webp = OUT / "favicon.webp"
    im.save(webp, "WEBP", quality=90, method=6)
    return {"file": "favicon.png", "width": im.size[0], "height": im.size[1], "bytes": dest.stat().st_size}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_og() -> dict:
    canvas = Image.new("RGB", (1200, 630), (62, 23, 111))
    photo = Image.open(OUT / "walkway-before-after.webp").convert("RGB")
    photo = ImageOps.fit(photo, (640, 630), Image.Resampling.LANCZOS, centering=(0.5, 0.45))
    canvas.paste(photo, (560, 0))

    overlay = Image.new("RGBA", (1200, 630), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for x in range(560, 700):
        alpha = int(255 * (1 - (x - 560) / 140))
        draw.line([(x, 0), (x, 630)], fill=(62, 23, 111, alpha))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(canvas)

    logo = Image.open(OUT / "purples-logo.webp").convert("RGBA")
    logo.thumbnail((280, 140), Image.Resampling.LANCZOS)
    # Place logo on a light rounded plate so it stays readable.
    plate = Image.new("RGBA", (logo.size[0] + 28, logo.size[1] + 20), (255, 253, 249, 235))
    canvas.paste(plate, (48, 42), plate)
    canvas.paste(logo, (62, 52), logo)

    title_font = load_font(46, bold=True)
    sub_font = load_font(26, bold=False)
    small_font = load_font(22, bold=True)
    draw.text((52, 230), "Driveway & Concrete", font=title_font, fill=(255, 255, 255))
    draw.text((52, 286), "Pressure Washing", font=title_font, fill=(255, 255, 255))
    draw.text((52, 360), "Huntsville, Alabama", font=sub_font, fill=(232, 214, 255))
    draw.rounded_rectangle((52, 430, 430, 492), radius=18, fill=(255, 248, 240))
    draw.text((74, 446), "Small driveways from $175", font=small_font, fill=(62, 23, 111))
    draw.text((52, 530), "(659) 215-9295", font=sub_font, fill=(255, 255, 255))

    jpg = OUT / "og-share.jpg"
    webp = OUT / "og-share.webp"
    quality = 82
    while True:
        canvas.save(jpg, "JPEG", quality=quality, optimize=True, progressive=True)
        if jpg.stat().st_size <= 200_000 or quality <= 60:
            break
        quality -= 4
    canvas.save(webp, "WEBP", quality=78, method=6)
    return {
        "file": "og-share.jpg",
        "width": 1200,
        "height": 630,
        "bytes": jpg.stat().st_size,
        "webp_bytes": webp.stat().st_size,
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for src, (dest, edge, quality, alpha) in SPECS.items():
        info = compress_until(src, dest, edge, quality, alpha)
        meta[dest] = info
        print(f"{dest:45} {info['width']:4}x{info['height']:<4} {info['bytes']:7} bytes")
    fav = make_favicon()
    meta["favicon.png"] = fav
    print(f"{'favicon.png':45} {fav['width']:4}x{fav['height']:<4} {fav['bytes']:7} bytes")
    og = make_og()
    meta["og-share.jpg"] = og
    print(f"{'og-share.jpg':45} {og['width']:4}x{og['height']:<4} {og['bytes']:7} bytes")
    META.write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main()
