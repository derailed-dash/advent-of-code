## Day 6: Obscured Airfield — Part 1

Visibility from the storms has dropped so low that we practically bump into the airfield's control tower before spotting it. No planes are flying, though an earlier flight managed to drop off a delivery of **pixie dust** — which the Elves sensibly shoo us away from while they load it onto the train.

With the runways quiet, the airfield crew are taking the chance to install a brand-new **airfield lighting system**. The lights form a **large, square grid**, where every light is wired directly to its **orthogonal** (up, down, left, right — not diagonal) neighbours. Unfortunately, the whole loom of wires is currently a tangled mess, and all we have to untangle it is an **instruction manual** (our puzzle input) listing which lights are connected to which.

### Rules & Input Format

- Each line has the form `<light_id>-<neighbour_1>,<neighbour_2>,...`.
- For example, `7-8` means light `7` is wired to light `8`, and `5-7,6,2` means light `5` is wired to lights `7`, `6`, and `2` (saying nothing about whether `7`, `6`, and `2` are wired to one another).
- Wire connections are **undirected** (bidirectional): `1-2` means the exact same thing as `2-1`, and a connection only needs to be listed from one end.
- Together, the connections define a complete **square grid** of lights.

### Sample Input

```text
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
```

### Worked Example

Untangling the 9 lights and their orthogonal wire connections produces a `3 × 3` square grid:

| Col 0 | Col 1 | Col 2 |
| :---: | :---: | :---: |
| `4` | `9` | `2` |
| `1` | **`6`** | `5` |
| `3` | `8` | `7` |

- Corner lights (`4`, `2`, `3`, `7`) each have 2 wired neighbours.
- Edge lights (`9`, `1`, `5`, `8`) each have 3 wired neighbours.
- The centre light (`6`) sits right in the middle of the `3 × 3` grid, connected to `9`, `1`, `5`, and `8`.

In this example, the ID of the light in the middle of the grid is **`6`**.

### Goal

**Analyse the wire connections in the instruction manual. What is the ID of the light which is exactly in the middle of the grid?**
