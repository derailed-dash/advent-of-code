# Day 4: Perilous Pier — Part 1

## Story Context

The ever-growing train rolls to a halt beside a stack of shipping containers at the top-secret North Pole port. The Elves are hunting for a shipment of **parabolas**, but recent weather has left the yard in mild disarray — and worse, the container barcodes are too damaged to read properly.

Before you can track down the parabolas, you need to reprint all of the barcodes. Handily, an Elf has already compiled a list of every damaged barcode (your puzzle input). There is a barcode printer on site, though it comes with a rather quirky licensing agreement that nobody can quite remember (classic enterprise licensing, eh?).

## Rules & Constraints

- Each line of your puzzle input represents a single **barcode**.
- Barcodes are made up of six colours: **red** (`r`), **orange** (`o`), **yellow** (`y`), **green** (`g`), **blue** (`b`), and **violet** (`v`).
- Damaged, illegible positions are marked with a question mark (`?`). Any colour can be printed in a `?` position — you only need to match all of the known colours in their exact positions.
- The barcode printer charges **per instruction**, not by the length of the barcode:
  - Each instruction is a single colour.
  - When you press print, the printer **repeats your instruction sequence** from the start until it reaches the barcode's exact length, automatically cutting off any leftover colours at the end.
  - The printer's memory clears automatically after each barcode, so instructions cannot be reused across different barcodes.
- For each barcode, you want the **shortest sequence of instructions** that reproduces all known colours in their original positions.

## Sample Input

```text
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
```

## Worked Trace

| Barcode | Example Shortest Instructions | Printed Output | Min Instructions |
| :--- | :--- | :--- | :---: |
| `rgbrgbrgbr` | `rgb` | `rgbrgbrgbr` | `3` |
| `?rv` | `vr` | `vrv` | `2` |
| `o??v???y` | `ovyvo` | `ovyvoovy` | `5` |
| `??bg?v??` | `bvbg` | `bvbgbvbg` | `4` |
| `??b?????` | `b` | `bbbbbbbb` | `1` |
| `???` | `r` (any single colour) | `rrr` | `1` |

Summing the minimum instructions across all six barcodes gives `3 + 2 + 5 + 4 + 1 + 1 = 16`.

## Goal

**Figure out the fewest number of instructions required to reprint each barcode in the list. What is the total number of required instructions?**
