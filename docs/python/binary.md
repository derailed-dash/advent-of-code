---
title: Working with Binary and Other Bases
description: "Converting between decimal, binary, hex, and arbitrary bases in Python, bitwise operations, formatting, and aoc_common helpers."
main_img:
  name: binary
  link: /assets/images/binary.jpg
tags: 
  - name: binary and hexadecimal
    link: https://www.mathsisfun.com/binary-decimal-hexadecimal.html
  - name: String format
    link: https://www.programiz.com/python-programming/methods/string/format
  - name: Reusable Code
    link: /python/reusable_code
---

If you're not familiar with binary, hexadecimal, and bases in general, then I'd suggest you first check out [this friendly page](https://www.mathsisfun.com/binary-decimal-hexadecimal.html){:target="_blank"}.

## Page Contents

- [Converting Decimal to Other Bases](#converting-decimal-to-other-bases)
- [Converting Any Base to Decimal](#converting-any-base-to-decimal)
- [Converting from Hex to Binary](#converting-from-hex-to-binary)
- [Bit Operations](#bit-operations)
- [Arbitrary Bases with `aoc_common`](#arbitrary-bases-with-aoc_common)
- [Examples](#examples)

## Converting Decimal to Other Bases

```python
a_num = 20

bin_as_str = bin(a_num)
print(f"bin_as_str: {bin_as_str}")
print(f"bin component: {bin_as_str[2:]}")

oct_as_str = oct(a_num)
print(f"oct_as_str: {oct_as_str}")
print(f"oct component: {oct_as_str[2:]}")

hex_as_str = hex(a_num)
print(f"hex_as_str: {hex_as_str}")
print(f"hex component: {hex_as_str[2:]}")
```

Output:

```text
bin_as_str: 0b10100
bin component: 10100
oct_as_str: 0o24
oct component: 24
hex_as_str: 0x14
hex component: 14
```

## Converting Any Base to Decimal

```python
# bin to dec
print(int("01101001", 2))
print(int("0b01101001", 2))

# hex to dec
print(int("ff", 16))
```

Output:

```text
105
105
255
```

## Converting from Hex to Binary

```python
hex_str = "7bff9"

# To get bin value without leading zeroes, just convert from hex to dec - with int(),
# and then from dec to bin - with bin()
bin_val = bin(int(hex_str, 16))
print(bin_val)

# And now using the 'b' format specifier to go from dec to bin with leading zeroes
bin_len = 4 * len(hex_str)
bin_val = f"{int(hex_str, 16):0{bin_len}b}"
print(bin_val)
```

The first conversion is just using the `int()` and `bin()` functions that we've already seen.

The second conversion:

- First converts from hex to decimal, using `int(value, base)`, where `base=16`.
- Then converts the decimal number to binary using a modern nested f-string format specifier:
  - `f"{int(hex_str, 16):0{bin_len}b}"`
  - `:0{bin_len}b` tells Python to format as binary (`b`), padded with leading `0`s to a minimum width of `bin_len` (dynamically evaluated from `{bin_len}`).

In general, when using a _format spec_, the format is:

```
{fill}{align}{width}{type}
```

Output:

```text
0b1111011111111111001
01111011111111111001
```

## Bit Operations

|Operation|Operator|Example|
|---------|--------|-------|
|Bit shift left y places|x << y|Each shift left results in a doubling of the value. E.g. 0b110 << 2 = 0b11000|
|Bit shift right y places|x >> y|E.g. shift right results in an integer division by 2. E.g. 0b11000 >> 3 = 0b11|
|Bitwise AND|x & y|1 only if both are 1.|
|Bitwise OR|x \| y|1 if either is 1|
|Complement / NOT|~x|Switch each 0 for 1, and each 1 for 0.|
|Exclusive OR (XOR)|x ^ y|1 where one or other, but not both|

### Demo

```python
BIN_VAL_AS_STR = "0b0110"
bin_val_as_dec = int(BIN_VAL_AS_STR, 2)
print(f"bin_val as str: {BIN_VAL_AS_STR}; as decimal: {bin_val_as_dec}")

bin_digit_len = len(str(BIN_VAL_AS_STR)[2:])
print(f"\nbin digits length: {bin_digit_len}")

# This is useful for getting a binary number with leading zeros.
# Results in "#06b"
# The "#" means "include 0b prefix"
# The 0 means include leading zeros
# The 6 means total length of digits (including the 0b)
format_specifier = f"#0{bin_digit_len + 2}b"
print(f"Format specifier: {format_specifier}")

bin_val_as_bin_str = bin(int(BIN_VAL_AS_STR, 2))
print(f"bin_val no leading zeroes: {bin_val_as_bin_str}")

BIN_VAL_AS_STR_with_leading_zeros = format(bin_val_as_dec, format_specifier)
print(f"bin_val as bin with leading zeroes: {BIN_VAL_AS_STR_with_leading_zeros}")

print("\nOperations...")
shift_left = bin_val_as_dec << 2
print(f"shift {bin(bin_val_as_dec)} left by 2 as bin: {bin(shift_left)}; as dec: {shift_left}")

shift_right = shift_left >> 3
print(f"shift {bin(shift_left)} right by 3 as bin: {bin(shift_right)}; as dec: {shift_right}")

complement = ~bin_val_as_dec
print(f"complement of {BIN_VAL_AS_STR} as dec: {complement}")

ones_mask = "0b" + "1" * bin_digit_len
print(f"Ones mask using bin length: {ones_mask}")

complement_positive = ~bin_val_as_dec & int(ones_mask, 2)
print(f"Positive complement of {BIN_VAL_AS_STR} as bin: {bin(complement_positive)}")
print(f"Positive complement of {BIN_VAL_AS_STR} as dec: {complement_positive}")
```

Output:

```text
bin_val as str: 0b0110; as decimal: 6

bin digits length: 4
Format specifier: #06b
bin_val no leading zeroes: 0b110
bin_val as bin with leading zeroes: 0b0110

Operations...
shift 0b110 left by 2 as bin: 0b11000; as dec: 24
shift 0b11000 right by 3 as bin: 0b11; as dec: 3
complement of 0b0110 as dec: -7
Ones mask using bin length: 0b1111
Positive complement of 0b0110 as bin: 0b1001
Positive complement of 0b0110 as dec: 9
```

The complement operation is worth noting. When we take the bitwise complement of `6` (`~6`), we end up with `-7`. Because Python integers have arbitrary precision (effectively infinite sign-extension in two's complement), flipping *every* bit of any non-negative integer `x` always produces `-(x + 1)` — even if there is no leading zero (`~0b1111 == -16`). When we want an unsigned fixed-width bit flip instead, we mask the result with bitwise `&` against an all-ones mask of the desired width (`(1 << width) - 1`, or `0b1111` for 4 bits). That clamps the inverted bits back to a positive integer!

![Bitwise complement of 6 and 4-bit bitmasking in Python](/assets/images/python-bitwise-mask.png)

### Useful Modern `int` Bit Helpers

Python integers include two fast built-in methods that show up constantly in Advent of Code bitmask puzzles:

```python
mask = (1 << 4) - 1         # 0b1111 (15) — cleaner than building "0b" + "1" * 4
value = 0b1011_0100         # Underscores make long binary literals readable
print(value.bit_length())   # 8 (minimum bits needed to represent value)
print(value.bit_count())    # 4 (number of set 1-bits — Python 3.10+ popcount)
```

## Arbitrary Bases with `aoc_common`

While Python provides built-in `bin()`, `oct()`, and `hex()` for bases 2, 8, and 16, Advent of Code puzzles occasionally require arbitrary bases (such as ternary or base-5). In [`aoc_common`](/python/reusable_code), the `ac.to_base_n(n, base)` helper converts any non-negative integer into its string representation in any base from 2 to 36.

## Examples

- [Bitwise operations in circuit emulation — 2015 Day 7](/2015/7)
- [Hexadecimal packet decoding — 2021 Day 16](/2021/16)
- [Arbitrary base conversion with `ac.to_base_n` — Reusable Code](/python/reusable_code)
