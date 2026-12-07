# Day 5: Rhythmic Factory — Part 1

## Story Context

Exiting the mountain pass, we arrive at a sprawling manufacturing facility to collect tanks of **magic smoke** for the train. Since the Elves have loading well in hand, we wander into a break room where a group of Elves are completely baffled by what looks like a normal microwave — until you read the button labels and realise it's a **fancy microwave** with "optimised product experience ergonomics".

## Rules & Constraints

The microwave display starts at `0`. Our puzzle input lists the available buttons on this particular microwave, chosen from six possible button types (where `A` and `B` are numbers):

| Button | Effect on Displayed Value | Example |
| :--- | :--- | :--- |
| `[A]` | Appends digits `A` to the display (replaces `0` if display is `0`) | `0` → `[3]` → `3` → `[3]` → `33` |
| `[*A]` | Multiplies the displayed value by `A` | `0` → `[*11]` → `0`; `123` → `[*11]` → `1353` |
| `[/A]` | Integer-divides the displayed value by `A` (rounded down) | `118` → `[/7]` → `16` → `[/7]` → `2` |
| `[A->B]` | Replaces every occurrence of `A` in the displayed digits with `B` | `101` → `[1->8]` → `808`; `0` → `[0->8]` → `8` |
| `[oct]` | Replaces the displayed value with the digits of its **octal** (base-8) representation | `123` → `[oct]` → `173` → `[oct]` → `255` |
| `[bksp]` | Removes the rightmost digit (`0` if only one digit remains) | `26` → `[bksp]` → `2` → `[bksp]` → `0` |

- We start from `0` (0 button presses).
- We want **every distinct number** reachable in **at most three button presses** (0, 1, 2, or 3 presses).
- Each distinct reachable number is counted **once** in the sum, even if multiple button sequences reach it.

## Sample Input

```text
[9] [*9] [/2] [1->9] [oct] [bksp]
```

## Worked Trace

Starting from `0` with at most 3 presses, 22 distinct numbers are reachable:

- **0 presses:** `0`
- **1 press:** `9` (`[9]`)
- **2 presses:** `4` (`[9][/2]`), `11` (`[9][oct]`), `81` (`[9][*9]`), `99` (`[9][9]`)
- **3 presses:** `1` (`[9][oct][bksp]`), `2` (`[9][/2][/2]`), `5` (`[9][oct][/2]`), `8` (`[9][*9][bksp]`), `13` (`[9][oct][oct]`), `36` (`[9][/2][*9]`), `40` (`[9][*9][/2]`), `49` (`[9][9][/2]`), `89` (`[9][*9][1->9]`), `119` (`[9][oct][9]`), `121` (`[9][*9][oct]`), `143` (`[9][9][oct]`), `729` (`[9][*9][*9]`), `819` (`[9][*9][9]`), `891` (`[9][9][*9]`), `999` (`[9][9][9]`)

Summing all 22 distinct reachable numbers gives **`4268`**.

## Goal

**Considering just the buttons on the Elves' fancy microwave, what is the sum of every number reachable in at most three button presses?**
