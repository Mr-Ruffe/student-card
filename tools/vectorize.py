"""Vectorize a raster image (PNG/JPG) into an SVG using vtracer.

Examples:
  python tools/vectorize.py logo.png                      # colour -> logo.svg
  python tools/vectorize.py logo.png public/my-logo.svg --mono
  python tools/vectorize.py logo.png --mono --color "#111" --threshold 140
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

import vtracer
from PIL import Image

WHITES = {"#ffffff", "#fefefe", "#fdfdfd"}


def prepare(src, dst, max_size, mono, threshold, invert):
    """Flatten transparency onto white, upscale small images, optionally threshold."""
    img = Image.open(src).convert("RGBA")
    bg = Image.new("RGBA", img.size, "white")
    img = Image.alpha_composite(bg, img).convert("RGB")
    longest = max(img.size)
    if longest < max_size:
        f = max_size / longest
        img = img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
    if mono:
        g = img.convert("L")
        img = g.point(lambda p: 255 if (p > threshold) != invert else 0).convert("RGB")
    img.save(dst)


def post_process(svg_path, mono, color, remove_bg):
    """Mono: keep only the dark shapes in one colour. Colour: drop the white background."""
    text = svg_path.read_text(encoding="utf-8")
    header = re.search(r"<svg[^>]*>", text).group(0)
    wh = re.search(r'width="(\d+)" height="(\d+)"', header)
    if wh and "viewBox" not in header:
        header = header.replace("<svg", f'<svg viewBox="0 0 {wh.group(1)} {wh.group(2)}"', 1)
    paths = re.findall(r"<path[^>]*/>", text)
    kept = []
    for i, p in enumerate(paths):
        f = re.search(r'fill="(#[0-9a-fA-F]{6})"', p)
        is_white = bool(f) and f.group(1).lower() in WHITES
        if mono:
            if is_white:
                continue
            p = re.sub(r'fill="#[0-9a-fA-F]{6}"', f'fill="{color}"', p)
        elif remove_bg and i == 0 and is_white:
            continue
        kept.append(p)
    svg_path.write_text(header + "\n" + "\n".join(kept) + "\n</svg>\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="PNG/JPG/etc. to vectorize")
    ap.add_argument("output", type=Path, nargs="?", help="output .svg (default: next to input)")
    ap.add_argument("--mono", action="store_true", help="black/white trace, single-colour result (best for logos)")
    ap.add_argument("--color", default="#111111", help="fill colour for --mono output (default #111111)")
    ap.add_argument("--threshold", type=int, default=128, help="0-255 brightness cut-off for --mono (default 128)")
    ap.add_argument("--invert", action="store_true", help="trace the light parts instead of the dark ones (--mono)")
    ap.add_argument("--keep-bg", action="store_true", help="keep the white background shape in colour mode")
    ap.add_argument("--size", type=int, default=1024, help="upscale small inputs to this size before tracing")
    ap.add_argument("--speckle", type=int, default=4, help="ignore blobs smaller than N px (default 4)")
    ap.add_argument("--precision", type=int, default=6, help="colour precision 1-8 (colour mode, default 6)")
    ap.add_argument("--smooth", type=int, default=60, help="corner threshold in degrees; higher = smoother (default 60)")
    args = ap.parse_args()

    if not args.input.is_file():
        sys.exit(f"Not found: {args.input}")
    out = args.output or args.input.with_suffix(".svg")
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        prepared = Path(tmp) / "in.png"
        prepare(args.input, prepared, args.size, args.mono, args.threshold, args.invert)
        cfg = vtracer.Config(
            clustering="binary" if args.mono else "color-cluster",
            hierarchical="stacked",
            mode="spline",
            filter_speckle=args.speckle,
            color_precision=args.precision,
            corner_threshold=args.smooth,
            path_precision=2,
        )
        cfg.convert_file(str(prepared), str(out))
    post_process(out, args.mono, args.color, not args.keep_bg)
    print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
