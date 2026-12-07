"""Offline unit tests for :mod:`aoc_common.search` and ``aoc search`` CLI."""

import json
from pathlib import Path

import pytest

import aoc_common.cli as cli
import aoc_common.search as aoc_search


def _build_fixture_repo(tmp_path: Path) -> Path:
    """Create a tiny synthetic AoC repo with docs, script, notebook, and secret input."""
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")

    # Python Journey doc
    py_doc = tmp_path / "docs/python/shortest_paths.md"
    py_doc.parent.mkdir(parents=True)
    py_doc.write_text(
        "---\ntitle: Shortest Paths\ntags:\n  - name: BFS\n  - name: Dijkstra\n---\nUse heapq for Dijkstra.\n",
        encoding="utf-8",
    )

    # Walkthrough doc
    day_doc = tmp_path / "docs/2026/5.md"
    day_doc.parent.mkdir(parents=True)
    day_doc.write_text(
        "---\nday: 5\nyear: 2026\ntitle: Day 5\ntags:\n  - name: BFS\n---\nFancy microwave BFS with deque.\n",
        encoding="utf-8",
    )

    # Standalone script + secret input that must NEVER be searched
    script = tmp_path / "src/AoC_2026/d05/d05.py"
    script.parent.mkdir(parents=True)
    script.write_text("from collections import deque\n# microwave bfs\n", encoding="utf-8")
    secret_input = tmp_path / "src/AoC_2026/d05/input/input.txt"
    secret_input.parent.mkdir(parents=True)
    secret_input.write_text("TOP_SECRET_PUZZLE_TOKEN_999\n", encoding="utf-8")

    # Notebook with cell output that must be ignored
    nb_path = tmp_path / "src/AoC_2023/AoC_2023.ipynb"
    nb_path.parent.mkdir(parents=True)
    nb_data = {
        "cells": [
            {"cell_type": "markdown", "source": ["## Day 17: Clumsy Crucible\n"]},
            {
                "cell_type": "code",
                "source": ["import heapq\n# dijkstra crucible\n"],
                "outputs": [{"text": ["HIDDEN_OUTPUT_TOKEN_777"]}],
            },
        ]
    }
    nb_path.write_text(json.dumps(nb_data), encoding="utf-8")
    return tmp_path


def test_search_repo_ranks_docs_scripts_and_notebooks(tmp_path: Path) -> None:
    root = _build_fixture_repo(tmp_path)

    bfs_hits = aoc_search.search_repo(root, "bfs")
    kinds = {h.kind for h in bfs_hits}
    assert {"python-journey", "walkthrough", "script"} <= kinds

    nb_hits = aoc_search.search_repo(root, "crucible dijkstra")
    assert len(nb_hits) == 1
    assert nb_hits[0].kind == "notebook"
    assert nb_hits[0].year == 2023 and nb_hits[0].day == 17


def test_search_repo_never_reads_secret_inputs_or_notebook_outputs(tmp_path: Path) -> None:
    root = _build_fixture_repo(tmp_path)
    assert aoc_search.search_repo(root, "TOP_SECRET_PUZZLE_TOKEN_999") == []
    assert aoc_search.search_repo(root, "HIDDEN_OUTPUT_TOKEN_777") == []


def test_search_repo_filters_by_tag_year_and_scope(tmp_path: Path) -> None:
    root = _build_fixture_repo(tmp_path)

    tags = dict(aoc_search.list_all_tags(root))
    assert tags["BFS"] == 2
    assert tags["Dijkstra"] == 1

    dijkstra_docs = aoc_search.search_repo(root, tag="dijkstra")
    assert [h.path for h in dijkstra_docs] == ["docs/python/shortest_paths.md"]

    year_hits = aoc_search.search_repo(root, "bfs", year=2026, scope="docs")
    assert [h.path for h in year_hits] == ["docs/2026/5.md"]


def test_cli_search_json_and_tags(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = _build_fixture_repo(tmp_path)

    rc = cli.main(["--root", str(root), "search", "microwave", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["count"] == 2

    rc_tags = cli.main(["--root", str(root), "search", "--tags", "--json"])
    assert rc_tags == 0
    tags_payload = json.loads(capsys.readouterr().out)
    assert any(t["name"] == "BFS" and t["count"] == 2 for t in tags_payload["tags"])
