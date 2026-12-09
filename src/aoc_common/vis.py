"""Lightweight image and animation helpers for Advent of Code visualisations.

Replaces repetitive per-pixel ``Image.putdata()`` loops and ``BytesIO`` PNG round-trips
with fast NumPy-backed Pillow rendering and a reusable :class:`FrameRecorder` supporting
optimised GIF, animated WebP, and H.264 MP4 export.

Typical usage::

    import aoc_common.vis as vis

    palette = {"#": (30, 41, 59), ".": (248, 250, 252), "O": (234, 88, 12)}
    recorder = vis.FrameRecorder()
    for step_grid in simulation_steps:
        recorder.add_grid(step_grid, palette, scale=12)
    recorder.save_webp("output/sim.webp", fps=10)
"""

import shutil
import subprocess
from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager, nullcontext
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import numpy as np
from PIL import Image, ImageColor

from aoc_common.aoc_commons import Grid

if TYPE_CHECKING:
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

RGB = tuple[int, int, int]
Colour = RGB | str
DEFAULT_BG: RGB = (15, 23, 42)  # Midnight slate fallback


def _save_status(message: str, *, enabled: bool) -> AbstractContextManager[Any]:
    """Return a Rich stderr spinner context when ``enabled`` is True, else a no-op context."""
    if not enabled:
        return nullcontext()
    from rich.console import Console

    return Console(stderr=True).status(message)


def _to_rgb(colour: Colour) -> RGB:
    """Resolve an ``(r, g, b)`` tuple, hex string (``'#EA580C'``), or CSS3 colour name to RGB."""
    if isinstance(colour, str):
        rgb = ImageColor.getrgb(colour)
        return (rgb[0], rgb[1], rgb[2])
    return (int(colour[0]), int(colour[1]), int(colour[2]))


def _palette_to_lut(palette: Sequence[Colour] | np.ndarray) -> np.ndarray:
    """Convert a sequence of RGB tuples / CSS colour strings or array into an ``(N, 3)`` ``uint8`` LUT."""
    if isinstance(palette, np.ndarray):
        return np.asarray(palette, dtype=np.uint8)
    return np.asarray([_to_rgb(c) for c in palette], dtype=np.uint8)


def _resize_if_wider(image: Image.Image, max_width: int | None) -> Image.Image:
    """Downscale ``image`` proportionally if its width exceeds ``max_width``."""
    if max_width is None or image.width <= max_width:
        return image
    new_height = max(1, round(image.height * (max_width / image.width)))
    return image.resize((max_width, new_height), Image.Resampling.LANCZOS)


def _rows_to_rgb(
    rows: Sequence[Sequence[Any]],
    palette: Mapping[Any, Colour] | Sequence[Colour] | np.ndarray,
    default_colour: Colour,
) -> np.ndarray:
    """Convert a 2D sequence of cell values into an ``(H, W, 3)`` ``uint8`` RGB array."""
    height = len(rows)
    if height == 0 or len(rows[0]) == 0:
        raise ValueError("grid must be non-empty")
    width = len(rows[0])

    if not isinstance(palette, Mapping):
        lut = _palette_to_lut(palette)
        return lut[np.asarray(rows, dtype=np.intp)]

    resolved = {k: _to_rgb(v) for k, v in palette.items()}
    rgb = np.full((height, width, 3), _to_rgb(default_colour), dtype=np.uint8)
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            colour = resolved.get(cell)
            if colour is not None:
                rgb[y, x] = colour
    return rgb


