# tools

## bw.py

Converts an image to black & white. Grayscale by default; `--threshold [0-255]` or `--dither` give pure 1-bit black/white. Also `--invert`, `--contrast`, `--size`.

```powershell
tools\.venv\Scripts\python.exe tools\bw.py photo.jpg
tools\.venv\Scripts\python.exe tools\bw.py logo.png logo_bw.png --threshold 140 --contrast
```

Tip: run `bw.py --threshold` first to check how a logo will look, then pass the same value to `vectorize.py --mono --threshold`.

## vectorize.py

Converts a raster image (PNG/JPG) to SVG using [vtracer](https://github.com/visioncortex/vtracer).

### Setup (once)

```powershell
python -m venv tools\.venv
tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
```

### Usage

```powershell
# Logo/icon: single colour, transparent background (best for replacing the icons in public/)
tools\.venv\Scripts\python.exe tools\vectorize.py my-logo.png public\nova-logo.svg --mono

# Same, but white fill (for dark backgrounds) and a different cut-off
tools\.venv\Scripts\python.exe tools\vectorize.py my-logo.png public\qr-icon.svg --mono --color "#fff" --threshold 150

# Multi-colour logo (white background removed)
tools\.venv\Scripts\python.exe tools\vectorize.py my-logo.png public\partner-wave.svg
```

Useful options: `--invert` (trace the light parts, e.g. a white logo on black), `--threshold`, `--speckle` (ignore small noise), `--smooth`, `--size`. Run with `--help` for all.

Tips: use a large, clean source image with good contrast. Output has a `viewBox`, so scale it with CSS (`height`/`width` on the `<img>`).
