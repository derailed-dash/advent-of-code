# Advent of Code 2026 — Day 2: Fulminating Farmland (Part 2)

## Story Context

Your Part 1 answer confirms the Elves' worries: the robot's current program simply **won't take it far enough**. Because some of the keys on their keyboard are broken, they can't type new instructions — all they can do is **rearrange the colour letters already in the program**.

## Rules & Input Format

- The track is the same fixed, endlessly repeating six-colour sequence (`roygbvroygbv...`), and the robot still starts on a **red** (`r`) waypoint.
- Your puzzle input is the same multiset of colour letters (`r`, `o`, `y`, `g`, `b`, `v`), except now you rearrange them step by step using the Elves' greedy rule:
  - Before each move, pick whichever **remaining** instruction letter makes the robot travel the **furthest forward** from its current waypoint colour.
  - For example, from **orange** (`o`), picking `o` moves `6` (furthest); if no `o` remains, picking `r` moves `5`; then `v` moves `4`, and so on down to `y` (`1`).
  - Once an instruction letter is used, it is consumed and cannot be reused.

## Sample Input

Part 2 provides four inline example programs:

```text
rybryb
vrvbvg
groovyyoyo
roygbvroygbvroygbv
```

## Worked Trace

Starting on **red** (`r`) with initial program `rybryb` (two `r`, two `y`, two `b`):

| Step | Current Colour | Remaining Options & Distances | Chosen | Distance | Running Total |
| :---: | :---: | :--- | :---: | :---: | :---: |
| 1 | `r` | `r` (6), `b` (4), `y` (2) | `r` | `6` | `6` |
| 2 | `r` | `r` (6), `b` (4), `y` (2) | `r` | `6` | `12` |
| 3 | `r` | `b` (4), `y` (2) | `b` | `4` | `16` |
| 4 | `b` | `b` (6), `y` (4) | `b` | `6` | `22` |
| 5 | `b` | `y` (4) | `y` | `4` | `26` |
| 6 | `y` | `y` (6) | `y` | `6` | `32` |

Rearranged program: `rrbbyy` → total distance `32`.

Expected outputs for all four inline examples:

| Initial Program | Expected Distance |
| :--- | ---: |
| `rybryb` | `32` |
| `vrvbvg` | `33` |
| `groovyyoyo` | `55` |
| `roygbvroygbvroygbv` | `103` |

## Goal

**Use the Elves' trick to rearrange the instructions in the program. Starting at a red waypoint, what distance would the rearranged program cause the robot to travel?**