def grid_to_image(
    grid: np.ndarray | Grid[Any] | Sequence[Sequence[Any]],
    palette: Mapping[Any, Colour] | Sequence[Colour] | np.ndarray,
    *,
    scale: int = 1,
    default_colour: Colour = DEFAULT_BG,
) -> Image.Image:
    """Render a 2D grid directly into a crisp RGB :class:`PIL.Image.Image`.

    Uses NumPy array indexing rather than per-pixel ``Image.putdata()`` loops, then
    upscales with ``Image.Resampling.NEAREST`` so cell edges stay razor sharp.

    Args:
        grid: 2D NumPy array, :class:`aoc_common.Grid`, or sequence of rows (e.g. ``list[str]``).
        palette: Either a ``{cell_value: colour}`` mapping or an indexable colour lookup
            table for integer NumPy grids. Each colour may be an ``(r, g, b)`` tuple, a hex
            string (``"#EA580C"``), or any CSS3 colour name (``"midnightblue"``, ``"orange"``).
        scale: Integer pixel-magnification factor (must be ``>= 1``).
        default_colour: Fallback colour for cell values absent from a mapping palette.

    Returns:
        An ``RGB`` Pillow image of size ``(width * scale, height * scale)``.
    """
    if scale < 1:
        raise ValueError(f"scale must be >= 1, got {scale}")

    if isinstance(grid, np.ndarray):
        if grid.ndim != 2:
            raise ValueError(f"Expected a 2D NumPy array, got shape {grid.shape}")
        if not isinstance(palette, Mapping) and np.issubdtype(grid.dtype, np.integer):
            rgb = _palette_to_lut(palette)[grid]
        else:
            rgb = _rows_to_rgb(grid.tolist(), palette, default_colour)
    else:
        grid_array = getattr(grid, "array", None)
        rows: Sequence[Sequence[Any]] = grid_array if isinstance(grid_array, Sequence) else cast("Sequence[Sequence[Any]]", grid)
        rgb = _rows_to_rgb(rows, palette, default_colour)

    img = Image.fromarray(rgb)
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    return img


def figure_to_image(fig: "Figure", *, close: bool = False) -> Image.Image:
    """Capture a Matplotlib :class:`~matplotlib.figure.Figure` directly as an RGB Pillow image.

    Reads pixels straight from ``fig.canvas.buffer_rgba()`` without intermediate
    ``BytesIO`` PNG encoding/decoding. Set ``close=True`` inside loops to avoid
    leaking Matplotlib figure memory.
    """
    canvas = cast("FigureCanvasAgg", fig.canvas)
    canvas.draw()
    rgba = np.asarray(canvas.buffer_rgba())
    img = Image.fromarray(rgba).convert("RGB")
    if close:
        import matplotlib.pyplot as plt

        plt.close(fig)
    return img


