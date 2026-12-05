# Advent of Code 2026 — Day 1: Dusty Shed (Part 1)

## Story Context

Welcome to Advent of Code 2026! Bad weather has grounded the North Pole supply planes, leaving the Elves dangerously short on parts for this year's Christmas presents. Fortunately, there's a backup plan tucked away behind a rusty door on the edge of the complex — a giant Christmas train sitting in a dusty, cobweb-filled shed, ready to run along the old rail network. Naturally, the Elves have already volunteered **you** to take it out and bring back the supplies by December 12th.

Before the train can depart, the Elves need to locate **six remaining types of items** among hundreds of crates, tanks, boxes, and bins. Every container is labelled with a numeric ID indicating what it holds, and the Elves have handed you a list of every container's ID number — except the inventory records are long gone, so nobody remembers which ID corresponds to which item.

One group of Elves is hunting for **contraptions, gizmos, and apparatuses**, and one of them remembers they used to have *a lot* of all three.

## Rules & Input Format

- Your puzzle input is a list of integer container IDs, one per line.
- Each ID represents the type of item stored in a container, and the same ID can appear multiple times across the list.
- To help the Elves track down the gizmos, contraptions, and apparatuses, you need to identify the **three most frequently occurring IDs** in the list and multiply those three IDs together.

## Sample Input

```text
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
```

## Worked Trace

Counting how many times each container ID appears in the 21-line example gives:

| Container ID | Occurrences |
| :--- | ---: |
| `57` | 6 |
| `43` | 5 |
| `76` | 4 |
| `78` | 3 |
| `45` | 2 |
| `55` | 1 |

The three most common IDs are `57`, `43`, and `76`. Multiplying them together gives `57 × 43 × 76 = 186276`.

## Goal

**Analyse your list of container IDs — what do you get if you multiply together the three IDs that appear most often?**
