---
title: Working with Images
description: Programmatic image manipulation in Python with Pillow, NumPy pixel arrays, ImageDraw, alpha masks, NEAREST vs LANCZOS scaling, and aoc_common.vis.grid_to_image.
main_img:
  name: Working with Images
  link: /assets/images/rgb_image.gif
tags: 
  - name: Pillow
    link: https://pillow.readthedocs.io/en/stable/
  - name: NumPy
    link: /python/numpy
  - name: Visualisations, Plots & Animations
    link: /python/visualisation
  - name: Reusable Code (aoc_common.vis)
    link: /python/reusable_code
  - name: ImageIO (Niche Video I/O)
    link: https://imageio.readthedocs.io/en/stable/
---
## Page Contents

- [Overview & Choosing an Image Library](#overview--choosing-an-image-library)
- [Why Pillow Is the Everyday Image Swiss Army Knife](#why-pillow-is-the-everyday-image-swiss-army-knife)
  - [Resizing (`NEAREST` vs `LANCZOS`) & Format Conversion](#resizing-nearest-vs-lanczos--format-conversion)
  - [Alpha Compositing, Masks & Overlays](#alpha-compositing-masks--overlays)
  - [Drawing Shapes & Text (`ImageDraw` and `ImageFont`)](#drawing-shapes--text-imagedraw-and-imagefont)
- [Fast Pixel Grids with `aoc_common.vis.grid_to_image`](#fast-pixel-grids-with-aoc_commonvisgrid_to_image)
- [Converting Between Pillow, NumPy, Matplotlib, and ImageIO](#converting-between-pillow-numpy-matplotlib-and-imageio)
  - [Pillow ↔ NumPy (`asarray` and `Image.fromarray`)](#pillow--numpy-asarray-and-imagefromarray)
  - [Zero-Overhead Matplotlib → Pillow (`buffer_rgba`)](#zero-overhead-matplotlib--pillow-buffer_rgba)
  - [ImageIO (Niche: Video Streams & MP4)](#imageio-niche-video-streams--mp4)

> **Looking for static charts, 3D plots, or Seaborn?** Head to [Visualisations & Plots](/python/visualisation). **Looking for GIFs, animated WebP, `FuncAnimation` MP4s, or Rich live terminal UIs?** See [Animations & Live Visualisations](/python/animations) — this page focuses specifically on **image manipulation, pixel buffers, and Pillow**.

## Overview & Choosing an Image Library

**Raster** images (PNG, JPEG, WebP, GIF) are 2D grids of pixels (unlike vector formats such as SVG, which store mathematical paths). How those pixels are held in memory depends on the library you use: **Pillow** works completely standalone with its own native `Image` buffer (dimensions reported as `(width, height)`), while **NumPy** (and **Matplotlib** on top of it) is simply a fast array representation — typically row-major `(height, width)` for grayscale, `(height, width, 3)` for RGB, or `(height, width, 4)` for RGBA (commonly `uint8` `0..255` or `float` `0.0..1.0`).

| Library | Best Used For | Pros | Cons / Caveats | When to Pick Over Alternatives |
| :--- | :--- | :--- | :--- | :--- |
| **Pillow** (`PIL.Image`, `ImageDraw`) | Loading, resizing, cropping, masking, format conversion, diagrams, and text overlays | Lightweight, works without NumPy, crisp `NEAREST` & `LANCZOS` scaling, built-in PNG/JPEG/WebP/GIF support | Slow for Python per-pixel loops; no axes or legends | Everyday image manipulation & pixel grids; pick over **ImageIO** for PNG/JPEG/GIF/WebP |
| **NumPy** (`ndarray`) | Fast vectorised pixel maths, colour lookup tables (`palette[grid]`), masking, thresholding | 50–100× faster than Python pixel loops; shared array format across Pillow, Matplotlib, and ImageIO | Pure data array — cannot save or display images by itself | Always pair with **Pillow** (`Image.fromarray`) instead of `Image.putdata()` loops |
| **`aoc_common.vis`** | Reusable `grid_to_image`, `figure_to_image`, and `FrameRecorder` | Accepts CSS3 colour names / hex strings, automatic `NEAREST` scaling, zero boilerplate | Thin wrapper over Pillow/NumPy | Default choice for turning 2D AoC grids into crisp images in this repo |
| **Matplotlib** (`pyplot`) | Scientific plots, coordinate axes, legends, colormaps, polygons | Publication-quality charts and coordinate systems | Heavier per frame than Pillow for raw pixel grids | Pick over **Pillow** whenever you need axes, ticks, or legends (see [Visualisations](/python/visualisation)) |
| **ImageIO** (`imageio.v3`) | Streaming raw NumPy frames straight to MP4 video, or reading frames from video files | Clean one-liner `iio.imwrite("out.mp4", frames, fps=24)` | Unnecessary for PNG/JPEG/GIF/WebP where Pillow already excels | **Niche:** pick over **Pillow** only for MP4/video streams |

All core image packages are pre-configured in `pyproject.toml`:

```bash
uv add pillow numpy matplotlib imageio
```

## Why Pillow Is the Everyday Image Swiss Army Knife

Beyond Advent of Code pixel grids, **Pillow** is the go-to library for everyday programmatic image manipulation in Python — and works completely standalone without NumPy.

### Resizing (`NEAREST` vs `LANCZOS`) & Format Conversion

Choosing the right resampling filter matters enormously:

- **`Image.Resampling.LANCZOS`:** Best for **photographs, illustrations, and hero banners** — smoothly blends pixels when downscaling to avoid jagged edges.
- **`Image.Resampling.NEAREST`:** Best for **pixel art and discrete AoC grids**. When you upscale a tiny 20×20 grid to 400×400 pixels, smooth filters like `BICUBIC` or `LANCZOS` blend neighbouring colours together into a blurry smudge. **Nearest-neighbour (`NEAREST`)** simply duplicates each source pixel into an exact `scale × scale` block with zero interpolation — keeping every cell edge razor sharp!

```python
from pathlib import Path
from PIL import Image

# Downscale a photo/banner cleanly to max 800px wide progressive JPEG
with Image.open(Path("hero_raw.png")) as img:
    rgb = img.convert("RGB")
    new_h = round(rgb.height * (800 / rgb.width))
    rgb.resize((800, new_h), Image.Resampling.LANCZOS).save(
        "hero.jpg", format="JPEG", quality=85, optimize=True, progressive=True
    )
```

### Alpha Compositing, Masks & Overlays

Pillow makes it trivial to cut circular avatars, add rounded corners, or layer transparent overlays onto a background (which you can also hand off to `ffmpeg` when superimposing a talking-head overlay onto a video):

```python
from PIL import Image, ImageDraw

with Image.open("portrait.jpg").convert("RGBA") as fg, Image.open("backdrop.png").convert("RGBA") as bg:
    size = min(fg.width, fg.height)
    fg = fg.crop((0, 0, size, size)).resize((200, 200), Image.Resampling.LANCZOS)

    # Create a circular alpha mask (0 = transparent, 255 = opaque)
    mask = Image.new("L", (200, 200), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 199, 199), fill=255)

    # Paste the circular portrait onto the backdrop at (24, 24)
    bg.paste(fg, (24, 24), mask=mask)
    bg.save("composited.png")
```

### Drawing Shapes & Text (`ImageDraw` and `ImageFont`)

`ImageDraw.Draw` + `textbbox()` (which replaced Pillow 9's removed `textsize()`) lets you stamp crisp counters, bounding boxes, and labels onto images or social-share cards:

```python
from PIL import Image, ImageDraw, ImageFont

def stamp_counter(image: Image.Image, step: int) -> None:
    """Draw a step counter in the bottom-right corner of a Pillow image."""
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=24)
    text = f"Step {step}"
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    text_w, text_h = right - left, bottom - top
    margin = 10
    draw.text(
        (image.width - text_w - margin, image.height - text_h - margin),
        text,
        font=font,
        fill="lightskyblue",
    )
```

## Fast Pixel Grids with `aoc_common.vis.grid_to_image`

> **Legacy pattern to avoid:** Older 2021 scripts flattened 2D grids in Python loops into `(r, g, b)` tuples and called `image.putdata(...)`. Using a NumPy lookup table + `Image.fromarray()` is 50–100× faster and far shorter.

[`src/aoc_common/vis.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/vis.py){:target="_blank"} wraps that fast NumPy → Pillow pipeline into `vis.grid_to_image(grid, palette, *, scale=1)`:

- Accepts a 2D NumPy array, an `ac.Grid`, or a plain `list[str]`.
- Uses Pillow's built-in `PIL.ImageColor.getrgb()` under the hood, so palette entries can be **standard CSS3 colour names** (`"midnightblue"`, `"darkorange"`, `"forestgreen"`), **hex strings** (`"#EA580C"`), or **`(r, g, b)` tuples**.
- Upscales automatically with `Image.Resampling.NEAREST` so every grid cell stays crisp.

```python
import aoc_common.aoc_commons as ac
import aoc_common.vis as vis

grid = ac.Grid.from_text("#####\n#S..#\n#.#.#\n#..E#\n#####")
palette = {
    "#": "midnightblue",
    ".": "whitesmoke",
    "S": "forestgreen",
    "E": "#EA580C",
}

img = vis.grid_to_image(grid, palette, scale=32)
img.save("output/maze.png")
```

*(To turn a sequence of rendered grids or Matplotlib plots into an animated WebP, GIF, or MP4 with `vis.FrameRecorder`, see [Animations & Live Visualisations](/python/animations#fast-grid--figure-animations-with-aoc_commonvisframerecorder).)*

## Converting Between Pillow, NumPy, Matplotlib, and ImageIO

Because no single Python library does *everything* best, image pipelines often hand pixel data across library boundaries. Here is **when and why** you would make each conversion, and the cleanest way to do it.

### Pillow ↔ NumPy (`asarray` and `Image.fromarray`)

**When & why:**
- **Pillow → NumPy (`np.asarray(pil_img)`):** When you loaded an image with Pillow and want fast vectorised pixel maths — e.g. thresholding brightness, inverting channels, masking regions, or feeding pixels into Matplotlib's `ax.imshow()`.
- **NumPy → Pillow (`Image.fromarray(arr)`):** When you computed a 2D grid or RGB array in NumPy and want crisp `NEAREST` upscaling, text overlays via `ImageDraw`, or direct export to PNG, JPEG, GIF, or WebP.

Converting between the two is instant and lossless — just remember Pillow reports `(width, height)` while NumPy arrays are row-major `(height, width, 3)`:

```python
import numpy as np
from PIL import Image

# Pillow -> NumPy (height, width, 3) uint8
arr = np.asarray(pil_img)
print(arr.shape, arr.dtype)  # e.g. (225, 400, 3) uint8

# NumPy -> Pillow (Pillow infers RGB automatically from (H, W, 3) uint8)
back_to_pil = Image.fromarray(arr)
```

### Zero-Overhead Matplotlib → Pillow (`buffer_rgba`)

**When & why:** Use this when your frame *needs* Matplotlib features (coordinate axes, legends, polygons, or LaTeX labels), and you want to hand that rendered figure to Pillow or `FrameRecorder` without writing temporary PNGs to disk or running `ffmpeg`.

> **Legacy pattern to avoid:** Older snippets saved every Matplotlib frame into a `BytesIO` buffer with `plt.savefig(frame, format="png")` and re-opened it with `Image.open(frame)`. That wastes CPU compressing and decompressing PNGs on every single frame!

Instead, read the rendered pixel buffer directly (wrapped for you in `vis.figure_to_image(fig, close=True)`):

```python
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

fig, ax = plt.subplots()
ax.plot([0, 1, 2], [0, 1, 4])

fig.canvas.draw()
pil_frame = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
plt.close(fig)  # Always close figures created inside loops!
```

### ImageIO (Niche: Video Streams & MP4)

**When & why:** While my early 2021–2022 scripts used `imageio` for GIFs, **Pillow already handles PNG, JPEG, GIF, and animated WebP natively** with better palette control (`Image.Palette.ADAPTIVE`). Today, reach for `imageio.v3` only when you have a long simulation (> 100 frames) or smooth 3D frames that would bloat as a GIF and want to stream `(H, W, 3)` NumPy frames straight to **H.264 MP4** (or read frames back out of a video file):

```python
import imageio.v3 as iio

# Stream a list of (H, W, 3) uint8 NumPy arrays straight to MP4 (requires ffmpeg):
iio.imwrite("output/simulation.mp4", rgb_frames, fps=24)
```
