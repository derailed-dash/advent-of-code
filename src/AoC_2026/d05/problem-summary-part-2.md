# Day 5: Rhythmic Factory — Part 2

## Story Context

Sometimes, while their code is compiling, the Elves have time for **more** than three button presses — so they want to know **every** number they can possibly make on the fancy microwave, regardless of how many presses it takes.

## Rules & Constraints

- **No press limit:** You may press buttons **any number of times**, starting from `0`.
- **4-digit display limit (`0` to `9999`):** The screen can display **at most four digits**. As a safety feature, if pressing a button would produce a value exceeding four digits (`> 9999`), that button **does nothing** and leaves the displayed value unchanged.
  - For example, `4096` → `[*2]` → `8192` works, whereas `8192` → `[*2]` would be `16384` (five digits), so it does nothing and stays `8192`.
- Every distinct reachable number is counted **once** in the sum.

## Sample Input

Reuses the Part 1 sample input:

```text
[9] [*9] [/2] [1->9] [oct] [bksp]
```

With unlimited presses and the 4-digit cap, summing every distinct reachable number gives **`35332647`**.

## Goal

**What is the sum of every number reachable in any number of button presses?**
