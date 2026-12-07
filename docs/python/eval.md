---
title: Eval and Literal Eval
description: "Why eval() is unsafe for arbitrary inputs, and how ast.literal_eval safely parses nested data structures in Advent of Code."
main_img:
  name: Danger, Will Robinson!
  link: /assets/images/dangerwillrobinson.jpg
tags: 
  - name: Eval
    link: https://realpython.com/python-eval-function/
---
## Page Contents

- [Eval](#eval)
- [Literal_Eval](#literal_eval)
- [Examples](#examples)

## Eval

The Python built-in `eval()` function takes a string, and then executes that string as if it were a Python expression; i.e. as if it were a line of code.

Here are a couple of examples...

```python
print(eval("5 * 10"))
```

Output:

```text
50
```

```python
a = 2
b = 3
print(eval("a + b"))
```

Output:

```text
5
```

The real power here comes from the fact that we can read in external data, and then perform `eval()` on it.

But be careful...

Imagine you read in a line from an external file that contained this line:

```text
__import__('os').listdir()
```

```python
print(eval(line))
```

When I run this, I get this output:

```text
['.agents', '.git', '.github', '.venv', 'AGENTS.md', 'docs', 'LICENSE', 'Makefile', 'pyproject.toml', 'README.md', 'scripts', 'src', 'TODO.md']
```

So, you can see that I've managed to execute functions from the `os` package.

What if this was my input data?

![Bad Eval!](/assets/images/bad_eval.png){:style="width: 480px"}

(I shamelessly stole that image from this [Reddit thread](https://www.reddit.com/r/adventofcode/comments/zkoc0o/2022_day_13_got_some_weird_input_today_hope_none/){:target="_blank"}.)
Can you see how bad this would be?

For this reason, `eval()` is considered **unsafe**. Avoid it if you can, and only use it with input that you're sure of!

## Literal_Eval

The `ast.literal_eval()` function is much safer! It is able to parse a string as if it were a Python type, such as an `int`, `list`, `dict`, etc., but will **never** execute arbitrary code, call functions, or import modules.

*(Tip: when your input is also valid JSON — like nested lists of integers, strings, and dicts, as in 2022 Day 13 — `json.loads(data)` from the standard library is just as safe and noticeably faster than `ast.literal_eval()`, because it runs in C.)*

Imagine if you needed to read in some external data that looks like Python data types, and you want Python to treat the data as if it truly is a Python data type. For example, this input:

```text
[1,[2,[3,[4,[5,6,7]]]],8,9]
```

You can read it in like this:

```python
import ast

data = "[1,[2,[3,[4,[5,6,7]]]],8,9]"
thing = ast.literal_eval(data)

print(thing)
print(type(thing))
```

The output:

```text
[1, [2, [3, [4, [5, 6, 7]]]], 8, 9]
<class 'list'>
```

Neat, right?

## Examples

- [Parsing strings with escape sequences — 2015 Day 8](/2015/8)
- [Reading a nested list — 2022 Day 13](/2022/13)
