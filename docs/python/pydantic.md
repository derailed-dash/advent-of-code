---
title: Pydantic — Validation, Parsing & Schemas
description: "What Pydantic v2 is, when to use it versus dataclass, NamedTuple, or TypedDict, honest pros and cons, real-world use cases, and AoC-inspired text parsing examples."
main_img:
  name: Pydantic — Validation, Parsing & Schemas
  link: /assets/images/pj_pydantic_hero.png
tags:
  - name: Pydantic Docs
    link: https://docs.pydantic.dev/latest/
  - name: Classes and Objects
    link: /python/classes
  - name: Regular Expressions
    link: /python/regex
  - name: Modern Python Ergonomics
    link: /python/modern_python
---

> **Third-Party Reference Chapter:** `pydantic` is **not** currently a dependency in this repository's `pyproject.toml` (our puzzle utilities stick to stdlib `@dataclass` and `NamedTuple`). This page is included in the Python Journey as a practical reference for modern Python development — and to clarify *when* runtime validation earns its keep versus lightweight stdlib types.

### Page Contents

- [What Is Pydantic?](#what-is-pydantic)
- [Core v2 Building Blocks](#core-v2-building-blocks)
- [Common Real-World Use Cases](#common-real-world-use-cases)
- [Pros and Cons](#pros-and-cons)
- [Comparison: `TypedDict` vs `NamedTuple` vs `dataclass` vs `BaseModel`](#comparison-typeddict-vs-namedtuple-vs-dataclass-vs-basemodel)
- [Parsing & Text Examples (with AoC Tie-Ins)](#parsing--text-examples-with-aoc-tie-ins)
  - [1. Named-Group Regex → Typed Model (2020 Day 2 Style)](#1-named-group-regex--typed-model-2020-day-2-style)
  - [2. Key-Value Text Blocks & Rule Validation (2020 Day 4 Style)](#2-key-value-text-blocks--rule-validation-2020-day-4-style)
  - [3. Normalising Messy Text Before Validation (`mode="before"`)](#3-normalising-messy-text-before-validation-modebefore)
  - [4. Discriminated Unions for Mixed Line Formats](#4-discriminated-unions-for-mixed-line-formats)
- [Bonus Ecosystem Tools](#bonus-ecosystem-tools)
- [Rule of Thumb](#rule-of-thumb)

## What Is Pydantic?

In standard Python, type annotations (`age: int`) are **ignored at runtime** — they help editors and type checkers like `pyright`, but Python happily lets you pass `"not-a-number"` into a `@dataclass` field.

**Pydantic** (currently v2, backed by a Rust validation engine called `pydantic-core`) turns those exact same type annotations into **runtime parsers and validators**. When data crosses a trust or format boundary — JSON from an HTTP API, a `.env` file, an LLM response, or raw text lines — Pydantic validates every field, optionally coerces compatible types (such as `"42"` → `42`), raises a structured `ValidationError` if anything breaks your contract, and serialises back to Python dicts, JSON, or JSON Schema.

![Validate once at the boundary: Raw Input flows into Pydantic BaseModel, branching to Typed Core or ValidationError](/assets/images/pj_pydantic_boundary_diagram.png){: .no-mat}

```bash
uv add pydantic
```

## Core v2 Building Blocks

```python
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class PuzzleConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    year: int = Field(ge=2015, le=2026)
    day: int = Field(ge=1, le=25)
    mode: Literal["sample", "real"] = "sample"
    debug: bool = False


# Coerces compatible strings ("2026" -> 2026, "true" -> True) by default
cfg = PuzzleConfig.model_validate(
    {"year": "2026", "day": "5", "mode": "real", "debug": "true"}
)
assert cfg.year == 2026 and cfg.debug is True

# Serialise to dict, JSON string, or JSON Schema
as_dict = cfg.model_dump()
as_json = cfg.model_dump_json(indent=2)
schema = PuzzleConfig.model_json_schema()

# Invalid input raises a detailed, field-by-field ValidationError
try:
    PuzzleConfig.model_validate({"year": 2010, "day": 99, "typo_flag": True})
except ValidationError as exc:
    print(exc.error_count(), "validation errors")
```

Key v2 ideas to know upfront:
- **`model_validate()` / `model_validate_json()`:** Validate from a Python `dict` or directly from a raw JSON `str`/`bytes` (faster, because JSON parsing happens inside `pydantic-core` in Rust).
- **Lax vs strict mode:** By default, Pydantic *parses* compatible inputs (`"1937"` → `1937`, `"true"` → `True`). Set `ConfigDict(strict=True)` — or pass `strict=True` to `model_validate(..., strict=True)` — when you want exact runtime types only.
- **`extra="forbid"`:** Catches misspelled config keys and unexpected fields immediately instead of silently dropping them.
- **`frozen=True`:** Makes instances immutable and hashable (when all field types are hashable), similar to `@dataclass(frozen=True)`.
- **`Field(...)` constraints:** Express bounds (`ge`, `le`, `gt`, `lt`), lengths (`min_length`, `max_length`), and regex patterns (`pattern=...`) declaratively without writing repetitive `if` statements.

## Common Real-World Use Cases

- **API boundaries (e.g. FastAPI):** Automatically validate incoming request bodies and serialise outgoing responses, while generating OpenAPI / JSON Schema documentation for free.
- **LLM structured outputs:** Define a `BaseModel`, pass its schema to a model API, and validate the returned JSON directly into typed Python objects.
- **Application config & `.env` loading:** Using the companion `pydantic-settings` package, validate environment variables once at startup so a missing or malformed variable fails loudly before any work begins.
- **ETL & data-ingestion pipelines:** Parse messy JSON, CSV rows, or webhook events into clean internal types, logging or quarantining rows that raise `ValidationError`.
- **Structured CLI/report schemas:** Replace ad-hoc `dict` building (or `dataclasses.asdict()` as used in [`cli.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/cli.py){:target="_blank"}) when external consumers rely on a published JSON Schema via `model_json_schema()`.

## Pros and Cons

### Pros

- **One source of truth:** Type hints, runtime validation, serialisation, and JSON Schema all come from the same class definition — `pyright` and runtime behaviour stay aligned.
- **Actionable error reporting:** `ValidationError` pinpoints *every* failing field, its input value, and why it failed in one pass, rather than stopping at the first `ValueError`.
- **Dramatically less boilerplate:** Replaces dozens of lines of manual `int(...)`, `try`/`except`, key-existence checks, and range `if`/`elif` blocks.
- **Fast for a validation library:** v2's Rust-backed `pydantic-core` parses and validates complex payloads far faster than hand-written pure-Python validation chains.
- **Rich ecosystem:** First-class integration with FastAPI, `pydantic-settings`, modern AI SDKs, and JSON Schema tooling.

### Cons

- **Third-party dependency:** Adds `pydantic` and `pydantic-core` (a compiled Rust extension) to your environment. For small standalone scripts or Advent of Code solvers, the stdlib is simpler and lighter.
- **Per-object overhead in hot loops:** Creating millions of `BaseModel` instances inside a BFS frontier, Dijkstra priority queue, or DP cache is measurably slower and heavier than plain `tuple`, `NamedTuple`, or `@dataclass(frozen=True, slots=True)`.
- **Implicit coercion can surprise you:** Lax mode happily turns `"123"` into `123` or `1` into `True` unless you opt into `strict=True`, which can mask upstream data bugs when strict typing is expected.
- **Not a drop-in tuple/heap key:** Models do not support tuple unpacking (`x, y = model`) or default lexicographic ordering (`<`) for `heapq` tie-breaking.
- **v1 → v2 migration noise in older tutorials:** Search results and blog posts still mix deprecated v1 APIs (`.dict()`, `.json()`, `@validator`) with current v2 APIs (`.model_dump()`, `.model_dump_json()`, `@field_validator`).

## Comparison: `TypedDict` vs `NamedTuple` vs `dataclass` vs `BaseModel`

This expands on the immutable state comparison in [Modern Python Ergonomics](/python/modern_python#immutable-state-modelling-tuple-vs-namedtuple-vs-frozen-dataclass) and [Classes and Objects](/python/classes#versus-namedtuple):

| Feature | `TypedDict` | `NamedTuple` | `@dataclass(frozen=True, slots=True)` | `pydantic.BaseModel` |
| :--- | :--- | :--- | :--- | :--- |
| **Dependencies** | Stdlib | Stdlib | Stdlib | Third-party (`pydantic`) |
| **Runtime validation** | None (type hints only) | None | None (manual in `__post_init__`) | Automatic & declarative |
| **Type coercion** | None | None | None | Built-in (opt out with `strict=True`) |
| **JSON / Schema export** | Manual (`json.dumps`) | Manual | `asdict()` only | Built-in (`model_dump_json`, `model_json_schema`) |
| **Unpacking / `heapq` order** | No (it is a `dict`) | Native | No unpacking; needs `order=True` | No unpacking; no default ordering |
| **Inner-loop speed / memory** | Lightweight `dict` | Fastest / lowest memory | Fast / low memory | Heavier (use at boundaries) |
| **Best fit** | Typing an existing `dict` shape with zero overhead | Millions of tiny coordinates/states | General-purpose AoC models and domain objects | Parsing untrusted inputs, configs, APIs, and rule validation |

## Parsing & Text Examples (with AoC Tie-Ins)

Where Pydantic shines brightest in text-heavy problems is **turning raw extracted strings into validated, typed records in one step** — pairing cleanly with [Regular Expressions](/python/regex).

### 1. Named-Group Regex → Typed Model (2020 Day 2 Style)

In [2020 Day 2 (`password_validation_with_regex.py`)](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d02_pwd_validation_class_regex/password_validation_with_regex.py){:target="_blank"}, each input line has the shape `"5-7 z: qhcgzzz"`. As shown in [Regular Expressions — Naming Groups](/python/regex#naming-groups), `match.groupdict()` returns a `dict[str, str]` whose values are all strings. Passing it straight to `model_validate()` handles `str` → `int` coercion, single-character length checks, and even cross-field consistency (`low <= high`) automatically:

```python
import re
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

LINE_RE = re.compile(r"^(?P<low>\d+)-(?P<high>\d+) (?P<char>[a-z]): (?P<password>[a-z]+)$")


class PasswordPolicy(BaseModel):
    model_config = ConfigDict(frozen=True)

    low: int = Field(ge=1)
    high: int = Field(ge=1)
    char: str = Field(min_length=1, max_length=1)
    password: str = Field(min_length=1)

    @model_validator(mode="after")
    def check_bounds(self) -> Self:
        if self.low > self.high:
            raise ValueError(f"low ({self.low}) must not exceed high ({self.high})")
        return self

    def valid_by_count(self) -> bool:
        return self.low <= self.password.count(self.char) <= self.high

    def valid_by_position(self) -> bool:
        return (self.password[self.low - 1] == self.char) ^ (
            self.password[self.high - 1] == self.char
        )


raw = "5-7 z: qhcgzzz"
if match := LINE_RE.match(raw):
    policy = PasswordPolicy.model_validate(match.groupdict())
    assert policy.low == 5 and policy.high == 7
    assert not policy.valid_by_count()
    assert policy.valid_by_position()
```

### 2. Key-Value Text Blocks & Rule Validation (2020 Day 4 Style)

[2020 Day 4 (`passport_validation.py`)](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d04_passport_validation_and_sets/passport_validation.py){:target="_blank"} parses multi-line `key:value` passport records separated by blank lines, such as:

```text
ecl:gry pid:860033327 eyr:2020 hcl:#fffffd
byr:1937 iyr:2017 cid:147 hgt:183cm
```

In the original 2020 solution, `passport_is_valid()` takes over **110 lines** of nested `if`/`elif` branches and repeated `try`/`except ValueError` blocks. With Pydantic, the entire rule set becomes a declarative schema — and `ValidationError` *is* the invalid-passport signal:

```python
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

EyeColour = Literal["amb", "blu", "brn", "gry", "grn", "hzl", "oth"]


class Passport(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")

    byr: int = Field(ge=1920, le=2002)
    iyr: int = Field(ge=2010, le=2020)
    eyr: int = Field(ge=2020, le=2030)
    hgt: str
    hcl: str = Field(pattern=r"^#[0-9a-f]{6}$")
    ecl: EyeColour
    pid: str = Field(pattern=r"^\d{9}$")
    cid: str | None = None  # optional for North Pole credentials

    @field_validator("hgt")
    @classmethod
    def check_height(cls, value: str) -> str:
        if value.endswith("cm") and 150 <= int(value[:-2]) <= 193:
            return value
        if value.endswith("in") and 59 <= int(value[:-2]) <= 76:
            return value
        raise ValueError(f"Invalid height: {value!r}")


def parse_block(block: str) -> dict[str, str]:
    """Split a blank-line-separated passport block into key:value pairs."""
    return dict(token.split(":", maxsplit=1) for token in block.split())


def is_valid_passport(block: str) -> bool:
    try:
        Passport.model_validate(parse_block(block))
        return True
    except ValidationError:
        return False


sample = """ecl:gry pid:860033327 eyr:2020 hcl:#fffffd
byr:1937 iyr:2017 cid:147 hgt:183cm"""
assert is_valid_passport(sample)
assert not is_valid_passport(sample.replace("hgt:183cm", "hgt:194cm"))
```

*(Note: in `check_height`, passing a malformed value like `"abccm"` raises `ValueError` from `int("abc")`, which Pydantic catches and folds into the `ValidationError` cleanly.)*

### 3. Normalising Messy Text Before Validation (`mode="before"`)

Real-world text inputs (CSV exports, user forms, scraped strings) often arrive with stray whitespace, inconsistent casing, or unit suffixes. A `@field_validator(..., mode="before")` runs **before** Pydantic checks the type or pattern, so the downstream model stays clean:

```python
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Shipment(BaseModel):
    code: str = Field(pattern=r"^[A-Z]{2}-\d{4}$")
    priority: Literal["low", "normal", "high"]

    @field_validator("code", "priority", mode="before")
    @classmethod
    def clean_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("code", mode="before")
    @classmethod
    def upper_code(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value


s = Shipment.model_validate({"code": "  uk-0042 \n", "priority": " high "})
assert s.code == "UK-0042" and s.priority == "high"
```

### 4. Discriminated Unions for Mixed Line Formats

When a text stream contains several distinct record shapes (for example, navigation commands, log events, or webhook payloads), Pydantic's **discriminated union** selects the exact model based on a tag field (`kind`) instead of trying every candidate in order:

```python
from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter


class Move(BaseModel):
    kind: Literal["move"]
    steps: int = Field(gt=0)


class Turn(BaseModel):
    kind: Literal["turn"]
    direction: Literal["L", "R"]


Command = Annotated[Move | Turn, Field(discriminator="kind")]
command_list = TypeAdapter(list[Command])


def parse_commands(text: str) -> list[Command]:
    raw: list[dict[str, str]] = []
    for line in text.strip().splitlines():
        head, arg = line.split()
        raw.append(
            {"kind": "move", "steps": arg}
            if head == "forward"
            else {"kind": "turn", "direction": arg}
        )
    return command_list.validate_python(raw)


cmds = parse_commands("forward 10\nturn R\nforward 3")
assert isinstance(cmds[0], Move) and cmds[0].steps == 10
assert isinstance(cmds[1], Turn) and cmds[1].direction == "R"
```

Notice `TypeAdapter` here too: it lets you validate standalone types like `list[Command]` or `dict[str, int]` without wrapping them in a dummy outer `BaseModel`.

## Bonus Ecosystem Tools

- **`pydantic-settings`:** Subclass `BaseSettings` to load and validate configuration from environment variables and `.env` files automatically.
- **`pydantic.dataclasses.dataclass`:** Gives you stdlib-like dataclass ergonomics with Pydantic runtime validation attached when you prefer dataclasses over inheriting from `BaseModel`.

## Rule of Thumb

> **Validate once at the boundary with Pydantic (when you need rich validation, coercion, or schemas); compute inside the core with `tuple`, `NamedTuple`, or `@dataclass(frozen=True, slots=True)`.**

For Advent of Code specifically, stdlib types win on speed and zero-dependency simplicity — unless you are solving a rule-heavy parsing puzzle like [2020 Day 4](/2020/) and want a crisp declarative schema. Outside AoC (APIs, config files, text ingestion, and LLM structured outputs), Pydantic is one of the highest-leverage libraries in the Python ecosystem.
