## Day 7: Lava Flows — Part 1

The Elves pull the train to a halt at the base of a towering volcano, where a barrel of **quantum uncertainty** has been buried under ash and volcanic rock for security reasons. For *additional* security reasons — and definitely not because the Elf in charge of the shovel forgot it — nobody brought a shovel.

Fortunately, there's an emergency backup shovel buried nearby, and one of the Elves keeps a sheet of **location instructions** (our puzzle input) taped inside his hat. The catch? The sheet is packed with unrelated instructions for non-shovel things too.

### Rules & Input Format

Each line defines a named 2D **location** (a unique sequence of capital letters) in one of three ways:

| Rule Format | Meaning | Example |
| :--- | :--- | :--- |
| `X is at 123,456` | Fixed coordinate `(x, y)` | `X` is at `(123, 456)` |
| `Y is -2,+8 from X` | Relative offset `(dx, dy)` from `X` | If `X = (123, 456)`, then `Y = (121, 464)` |
| `Z is between X and Y` | Exact midpoint halfway between `X` and `Y` | If `X = (123, 456)` and `Y = (121, 464)`, then `Z = (122, 460)` |

### Sample Input

```text
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
```

### Worked Example

Tracing backwards from `SHOVEL` (ignoring unrelated noise like `G is +0,-0 from H`):

1. `A` is fixed at `(10606, 13707)` and `E` is fixed at `(10379, 13888)`.
2. `B` is `+17,-161` from `A` → `(10623, 13546)`.
3. `D` is halfway between `E` `(10379, 13888)` and `B` `(10623, 13546)` → `(10501, 13717)`.
4. `C` is `-91,+60` from `D` → `(10410, 13777)`.
5. `F` is fixed at `(9960, 13817)`, so `SHOVEL` (halfway between `F` and `C`) lands at **`10185,13797`**.

### Goal

**Follow the location instructions taped inside the Elf's hat (ignoring unrelated entries). What are the coordinates of the `SHOVEL`?**