class FrameRecorder:
    """Collect RGB frames in memory and export optimised GIF, animated WebP, or MP4.

    Modern, self-contained replacement for ad-hoc ``Animator`` / ``BytesIO`` wrappers.
    """

    def __init__(self) -> None:
        self._frames: list[Image.Image] = []

    def __len__(self) -> int:
        return len(self._frames)

    @property
    def frames(self) -> list[Image.Image]:
        """Return a shallow copy of the recorded frames."""
        return list(self._frames)

    def add_image(self, image: Image.Image) -> None:
        """Append a Pillow image frame (converted to RGB and copied)."""
        self._frames.append(image.convert("RGB").copy())

    def add_grid(
        self,
        grid: np.ndarray | Grid[Any] | Sequence[Sequence[Any]],
        palette: Mapping[Any, Colour] | Sequence[Colour] | np.ndarray,
        *,
        scale: int = 1,
        default_colour: Colour = DEFAULT_BG,
    ) -> None:
        """Render ``grid`` with :func:`grid_to_image` and append it as a frame."""
        self._frames.append(grid_to_image(grid, palette, scale=scale, default_colour=default_colour))

    def add_figure(self, fig: "Figure", *, close: bool = False) -> None:
        """Capture a Matplotlib figure via :func:`figure_to_image` and append it."""
        self._frames.append(figure_to_image(fig, close=close))

    def _prepared_frames(self, max_width: int | None) -> list[Image.Image]:
        if not self._frames:
            raise ValueError("Cannot save animation: no frames have been recorded.")
        return [_resize_if_wider(frame, max_width) for frame in self._frames]

    def save_gif(
        self,
        path: str | Path,
        *,
        fps: int = 10,
        loop: int = 0,
        colors: int = 64,
        max_width: int | None = 800,
        show_progress: bool = False,
    ) -> Path:
        """Save frames as a palette-optimised animated GIF.

        Best for short, low-colour diagrams and pixel-grid animations (<= 60 frames).
        Set ``show_progress=True`` to display a Rich stderr spinner while encoding.
        """
        if fps <= 0:
            raise ValueError(f"fps must be > 0, got {fps}")
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)

        frames = self._prepared_frames(max_width)
        duration_ms = max(20, round(1000 / fps))
        with _save_status(f"Encoding {len(frames)} frames -> {out.name}...", enabled=show_progress):
            pal_frames = [frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=colors) for frame in frames]
            pal_frames[0].save(
                out,
                save_all=True,
                append_images=pal_frames[1:],
                duration=duration_ms,
                loop=loop,
                optimize=True,
            )
        return out

    def save_webp(
        self,
        path: str | Path,
        *,
        fps: int = 10,
        loop: int = 0,
        quality: int = 80,
        lossless: bool = False,
        max_width: int | None = 800,
        show_progress: bool = False,
    ) -> Path:
        """Save frames as an animated WebP (full 24-bit colour, typically 5-10x smaller than GIF).

        Set ``show_progress=True`` to display a Rich stderr spinner while encoding.
        """
        if fps <= 0:
            raise ValueError(f"fps must be > 0, got {fps}")
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)

        frames = self._prepared_frames(max_width)
        duration_ms = max(20, round(1000 / fps))
        with _save_status(f"Encoding {len(frames)} frames -> {out.name}...", enabled=show_progress):
            frames[0].save(
                out,
                format="WEBP",
                save_all=True,
                append_images=frames[1:],
                duration=duration_ms,
                loop=loop,
                quality=quality,
                lossless=lossless,
                method=6,
            )
        return out

    def save_mp4(
        self,
        path: str | Path,
        *,
        fps: int = 24,
        max_width: int | None = 800,
        crf: int = 20,
        show_progress: bool = False,
    ) -> Path:
        """Save frames as an H.264 MP4 video using system ``ffmpeg`` (with ``imageio`` fallback).

        Best for long (> 100 frames) or high-colour 3D animations.
        Set ``show_progress=True`` to display a Rich stderr spinner while encoding.
        """
        if fps <= 0:
            raise ValueError(f"fps must be > 0, got {fps}")

        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)

        frames = self._prepared_frames(max_width)
        with _save_status(f"Encoding {len(frames)} frames -> {out.name}...", enabled=show_progress):
            # H.264 yuv420p requires even width and height
            even_frames: list[Image.Image] = []
            for frame in frames:
                rgb = frame.convert("RGB")
                w = rgb.width - (rgb.width % 2)
                h = rgb.height - (rgb.height % 2)
                if w != rgb.width or h != rgb.height:
                    rgb = rgb.crop((0, 0, w, h))
                even_frames.append(rgb)

            ffmpeg_bin = shutil.which("ffmpeg")
            if ffmpeg_bin:
                width, height = even_frames[0].size
                raw_bytes = b"".join(f.tobytes() for f in even_frames)
                subprocess.run(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-f",
                        "rawvideo",
                        "-vcodec",
                        "rawvideo",
                        "-s",
                        f"{width}x{height}",
                        "-pix_fmt",
                        "rgb24",
                        "-r",
                        str(fps),
                        "-i",
                        "-",
                        "-c:v",
                        "libx264",
                        "-pix_fmt",
                        "yuv420p",
                        "-crf",
                        str(crf),
                        str(out),
                    ],
                    input=raw_bytes,
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            else:
                import imageio.v3 as iio

                iio.imwrite(out, [np.asarray(f, dtype=np.uint8) for f in even_frames], fps=fps)
        return out
