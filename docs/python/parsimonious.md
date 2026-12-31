---
title: "Parsing Grammars: Parsimonious & Lark"
description: "Declarative grammar parsing in Python >=3.13: Parsimonious (PEG) and Lark (LALR/Earley) side by side on real Advent of Code puzzles, project status, lookaheads, and when simpler tools win."
tags:
  - name: Parsimonious (GitHub)
    link: https://github.com/erikrose/parsimonious
  - name: Lark (GitHub)
    link: https://github.com/lark-parser/lark
  - name: Regular Expressions
    link: /python/regex
  - name: Pydantic
    link: /python/pydantic
  - name: LIFO/FIFO & deques
    link: /python/lifo_fifo
  - name: Eval and Literal Eval
    link: /python/eval
---

## Page Contents

- [When Regex Isn't Enough](#when-regex-isnt-enough)
- [Project Status & Choosing a Parsing Tool](#project-status--choosing-a-parsing-tool)
- [Part 1: Parsimonious (PEG)](#part-1-parsimonious-peg)
  - [Installation](#installation)
  - [Grammar Syntax & Lookaheads](#grammar-syntax--lookaheads)
  - [Evaluating Parse Trees with `NodeVisitor`](#evaluating-parse-trees-with-nodevisitor)
  - [Validation Without a Visitor](#validation-without-a-visitor)
  - [Translating Puzzle Rules & Stateless Visitors](#translating-puzzle-rules--stateless-visitors)
- [Part 2: Modern Alternative — Lark](#part-2-modern-alternative--lark)
  - [Side-by-Side Comparison: 2020 Day 18 Part 2](#side-by-side-comparison-2020-day-18-part-2)
  - [Solving Ambiguous & Recursive Rules with Earley (2020 Day 19)](#solving-ambiguous--recursive-rules-with-earley-2020-day-19)
  - [Parsimonious vs Lark at a Glance](#parsimonious-vs-lark-at-a-glance)
- [Best Practices Checklist](#best-practices-checklist)
- [AoC Examples](#aoc-examples)

## When Regex Isn't Enough

[Regular expressions](/python/regex) are brilliant for flat, single-line patterns such as `"Step A must be finished before step B"`. Where regex breaks down is **arbitrarily nested or recursive structure**: balanced brackets inside brackets, parenthesised maths with custom operator precedence, or self-referential message rules.

A **grammar parser** lets you write those rules declaratively — including recursive rules that refer back to themselves — and then either validate input strings or transform the parse tree directly into Python values.

## Project Status & Choosing a Parsing Tool

Before pulling in a grammar library, pick the simplest tool that matches your input shape:

| Tool | Dependencies | Best For | When *Not* to Use It |
| :--- | :--- | :--- | :--- |
| **`str` methods** (`split`, `removeprefix`) | Stdlib | Simple delimited lines | Anything nested or irregular |
| **`re` / `regex`** | Stdlib (`regex` 3rd-party) | Flat patterns, extracting numbers, overlapping tokens | Balanced brackets or recursive rules |
| **`json.loads()` / `ast.literal_eval()`** | Stdlib | Valid JSON or Python literal lists/dicts ([Eval Guide](/python/eval)) | Custom DSLs or unquoted text |
| **`collections.deque` stack** | Stdlib | Simple balanced bracket checking ([LIFO/FIFO](/python/lifo_fifo)) | Full AST evaluation with precedence |
| **[Pydantic](/python/pydantic)** | Third-party | Validating/coercing structured records, JSON, and configs | Recursive language grammars |
| **`parsimonious`** *(v0.11.0, Nov 2025)* | In `pyproject.toml` | Tiny recursive PEG DSLs and existing AoC solutions | New large projects (packrat RAM overhead, minimal diagnostics) |
| **`lark`** | Third-party *(not in `pyproject.toml`)* | **Recommended for new grammar parsers:** fast LALR(1) + arbitrary Earley CFGs | Flat one-line strings where `re` or `split()` suffices |
| **`pyparsing`** | Third-party | Pure-Python combinators debuggable with normal breakpoints | Large grammars (operator clutter, backtracking traps) |

> **Project status note (`parsimonious`):** Maintained under `erikrose/parsimonious` in **low-frequency maintenance mode** (`v0.11.0`, November 2025). It works cleanly on Python `3.13+` and remains in this repository's `pyproject.toml` for historical solutions (`2015 Day 7`, `2020 Days 18–19`, `2021 Day 10`). For **new** parsing projects outside this repo, **`lark`** is the stronger actively maintained default.

---

## Part 1: Parsimonious (PEG)

### Installation

`parsimonious` is already declared in [`pyproject.toml`](https://github.com/derailed-dash/Advent-of-Code/blob/master/pyproject.toml){:target="_blank"} (installed via `make install`). To add it to a separate `uv` project:

```bash
uv add parsimonious
```

### Grammar Syntax & Lookaheads

A **Parsing Expression Grammar (PEG)** reads like regex with superpowers:

- **Default root rule:** The **first rule** listed in `Grammar(...)` is the entry point (unless you pass `default_rule="other_rule"`).
- **Ordered choice (`/`):** Tries alternatives left-to-right and **commits to the first match**. Always list **longer alternatives first** (`"ab" / "a"`, never `"a" / "ab"` — otherwise `"ab"` matches `"a"` and leaves `"b"` unconsumed!).
- **Quantifiers & regex terminals:** `?` (optional), `*` (zero or more), `+` (one or more), and `~r"..."` inline regex terminals (add `i` after the closing quote for case-insensitive matching).
- **Lookahead operators (zero-width, consume no characters):**
  - Positive lookahead (`&`): `"foo" &"bar"` matches `"foo"` only when immediately followed by `"bar"`.
  - Negative lookahead (`!`): `!("END") ~"."` matches any character as long as `"END"` does not start there.

```python
from parsimonious.grammar import Grammar

EXPR_GRAMMAR = Grammar(
    r"""
    expr     = term (op term)*
    term     = brackets / number
    brackets = "(" ws expr ws ")"
    op       = ws ~r"[+*]" ws
    number   = ~r"\d+"
    ws       = ~r"\s*"
    """
)
```

- **Mutual recursion:** `brackets` references `expr`, which references `term`, which can match `brackets` again to any depth.
- **Left-recursion trap:** Rules like `A = A "x" / "y"` recurse infinitely in top-down PEGs because `A` tries itself before consuming input. Rewrite using repetition (`A = "y" "x"*`).

### Evaluating Parse Trees with `NodeVisitor`

`grammar.parse(line)` returns a tree of `Node` objects. Subclass `NodeVisitor` and implement one `visit_<rule_name>()` method per rule to reduce the tree bottom-up.

Here is a clean Python `>=3.13` `NodeVisitor` adapted from [2020 Day 18](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d18_weird_maths_peg_and_int_subclass/weird_maths_using_peg.py){:target="_blank"}, evaluating `+` and `*` strictly left-to-right (Part 1), then subclassing it to give `+` higher precedence than `*` (Part 2):

```python
from __future__ import annotations
import math
from typing import Any
from parsimonious.grammar import Grammar
from parsimonious.nodes import Node, NodeVisitor

EXPR_GRAMMAR = Grammar(
    r"""
    expr     = term (op term)*
    term     = brackets / number
    brackets = "(" ws expr ws ")"
    op       = ws ~r"[+*]" ws
    number   = ~r"\d+"
    ws       = ~r"\s*"
    """
)

class LeftToRightVisitor(NodeVisitor):
    """Evaluate nested arithmetic expressions strictly from left to right."""
    grammar = EXPR_GRAMMAR
    unwrapped_exceptions = (ValueError, KeyError)

    def visit_expr(self, _node: Node, visited_children: list[Any]) -> int:
        first_val, rest = visited_children
        total = int(first_val)
        for op, rhs in rest:
            total = total + rhs if op == "+" else total * rhs
        return total

    def visit_term(self, _node: Node, visited_children: list[Any]) -> int:
        return int(visited_children[0])

    def visit_brackets(self, _node: Node, visited_children: list[Any]) -> int:
        # Children: '(', ws, expr, ws, ')'
        return int(visited_children[2])

    def visit_op(self, node: Node, _visited_children: list[Any]) -> str:
        return node.text.strip()

    def visit_number(self, node: Node, _visited_children: list[Any]) -> int:
        return int(node.text)

    def generic_visit(self, node: Node, visited_children: list[Any]) -> Any:
        return visited_children or node

class AdditionFirstVisitor(LeftToRightVisitor):
    """Override only expr evaluation to apply addition before multiplication."""

    def visit_expr(self, _node: Node, visited_children: list[Any]) -> int:
        first_val, rest = visited_children
        product_terms = [int(first_val)]
        for op, rhs in rest:
            if op == "+":
                product_terms[-1] += rhs
            else:
                product_terms.append(rhs)
        return math.prod(product_terms)

visitor = AdditionFirstVisitor()
assert visitor.parse("((2 + 4 * 9) * (6 + 9 * 8 + 6) + 6)") == 11664
```

Two handy `NodeVisitor` features shown above:
- **Setting `grammar = EXPR_GRAMMAR`** lets you call `visitor.parse(line)` (or `visitor.match(line)`) directly instead of `visitor.visit(EXPR_GRAMMAR.parse(line))`.
- **`unwrapped_exceptions = (ValueError, KeyError)`** lets those exceptions propagate cleanly instead of being wrapped inside Parsimonious's `VisitationError`.

### Validation Without a Visitor

When you only care **whether** a line obeys a grammar (and **where** it failed), skip `NodeVisitor` and catch Parsimonious's two parse exceptions:

- `IncompleteParseError`: A valid prefix matched the root rule, leaving trailing characters from `err.pos` onwards. Re-parsing from `pos=err.pos` classifies the tail.
- `ParseError`: Matching failed at `err.pos`. Naming the closing tokens (`rparen`, `rbrack`, `rbrace`, `rangle`) ensures `err.pos == len(line)` when input is truncated (*incomplete*) and `err.pos < len(line)` on an unexpected symbol (*corrupted*).

```python
from parsimonious.exceptions import IncompleteParseError, ParseError
from parsimonious.grammar import Grammar

CHUNK_GRAMMAR = Grammar(
    r"""
    expr   = chunk+
    chunk  = round / square / curly / angle
    round  = "(" chunk* rparen
    square = "[" chunk* rbrack
    curly  = "{" chunk* rbrace
    angle  = "<" chunk* rangle
    rparen = ")"
    rbrack = "]"
    rbrace = "}"
    rangle = ">"
    """
)

def classify_bracket_line(line: str) -> str:
    """Return 'valid', 'incomplete', or 'corrupted@<idx>' for a bracket sequence."""
    pos = 0
    while True:
        try:
            CHUNK_GRAMMAR.parse(line, pos=pos)
            return "valid"
        except IncompleteParseError as err:
            pos = err.pos
        except ParseError as err:
            return "incomplete" if err.pos == len(line) else f"corrupted@{err.pos}"
```

*(Performance note: in [2021 Day 10](/2021/10), validating brackets with a PEG took measurably longer than a simple `collections.deque` stack because Parsimonious builds parse trees and packrat caches on every line.)*

### Translating Puzzle Rules & Stateless Visitors

Two more real AoC examples illustrate Parsimonious's strengths — and its boundaries:

- **Direct rule translation ([2020 Day 19](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d19_peg_message_processing/monster_message_PEG.py){:target="_blank"}):** Three lines of `re.sub()` turn puzzle rules like `"0: 4 1 5"` and `"1: 2 3 | 3 2"` straight into a `Grammar`:
  ```python
  import re

  def create_grammar_rule(rule_line: str) -> str:
      line = rule_line.strip().replace(":", " =")
      line = re.sub(r"(\d+)", r"RULE\1", line)
      return re.sub(r"= (.*) \| (.*)$", r"= ((\1) / (\2))", line)
  ```
  *Subtle catch:* In Part 2 (`8: 42 | 42 8`, `11: 42 31 | 42 11 31`), a **greedy PEG** commits to the first alternative that succeeds and will **not** backtrack like a CFG parser — see how **Lark's Earley mode** handles this cleanly below!
- **Keep visitors stateless ([2015 Day 7](/2015/7)):** Older code in [`bitwise_logic_circuits_with_peg.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2015/d07_PEG_bitwise_logic_circuits/bitwise_logic_circuits_with_peg.py){:target="_blank"} mutates `self._inputs` and `self._op` inside `visit_*()`. Returning values directly from each `visit_*()` method (as in `LeftToRightVisitor` above) is far safer, easier to test, and avoids state leaking between lines.

---

## Part 2: Modern Alternative — Lark

> **Third-party reference:** `lark` is **not** installed in this repository's `pyproject.toml`. To use it in a separate `uv` project:
> ```bash
> uv add lark
> ```

### Side-by-Side Comparison: 2020 Day 18 Part 2

Here is the **exact same** `"((2 + 4 * 9) * (6 + 9 * 8 + 6) + 6)"` → `11664` problem solved in **Lark**:

```python
from lark import Lark, Transformer, v_args

ADD_FIRST_GRAMMAR = r"""
    ?start: product
    ?product: sum
        | product "*" sum   -> mul
    ?sum: atom
        | sum "+" atom      -> add
    ?atom: INT              -> number
        | "(" product ")"

    %import common.INT
    %import common.WS
    %ignore WS
"""

@v_args(inline=True)
class EvalTree(Transformer):
    def add(self, left: int, right: int) -> int:
        return left + right

    def mul(self, left: int, right: int) -> int:
        return left * right

    def number(self, token: str) -> int:
        return int(token)

parser = Lark(ADD_FIRST_GRAMMAR, parser="lalr", transformer=EvalTree())
assert parser.parse("((2 + 4 * 9) * (6 + 9 * 8 + 6) + 6)") == 11664
```

Compare what Lark eliminated compared to our Parsimonious version above:

- **Precedence lives right in the grammar:** `product` wraps `sum`, which wraps `atom` — and **left recursion (`product "*" sum`, `sum "+" atom`) just works** in LALR!
- **Zero `ws` clutter:** `%import common.WS` + `%ignore WS` handles whitespace globally once.
- **No manual `visited_children[2]` indexing:** `@v_args(inline=True)` unpacks child values straight into `def add(self, left, right):`, and leading `?` on rules inlines single-child nodes automatically.
- **Zero intermediate AST:** Passing `transformer=EvalTree()` directly to `Lark(..., parser="lalr", ...)` evaluates bottom-up *while parsing*.

### Solving Ambiguous & Recursive Rules with Earley (2020 Day 19)

Where greedy PEGs trip over Part 2's looping rules (`8: 42 | 42 8` and `11: 42 31 | 42 11 31`), Lark's default **`parser="earley"`** accepts **any context-free grammar** — including true recursion and ambiguity with full backtracking:

```python
from lark import Lark, UnexpectedInput

MSG_GRAMMAR = r"""
    start: r0
    r0: r8 r11
    r8: r42 | r42 r8
    r11: r42 r31 | r42 r11 r31
    r42: "aa" | "bb"
    r31: "ab" | "ba"
"""

parser = Lark(MSG_GRAMMAR, parser="earley")

def matches(msg: str) -> bool:
    try:
        parser.parse(msg)
        return True
    except UnexpectedInput:
        return False

assert matches("aa" + "bb" + "ab")        # r8 = r42, r11 = r42 r31
assert matches("aa" + "aa" + "bb" + "ab") # r8 = r42 r42, r11 = r42 r31
assert not matches("aa" + "ab" + "ba")    # unmatched r31
```

### Parsimonious vs Lark at a Glance

| Feature | Parsimonious | Lark |
| :--- | :--- | :--- |
| **Algorithm** | Packrat PEG only | **LALR(1)** (fast) + **Earley** (any CFG) |
| **Left recursion** | Infinite loop (must rewrite) | Native support |
| **Whitespace handling** | Explicit `ws` rules | `%ignore WS` |
| **Ambiguity / backtracking** | First match wins (no backtracking across `/`) | Earley handles full backtracking & ambiguity |
| **Evaluation API** | `NodeVisitor` (`visited_children` list) | `Transformer` (`@v_args(inline=True)`) |
| **Error diagnostics** | `err.pos` index only | Line/column + expected tokens |
| **Memory on large files** | Higher (packrat cache) | Low in LALR mode |
| **Maintenance status** | Low-frequency (`v0.11.0`) | Actively maintained |

## Best Practices Checklist

- **Pick the simplest tool first:** Don't write a grammar for data that `split()`, `re.fullmatch()`, or `json.loads()` parses cleanly in one line.
- **Keep visitors/transformers stateless:** Return values from `visit_*()` / rule methods instead of mutating `self.*` state.
- **Order PEG alternatives longest-first** (`"ab" / "a"`) and **avoid left recursion** when using Parsimonious.
- **Set `unwrapped_exceptions`** on Parsimonious `NodeVisitor` classes so real bugs (`KeyError`, `ValueError`) surface directly.
- **Watch packrat memory** in Parsimonious — switch to Lark's `parser="lalr"` or a hand-rolled stack/state machine if parsing big inputs becomes a bottleneck.

## AoC Examples

- [Bitwise logic circuits with `Grammar` + `NodeVisitor` — 2015 Day 7](/2015/7)
- [Custom `+`/`*` operator precedence via subclassed `NodeVisitor` — 2020 Day 18](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d18_weird_maths_peg_and_int_subclass/weird_maths_using_peg.py){:target="_blank"}
- [Translating puzzle rules directly into a Parsimonious grammar — 2020 Day 19](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d19_peg_message_processing/monster_message_PEG.py){:target="_blank"}
- [Bracket syntax validation (`IncompleteParseError` vs `ParseError`) — 2021 Day 10](/2021/10)
