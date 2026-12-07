"""Convert an image to black & white (grayscale or pure 1-bit).

Examples:
  python tools/bw.py photo.jpg                       # grayscale -> photo_bw.jpg
  python tools/bw.py logo.png out.png --threshold    # pure black/white at 128
  python tools/bw.py logo.png --threshold 150 --invert
  python tools/bw.py scan.png --dither               # halftone-style 1-bit
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path, nargs="?", help="default: <input>_bw.<ext>")
    ap.add_argument("--threshold", nargs="?", const=128, type=int, metavar="0-255",
                    help="pure black/white using this cut-off (default 128 if given without a value)")
    ap.add_argument("--dither", action="store_true", help="pure black/white using Floyd-Steinberg dithering")
    ap.add_argument("--invert", action="store_true", help="swap black and white")
    ap.add_argument("--contrast", action="store_true", help="auto-stretch contrast before converting")
    ap.add_argument("--size", type=int, help="resize so the longest side is this many pixels")
    args = ap.parse_args()

    if not args.input.is_file():
        sys.exit(f"Not found: {args.input}")
    out = args.output or args.input.with_name(f"{args.input.stem}_bw{args.input.suffix}")

    img = Image.open(args.input).convert("RGBA")
    img = Image.alpha_composite(Image.new("RGBA", img.size, "white"), img).convert("L")
    if args.size:
        f = args.size / max(img.size)
        img = img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
    if args.contrast:
        img = ImageOps.autocontrast(img)
    if args.threshold is not None:
        t = args.threshold
        img = img.point(lambda p: 255 if p > t else 0)
    elif args.dither:
        img = img.convert("1").convert("L")
    if args.invert:
        img = ImageOps.invert(img)

    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".jpg", ".jpeg"):
        img.save(out, quality=92)
    else:
        img.save(out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
