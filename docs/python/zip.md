---
title: Zip
description: "Guide to Python's built-in zip function: pairing iterables, transposing 2D matrices, splat unpacking, and zip(strict=True)."
main_img:
  name: Zip
  link: /assets/images/zip.jpg
tags: 
  - name: zip
    link: https://realpython.com/python-zip-function/
  - name: matplotlib
    link: /python/visualisation
---
## Page Contents

- [Overview](#overview)
- [Iterating Over Two Iterables at Once](#iterating-over-two-iterables-at-once)
- [Transposing Rows and Columns](#transposing-rows-and-columns)
- [Unpacking An Arbitrary Number of Iterables](#unpacking-an-arbitrary-number-of-iterables)
- [Turning (x,y) coordinates into a List of x and a List of y](#turning-xy-coordinates-into-a-list-of-x-and-a-list-of-y)
- [Making a Mapping Dictionary](#making-a-mapping-dictionary)
- [Strict Mode (Python 3.10+)](#strict-mode-python-310)
- [Examples](#examples)


## Overview

The `zip()` function is very cool! 

**In short, it combines `n` iterables of length `x` to create a single lazy iterator of length `x` (stopping at the shortest input), where each element is a tuple of `n` items.**

What does _THAT_ mean?

It's easier with an example...

```python
questions = ['Your name?', 'Your quest?', 'Your favourite colour?']
answers = ['Lancelot', 'The Holy Grail', 'Blue. No... Red!']

# print the tuple
for item in zip(questions, answers):
    print(item)
```

The output:

```text
('Your name?', 'Lancelot')
('Your quest?', 'The Holy Grail')
('Your favourite colour?', 'Blue. No... Red!')
```

So here, we started with 2 lists that both had 3 elements. By zipping them together, we get a lazy `zip` iterator yielding 3 tuples, each containing 2 elements (wrap it in `list(...)` if you need to reuse it more than once).

## Iterating Over Two Iterables at Once

We can even do this:

```python
questions = ['name', 'quest', 'favourite colour']
answers = ['I am Arthur, King of the Britons', 'We seek the Holy Grail', 'Blue!']

# unpack and format the tuple
for q, a in zip(questions, answers):
    print(f'What is your {q}?  {a}')
```

Output:

```text
What is your name?  I am Arthur, King of the Britons
What is your quest?  We seek the Holy Grail
What is your favourite colour?  Blue!
```

## Transposing Rows and Columns

Imagine we have four different lists:

- One list containing all the days of the week.
- Three more lists, where each list contains a percentage change for a coin value on that day of the week.

We can think of this as four rows and seven columns.  Using `zip()`, we can turn this into seven rows of four columns:

```python
# daily % changes for these coins, over 7 days
day = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
btc = [3.4, 1.5, 5.2, -2, -3, 7.1, 8.0]
eth = [0.4, 0.2, 7.0, 2.5, 1.5, 8.0, 10.0]
doge = [-12.8, -30.0, -10.0, 0.0, 30.2, 11.1, 15.0]

for item in zip(day, btc, doge, eth):
    print(item)
```

Output:

```text
('Monday', 3.4, -12.8, 0.4)
('Tuesday', 1.5, -30.0, 0.2)
('Wednesday', 5.2, -10.0, 7.0)
('Thursday', -2, 0.0, 2.5)
('Friday', -3, 30.2, 1.5)
('Saturday', 7.1, 11.1, 8.0)
('Sunday', 8.0, 15.0, 10.0)
```

## Unpacking An Arbitrary Number of Iterables

We can use the splat operator to zip any arbitrary number of iterables. For example, we could re-write the example above like this:

```python
# daily % changes for these coins, over 7 days
day = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
btc = [3.4, 1.5, 5.2, -2, -3, 7.1, 8.0]
eth = [0.4, 0.2, 7.0, 2.5, 1.5, 8.0, 10.0]
doge = [-12.8, -30.0, -10.0, 0.0, 30.2, 11.1, 15.0]

coin_changes = [day, btc, doge, eth]    # Making a single list of lists, to demonstrate splatting
# unpack (splat) the list of lists, and then zip the resulting lists
transposed = list(zip(*coin_changes))
for row in transposed:
    print(row)
```

## Turning (x,y) coordinates into a List of x and a List of y

Sometimes it can be really useful to extract all the x values and all the y values, from a collection of points. For example, if plotting multiple points with `matplotlib.pyplot.plot()`, the `plot()` method expects all the x values as an array, and all the y values as an array.

```python
from matplotlib import pyplot as plt

# create list of points
points = [
    (1, 4),
    (2, 3),
    (4, 4),
    (0, 5)
]

print(points)

# Unpack our x, y vals
all_x, all_y = zip(*points)
print(f"all_x: {all_x}")
print(f"all_y: {all_y}")

# Create our axes
fig, axes = plt.subplots()

# add lines at x=0, y=0 and labels
plt.axhline(0, color='black')
plt.axvline(0, color='black')
axes.set_xlim(0, max(all_x)+1)
axes.set_ylim(0, max(all_y)+1)
axes.set_xlabel("x")
axes.set_ylabel("y")

# add grid lines
axes.grid(True)

plt.plot(all_x, all_y)
plt.show()
```

The output:

```text
[(1, 4), (2, 3), (4, 4), (0, 5)]
all_x: (1, 2, 4, 0)
all_y: (4, 3, 4, 5)
```

And the rendered plot:

<img src="{{'/assets/images/plot_from_zip.png' | relative_url }}" alt="Line plot generated from zipped coordinates" style="width:480px;" />

## Making a Mapping Dictionary

We can use `zip()` to create a `dictionary` that maps one value to another. For example:

```python
openers = ["(", "[", "{", "<"]
closers = [")", "]", "}", ">"]
open_to_close = dict(zip(openers, closers))

print(open_to_close)
```

Output:

```text
{'(': ')', '[': ']', '{': '}', '<': '>'}
```

## Strict Mode (Python 3.10+)

By default, `zip()` stops yielding elements as soon as the shortest input iterable is exhausted, silently discarding any remaining items in longer iterables:

```python
short_list = [1, 2, 3]
long_list = ["a", "b", "c", "d", "e"]
print(list(zip(short_list, long_list)))
# [(1, 'a'), (2, 'b'), (3, 'c')]  <- 'd' and 'e' silently dropped!
```

In Python 3.10+, you can pass `strict=True` to require all iterables to be of identical length. If any iterable ends before the others, Python raises a `ValueError`:

```python
try:
    pairs = list(zip(short_list, long_list, strict=True))
except ValueError as err:
    print(f"Mismatched lengths: {err}")
```

In Advent of Code, `strict=True` is an invaluable sanity check when pairing up coordinate arrays, keys and values, or headers and rows where dropped items indicate corrupt parsing or subtle off-by-one bugs.

## Examples

- [Creating an unscramble map - 2021 day 8](/2021/8)
- [Pairing openers and closers - 2021 day 10](/2021/10)
- [Zipping points and labels for a plot - 2021 day 15](/2021/15)
- [Creating instructions from three lists - 2021 day 24](/2021/24)
- [Get columns from rows - 2022 day 8](/2022/8)
- [Transpose list of tuples to x and y lists - 2022 day 10](/2022/10)
- [Print columns as str from a 2D grid - 2022 day 22](/2022/22)
- [Transpose a collection of points into list of x and list of y - 2022 day 23](/2022/23)