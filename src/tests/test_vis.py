"""Offline unit tests for :mod:`aoc_common.vis`."""

import shutil
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pytest
from PIL import Image

import aoc_common.aoc_commons as ac
import aoc_common.vis as vis
import aoc_common.vis_examples as vis_examples

matplotlib.use("Agg")


def test_grid_to_image_numpy_lut_and_scale() -> None:
    grid = np.array([[0, 1], [1, 2]], dtype=np.int32)
    palette = [(0, 0, 0), (255, 0, 0), (0, 255, 0)]

    img = vis.grid_to_image(grid, palette, scale=4)
    assert img.mode == "RGB"
    assert img.size == (8, 8)
    assert img.getpixel((0, 0)) == (0, 0, 0)
    assert img.getpixel((4, 0)) == (255, 0, 0)
    assert img.getpixel((4, 4)) == (0, 255, 0)


def test_grid_to_image_aoc_grid_and_mapping_palette() -> None:
    grid = ac.Grid.from_text("#.\n.O")
    palette = {"#": (10, 20, 30), ".": (200, 210, 220), "O": (250, 100, 50)}

    img = vis.grid_to_image(grid, palette, scale=2)
    assert img.size == (4, 4)
    assert img.getpixel((0, 0)) == (10, 20, 30)
    assert img.getpixel((2, 2)) == (250, 100, 50)


def test_grid_to_image_accepts_css_names_and_hex_strings() -> None:
    grid = np.array([[0, 1], [1, 2]], dtype=np.int32)
    img = vis.grid_to_image(grid, ["red", "#00FF00", "dodgerblue"], scale=2)
    assert img.getpixel((0, 0)) == (255, 0, 0)
    assert img.getpixel((2, 0)) == (0, 255, 0)
    assert img.getpixel((2, 2)) == (30, 144, 255)

    mapped = vis.grid_to_image(["#."], {"#": "midnightblue", ".": "#FFFFFF"})
    assert mapped.getpixel((0, 0)) == (25, 25, 112)
    assert mapped.getpixel((1, 0)) == (255, 255, 255)


def test_grid_to_image_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="scale"):
        vis.grid_to_image([[0]], [(0, 0, 0)], scale=0)
    with pytest.raises(ValueError, match="non-empty"):
        vis.grid_to_image([], {"#": (0, 0, 0)})
    with pytest.raises(ValueError, match="2D"):
        vis.grid_to_image(np.zeros((2, 2, 2), dtype=np.int32), [(0, 0, 0)])


def test_figure_to_image_captures_and_closes() -> None:
    fig, ax = plt.subplots(figsize=(2, 2), dpi=50)
    ax.plot([0, 1], [0, 1])

    img = vis.figure_to_image(fig, close=True)
    assert img.mode == "RGB"
    assert img.size == (100, 100)
    assert fig.number not in plt.get_fignums()


def test_frame_recorder_saves_gif_and_webp(tmp_path: Path) -> None:
    palette = [(15, 23, 42), (234, 88, 12)]
    recorder = vis.FrameRecorder()
    for step in range(3):
        grid = np.zeros((4, 6), dtype=np.int32)
        grid[1, step] = 1
        recorder.add_grid(grid, palette, scale=20)

    assert len(recorder) == 3

    gif_path = recorder.save_gif(tmp_path / "out" / "anim.gif", fps=8, max_width=80)
    webp_path = recorder.save_webp(tmp_path / "out" / "anim.webp", fps=8, max_width=80, show_progress=True)

    assert gif_path.exists() and gif_path.stat().st_size > 0
    assert webp_path.exists() and webp_path.stat().st_size > 0

    with Image.open(gif_path) as gif_img:
        assert getattr(gif_img, "n_frames", 1) == 3
        assert gif_img.width == 80

    with Image.open(webp_path) as webp_img:
        assert getattr(webp_img, "n_frames", 1) == 3
        assert webp_img.width == 80


def test_frame_recorder_saves_mp4_when_ffmpeg_available(tmp_path: Path) -> None:
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not available")

    recorder = vis.FrameRecorder()
    for step in range(3):
        grid = np.zeros((5, 7), dtype=np.int32)  # Odd dimensions test even-crop for H.264
        grid[2, step] = 1
        recorder.add_grid(grid, ["#0F172A", "gold"], scale=10)

    mp4_path = recorder.save_mp4(tmp_path / "out" / "anim.mp4", fps=10, show_progress=True)
    assert mp4_path.exists()
    assert mp4_path.stat().st_size > 0


def test_frame_recorder_empty_raises(tmp_path: Path) -> None:
    recorder = vis.FrameRecorder()
    with pytest.raises(ValueError, match="no frames"):
        recorder.save_gif(tmp_path / "empty.gif")
    with pytest.raises(ValueError, match="no frames"):
        recorder.save_webp(tmp_path / "empty.webp")


def test_vis_examples_run_all_creates_all_reference_outputs(tmp_path: Path) -> None:
    results = vis_examples.run_all(tmp_path)

    rendered = results["terminal_points"]
    assert isinstance(rendered, str)
    assert "#" in rendered

    for key in (
        "static_grid_png",
        "grid_animation_webp",
        "scatter_animation_webp",
        "terrain_path_png",
    ):
        out_path = results[key]
        assert isinstance(out_path, Path)
        assert out_path.exists()
        assert out_path.stat().st_size > 0

    with Image.open(results["grid_animation_webp"]) as img:
        assert getattr(img, "n_frames", 1) == 10
    with Image.open(results["scatter_animation_webp"]) as img:
        assert getattr(img, "n_frames", 1) == 13
