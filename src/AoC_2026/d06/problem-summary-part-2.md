## Day 6: Obscured Airfield — Part 2

Having found the middle light, the Elves start laying out the giant square grid of lights and wires. Directly connected lights are all the same unit distance apart, forming a neat square lattice — except there's a snag: **they don't know which way up (rotation / reflection) or where on the airfield the grid should be placed!**

Fortunately, the manual specifies exact target coordinates for three anchor lights (`1`, `2`, and `3`) that uniquely lock in the grid's position, rotation, and reflection:

### Real Puzzle Anchors & Target

- Light `1` → `(47, 30)`
- Light `2` → `(29, 59)`
- Light `3` → `(56, 35)`
- Target light ID: **`2026`**

### Sample Input & Worked Example

Part 2 reuses the **same `3 × 3` sample input** from Part 1 (`sample_input_part_1.txt`), but with smaller sample anchor coordinates and target light `7`:

- Light `1` → `(11, 20)`
- Light `2` → `(10, 22)`
- Light `3` → `(12, 20)`

After flipping, rotating, and translating the `3 × 3` grid so that lights `1`, `2`, and `3` land on those coordinates, light `7` ends up at **`12,22`**.

### Goal

**Once the lighting system is correctly positioned using the anchor coordinates for lights `1`, `2`, and `3`, what are the coordinates of the light with ID `2026`?**
