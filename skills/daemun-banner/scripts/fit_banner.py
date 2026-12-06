#!/usr/bin/env python3
"""Crop a generated image to a banner aspect ratio and resize it.

  fit_banner.py IN OUT --size 1280x533 [--focus-x 0.5] [--focus-y 0.5] [--master] [--sharpen]
  fit_banner.py IN --size 1280x533 --preview-crop crop-check.png   # draw the crop box only

Presets for --size: wide (1280x533), std (600x400). Never overwrites existing files.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

PRESETS = {"wide": (1280, 533), "std": (600, 400)}


def parse_size(s):
    if s in PRESETS:
        return PRESETS[s]
    try:
        w, h = (int(v) for v in s.lower().split("x"))
        return w, h
    except ValueError:
        sys.exit(f"Bad --size {s!r}; use WxH or one of {', '.join(PRESETS)}")


def crop_box(iw, ih, tw, th, fx, fy):
    target = tw / th
    if iw / ih > target:  # too wide: trim sides
        cw, ch = round(ih * target), ih
    else:  # too tall: trim top/bottom
        cw, ch = iw, round(iw / target)
    left = min(max(round(fx * iw - cw / 2), 0), iw - cw)
    top = min(max(round(fy * ih - ch / 2), 0), ih - ch)
    return left, top, left + cw, top + ch


def letterbox_rows(img, threshold=6.0):
    """Return (top, bottom) rows of the content band between flat fill margins."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    fill = rgb.getpixel((2, 2))
    small = rgb.resize((min(w, 256), h))
    px = small.load()
    sw = small.width

    def row_diff(y):
        return sum(sum(abs(a - b) for a, b in zip(px[x, y], fill)) for x in range(sw)) / (sw * 3)

    top = next((y for y in range(h) if row_diff(y) > threshold), 0)
    bottom = next((y for y in range(h - 1, -1, -1) if row_diff(y) > threshold), h - 1) + 1
    return top, bottom


def save_new(img, path):
    path = Path(path)
    if path.exists():
        sys.exit(f"Refusing to overwrite {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    ext = path.suffix.lower()
    if ext in {".jpg", ".jpeg"}:
        img.convert("RGB").save(path, quality=92, optimize=True, subsampling=0)
    elif ext == ".webp":
        img.save(path, quality=92, method=6)
    else:
        img.save(path, optimize=True)
    print(f"saved {path} ({img.width}x{img.height})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path, nargs="?")
    ap.add_argument("--size", required=True)
    ap.add_argument("--focus-x", type=float, default=0.5)
    ap.add_argument("--focus-y", type=float, default=0.5)
    ap.add_argument("--master", action="store_true", help="Also save a 2x version (OUT-2x.ext) if the source allows")
    ap.add_argument("--sharpen", action="store_true", help="Light unsharp mask after downscaling")
    ap.add_argument("--letterbox", action="store_true", help="Detect flat top/bottom margins and crop within the content band")
    ap.add_argument("--band", help="TOP:BOTTOM rows of the banner strip, when content spills into the margins and --letterbox misdetects")
    ap.add_argument("--extend", action="store_true", help="If the band is shorter than the target ratio, repeat its top/bottom edge rows instead of trimming the sides (flat backgrounds only)")
    ap.add_argument("--preview-crop", type=Path, help="Write the source with the crop box drawn, then exit")
    args = ap.parse_args()

    tw, th = parse_size(args.size)
    src = Image.open(args.input)
    src = src.convert("RGBA") if src.mode in ("RGBA", "LA", "P") else src.convert("RGB")
    if args.letterbox or args.band:
        if args.band:
            top, bottom = (int(v) for v in args.band.split(":"))
        else:
            top, bottom = letterbox_rows(src)
        print(f"letterbox band: y={top}..{bottom} ({src.width}x{bottom - top}, ratio {src.width / (bottom - top):.2f})")
        band = src.crop((0, top, src.width, bottom))
        need = round(band.width * th / tw)
        if args.extend and need > band.height:
            # Band is too short for the target ratio: grow it by repeating its edge rows
            # (only for flat backgrounds) instead of trimming the sides.
            add = need - band.height
            up, down = add // 2, add - add // 2
            grown = Image.new(band.mode, (band.width, need))
            grown.paste(band, (0, up))
            grown.paste(band.crop((0, 0, band.width, 1)).resize((band.width, up)) if up else band.crop((0, 0, band.width, 0)), (0, 0))
            if down:
                grown.paste(band.crop((0, band.height - 1, band.width, band.height)).resize((band.width, down)), (0, up + band.height))
            print(f"extended band by {up}px top, {down}px bottom (edge rows repeated)")
            src, top, band = grown, 0, grown
        bx = crop_box(band.width, band.height, tw, th, args.focus_x, args.focus_y)
        box = (bx[0], bx[1] + top, bx[2], bx[3] + top)
    else:
        box = crop_box(src.width, src.height, tw, th, args.focus_x, args.focus_y)

    if args.preview_crop:
        prev = src.convert("RGB")
        shade = Image.new("RGB", prev.size, (0, 0, 0))
        mask = Image.new("L", prev.size, 140)
        ImageDraw.Draw(mask).rectangle(box, fill=0)
        prev = Image.composite(shade, prev, mask)
        d = ImageDraw.Draw(prev)
        d.rectangle(box, outline=(255, 40, 40), width=4)
        # 5% safe-zone guide inside the crop
        mx, my = (box[2] - box[0]) * 0.05, (box[3] - box[1]) * 0.05
        d.rectangle((box[0] + mx, box[1] + my, box[2] - mx, box[3] - my), outline=(40, 220, 255), width=2)
        save_new(prev, args.preview_crop)
        return
    if not args.output:
        sys.exit("OUTPUT is required unless --preview-crop is used")

    cropped = src.crop(box)
    scales = [(1, args.output)]
    if args.master:
        if cropped.width >= tw * 2:
            scales.append((2, args.output.with_name(f"{args.output.stem}-2x{args.output.suffix}")))
        else:
            print(f"note: source crop is {cropped.width}px wide; 2x master needs {tw * 2}px, skipped")
    for k, path in scales:
        out = cropped.resize((tw * k, th * k), Image.LANCZOS)
        if args.sharpen and k == 1:
            out = out.filter(ImageFilter.UnsharpMask(radius=0.8, percent=60, threshold=2))
        save_new(out, path)


if __name__ == "__main__":
    main()
