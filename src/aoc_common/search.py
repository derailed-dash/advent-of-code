"""Fast offline full-text and tag search across AoC docs, scripts, and notebooks.

Scans walkthroughs (``docs/<year>/<day>.md``), Python Journey chapters
(``docs/python/*.md``), standalone solutions (``src/AoC_*/**/*.py``), and Jupyter
notebooks (``src/AoC_*/*.ipynb``, cell source only — outputs stripped) while
strictly excluding ``input*.txt``, ``*.enc``, ``.env``, and ``docs/_site/``.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

SearchScope = Literal["all", "docs", "code"]

_FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)
_FM_SCALAR_RE = re.compile(r"^(title|description|year|day)\s*:\s*(.+)$", re.MULTILINE)
_FM_TAG_NAME_RE = re.compile(r"^\s*-\s*name\s*:\s*(.+)$", re.MULTILINE)
_YEAR_DIR_RE = re.compile(r"^AoC_(\d{4})$")
_DAY_DIR_RE = re.compile(r"^d(\d{1,2})(?:_.*)?$")
_NOTEBOOK_DAY_RE = re.compile(r"^##\s+Day\s+(\d+)\b", re.MULTILINE)
_HEADING_RE = re.compile(r"^#{1,4}\s+(.+)$", re.MULTILINE)


@dataclass(frozen=True, slots=True)
class SearchHit:
    """A single ranked search match across the AoC repository."""

    kind: str  # "walkthrough" | "python-journey" | "script" | "notebook"
    title: str
    path: str
    url: str | None
    year: int | None
    day: int | None
    tags: tuple[str, ...]
    score: int
    snippet: str
    line: int | None = None


def _unquote(value: str) -> str:
    text = value.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {"'", '"'}:
        return text[1:-1]
    return text


def _parse_frontmatter(text: str) -> tuple[dict[str, str], tuple[str, ...], str]:
    """Extract lightweight YAML frontmatter scalars, tag names, and body text."""
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, (), text
    fm_block = match.group(1)
    body = text[match.end() :]
    scalars = {m.group(1): _unquote(m.group(2)) for m in _FM_SCALAR_RE.finditer(fm_block)}
    tags = tuple(_unquote(m.group(1)) for m in _FM_TAG_NAME_RE.finditer(fm_block))
    return scalars, tags, body


def _make_snippet(text: str, terms: list[str], *, max_len: int = 140) -> tuple[str, int | None]:
    """Return a concise single-line snippet around the first matching line and its 1-based line number."""
    lines = text.splitlines()
    for idx, line in enumerate(lines, start=1):
        low = line.lower()
        if any(t in low for t in terms):
            cleaned = " ".join(line.strip().split())
            if len(cleaned) > max_len:
                cleaned = cleaned[: max_len - 1].rstrip() + "…"
            return cleaned, idx
    for idx, line in enumerate(lines, start=1):
        cleaned = " ".join(line.strip().split())
        if cleaned and not cleaned.startswith("#") and not cleaned.startswith("---"):
            return (cleaned[: max_len - 1].rstrip() + "…" if len(cleaned) > max_len else cleaned), idx
    return "", None


def _score_document(
    terms: list[str],
    *,
    title: str,
    tags: tuple[str, ...],
    headings: str,
    body: str,
) -> int:
    """Compute a simple relevance score (0 means at least one query term did not match)."""
    if not terms:
        return 1
    title_l = title.lower()
    tags_l = " ".join(tags).lower()
    headings_l = headings.lower()
    body_l = body.lower()

    total = 0
    for term in terms:
        score = 0
        if term in title_l:
            score += 12
        if term in tags_l:
            score += 9
        if term in headings_l:
            score += 5
        hits = body_l.count(term)
        if hits:
            score += min(hits, 8)
        if score == 0:
            return 0  # Require all terms to appear somewhere in the document
        total += score
    return total


def _matches_tag(tags: tuple[str, ...], tag_filter: str | None) -> bool:
    if not tag_filter:
        return True
    needle = tag_filter.lower()
    return any(needle in t.lower() for t in tags)


def _iter_doc_entries(root: Path) -> list[tuple[str, str, Path, str, int | None, int | None, tuple[str, ...], str]]:
    """Collect walkthrough and Python Journey Markdown docs under ``docs/``."""
    docs_dir = root / "docs"
    if not docs_dir.is_dir():
        return []

    entries: list[tuple[str, str, Path, str, int | None, int | None, tuple[str, ...], str]] = []

    # 1. Python Journey chapters
    py_dir = docs_dir / "python"
    if py_dir.is_dir():
        for md in sorted(py_dir.glob("*.md")):
            if md.name == "index.md":
                continue
            raw = md.read_text(encoding="utf-8", errors="replace")
            scalars, tags, body = _parse_frontmatter(raw)
            title = scalars.get("title") or md.stem.replace("_", " ").replace("-", " ").title()
            entries.append(("python-journey", title, md, f"/python/{md.stem}", None, None, tags, body))

    # 2. Year walkthroughs
    for year_dir in sorted(docs_dir.iterdir()):
        if not year_dir.is_dir() or not year_dir.name.isdigit():
            continue
        year = int(year_dir.name)
        for md in sorted(year_dir.glob("*.md")):
            if md.name == "index.md" or not md.stem.isdigit():
                continue
            day = int(md.stem)
            raw = md.read_text(encoding="utf-8", errors="replace")
            scalars, tags, body = _parse_frontmatter(raw)
            title = scalars.get("title") or f"Day {day}"
            entries.append(("walkthrough", f"{year} {title}", md, f"/{year}/{day}", year, day, tags, body))

    return entries


def _search_docs(
    root: Path,
    terms: list[str],
    *,
    tag_filter: str | None,
    year_filter: int | None,
) -> list[SearchHit]:
    hits: list[SearchHit] = []
    for kind, title, md_path, url, year, day, tags, body in _iter_doc_entries(root):
        if year_filter is not None and year != year_filter:
            continue
        if not _matches_tag(tags, tag_filter):
            continue
        headings = " ".join(m.group(1) for m in _HEADING_RE.finditer(body))
        score = _score_document(terms, title=title, tags=tags, headings=headings, body=body)
        if score <= 0:
            continue
        snippet, line = _make_snippet(body, terms)
        hits.append(
            SearchHit(
                kind=kind,
                title=title,
                path=str(md_path.relative_to(root)),
                url=url,
                year=year,
                day=day,
                tags=tags,
                score=score,
                snippet=snippet,
                line=line,
            )
        )
    return hits


def _search_scripts(root: Path, terms: list[str], *, year_filter: int | None) -> list[SearchHit]:
    src_dir = root / "src"
    if not src_dir.is_dir():
        return []

    hits: list[SearchHit] = []
    for year_dir in sorted(src_dir.iterdir()):
        if not year_dir.is_dir():
            continue
        ym = _YEAR_DIR_RE.match(year_dir.name)
        if not ym:
            continue
        year = int(ym.group(1))
        if year_filter is not None and year != year_filter:
            continue

        for py_file in sorted(year_dir.rglob("*.py")):
            if py_file.name == "__init__.py":
                continue
            dm = _DAY_DIR_RE.match(py_file.parent.name)
            day = int(dm.group(1)) if dm else None
            text = py_file.read_text(encoding="utf-8", errors="replace")
            title = f"{year} Day {day:02d} ({py_file.name})" if day is not None else f"{year} {py_file.name}"
            score = _score_document(terms, title=title, tags=(), headings="", body=text)
            if score <= 0:
                continue
            snippet, line = _make_snippet(text, terms)
            hits.append(
                SearchHit(
                    kind="script",
                    title=title,
                    path=str(py_file.relative_to(root)),
                    url=None,
                    year=year,
                    day=day,
                    tags=(),
                    score=score,
                    snippet=snippet,
                    line=line,
                )
            )
    return hits


def _extract_notebook_day_sections(nb_path: Path) -> dict[int, str]:
    """Read a ``.ipynb`` notebook and group cell source text by ``## Day <N>`` heading."""
    try:
        nb = json.loads(nb_path.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError:
        return {}

    grouped: dict[int, list[str]] = {}
    current_day: int | None = None
    for cell in nb.get("cells", []):
        src = cell.get("source", [])
        cell_text = "".join(src) if isinstance(src, list) else str(src)
        if cell.get("cell_type") == "markdown":
            dm = _NOTEBOOK_DAY_RE.search(cell_text)
            if dm:
                current_day = int(dm.group(1))
        if current_day is not None:
            grouped.setdefault(current_day, []).append(cell_text)

    return {day: "\n".join(chunks) for day, chunks in grouped.items()}


def _search_notebooks(root: Path, terms: list[str], *, year_filter: int | None) -> list[SearchHit]:
    src_dir = root / "src"
    if not src_dir.is_dir():
        return []

    hits: list[SearchHit] = []
    for year_dir in sorted(src_dir.iterdir()):
        ym = _YEAR_DIR_RE.match(year_dir.name) if year_dir.is_dir() else None
        if not ym:
            continue
        year = int(ym.group(1))
        if year_filter is not None and year != year_filter:
            continue

        for nb_path in sorted(year_dir.glob("*.ipynb")):
            rel_path = str(nb_path.relative_to(root))
            for day, body in _extract_notebook_day_sections(nb_path).items():
                title = f"{year} Day {day:02d} (Notebook)"
                score = _score_document(terms, title=title, tags=(), headings="", body=body)
                if score <= 0:
                    continue
                snippet, _ = _make_snippet(body, terms)
                hits.append(
                    SearchHit(
                        kind="notebook",
                        title=title,
                        path=rel_path,
                        url=None,
                        year=year,
                        day=day,
                        tags=(),
                        score=score,
                        snippet=snippet,
                        line=None,
                    )
                )
    return hits


def list_all_tags(root: Path, *, year_filter: int | None = None) -> list[tuple[str, int]]:
    """Return ``(tag_name, count)`` pairs across all walkthroughs and Python Journey docs."""
    counts: Counter[str] = Counter()
    for _, _, _, _, year, _, tags, _ in _iter_doc_entries(root):
        if year_filter is not None and year != year_filter:
            continue
        for tag in tags:
            counts[tag] += 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0].lower()))


def search_repo(
    root: Path,
    query: str = "",
    *,
    tag: str | None = None,
    year: int | None = None,
    scope: SearchScope = "all",
    limit: int = 20,
) -> list[SearchHit]:
    """Search docs, standalone scripts, and notebooks and return ranked :class:`SearchHit` items."""
    terms = [t.lower() for t in query.split() if t.strip()]
    results: list[SearchHit] = []

    if scope in ("all", "docs"):
        results.extend(_search_docs(root, terms, tag_filter=tag, year_filter=year))

    # Tag filtering only applies to Markdown docs with YAML frontmatter tags
    if scope in ("all", "code") and tag is None and terms:
        results.extend(_search_scripts(root, terms, year_filter=year))
        results.extend(_search_notebooks(root, terms, year_filter=year))

    results.sort(key=lambda h: (-h.score, -(h.year or 0), h.day or 0, h.title.lower()))
    return results[:limit]
