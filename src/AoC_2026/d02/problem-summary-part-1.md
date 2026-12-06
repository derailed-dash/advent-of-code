# Advent of Code 2026 — Day 2: Fulminating Farmland (Part 1)

## Story Context

On the first stop of the Christmas train, you arrive at a large farm surrounded by fields. You aren't here for crops, though — this farm harvests **thunder** from passing storms (which explains the rumbly crates being loaded onto the train). Wandering away from the noise, you spot a group of Elves tinkering with a farm **robot** that waters, fertilises, and weeds along a line of colourful waypoints, and they need to work out **how far** its program will take it.

## Rules & Input Format

- The farm's track is a **fixed, endlessly repeating sequence of six coloured waypoints** laid out in a straight line ahead of the robot (this track is constant and not part of your puzzle input): **red** (`r`), **orange** (`o`), **yellow** (`y`), **green** (`g`), **blue** (`b`), and **violet** (`v`):

```text
roygbvroygbvroygbvroygbvroygbvroygbvroygbvroygbv...
```

- The robot always starts on the first **red** (`r`) waypoint at position `0`.
- Your puzzle input is a **program** — a single string of colour letters (`r`, `o`, `y`, `g`, `b`, `v`) telling the robot which waypoint colour to move to next.
- For each instruction letter, the robot always moves **strictly forward** along that fixed repeating track to the very next waypoint of that colour (so each step travels a distance of `1` to `6`):
  - For example, from **red** (`r`), an instruction of `o` moves a distance of `1` (the waypoint directly in front of it), whereas `r` moves a distance of `6` (all the way to the next red waypoint).

## Sample Input

This puzzle gives four inline example programs:

```text
obbvb
roygbv
vbgyor
vvvvvv
```

## Worked Trace

Starting on a **red** (`r`) waypoint and following the program `obbvb`:

| Step | Instruction | Move To | Distance Travelled | Running Total |
| :---: | :---: | :---: | :---: | :---: |
| Start | — | `r` | `0` | `0` |
| 1 | `o` | `o` | `1` | `1` |
| 2 | `b` | `b` | `3` | `4` |
| 3 | `b` | `b` | `6` | `10` |
| 4 | `v` | `v` | `1` | `11` |
| 5 | `b` | `b` | `5` | `16` |

Expected outputs for all four inline examples:

| Program | Expected Distance |
| :--- | ---: |
| `obbvb` | `16` |
| `roygbv` | `11` |
| `vbgyor` | `30` |
| `vvvvvv` | `35` |

## Goal

**Starting at a red waypoint, what distance would the program cause the robot to travel?**
