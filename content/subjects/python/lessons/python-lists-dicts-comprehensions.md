---
lesson: python-lists-dicts-comprehensions
title: Lists, Dictionaries & Comprehensions
summary: Turn a sequence of quiz attempts into a reliable report without losing repeated scores or counting the same learner twice.
minutes: 45
type: theory
objectives:
  - Select a list, dictionary or set based on what one entry represents
  - Trace slicing and explain the effect of a shallow copy
  - Build and test a comprehension with a condition
  - Aggregate repeated observations without overwriting useful data
---

## Introduction

A teacher downloads four quiz results. Three students took the quiz. One of them tried twice. The teacher wants to know how many attempts passed and which students still need help. Are these the same question? Consider one student who scored 40 on Monday and 90 on Tuesday. That student contributed a failed attempt, but their latest result might justify moving on.

The important decision happens before writing a loop. Decide whether one entry represents an attempt, a student or a unique name on a list. A list can keep every attempt in order. A dictionary can associate each student ID with one current value. A set can tell you who appears in one group but is missing from another. The examples below build a small report and show how each choice changes the result.

## Core theory

### Lists record order and repetition

A list is an ordered, mutable sequence. Positions begin at zero. Negative indices count from the right, so the last item is at index -1 when the list is nonempty. Reading a single position outside the available range raises IndexError. A slice is more forgiving. It returns a new list containing the selected references, even when the requested stop exceeds the length.

In the expression scores[1:4], position 1 belongs to the result and position 4 does not. This convention makes it easy to split a sequence into two adjacent sections. For any cut position k, the concatenation of scores[:k] and scores[k:] reconstructs the original order. An optional third component controls the step. A step of two visits every other position. A negative step walks backwards. Zero cannot move the position and therefore raises ValueError.

Assigning a list to a second variable creates another name for the same object. A full slice makes a new outer list. When those elements are themselves mutable lists, both outer lists still refer to the same inner objects. Choose the depth of a copy deliberately. If each row is a list of integers, copying each row is often sufficient.

### Dictionaries associate keys with values

A dictionary maps each distinct key to a value. Python uses the hash of a key to find candidate entries and checks equality to distinguish keys. A key must be hashable. Strings and integers are common choices. A list cannot serve as a dictionary key because its contents can change. A tuple of immutable, hashable parts can serve as a composite key such as a student ID and a subject code.

Assignment to an existing key replaces its value. That is useful for a report of latest attempts when input arrives in chronological order. It would be a mistake in a report that requires every score. For a history, store a list under each key and append each observation. For a count, use the previous value plus one. Reading counts.get(key, 0) supplies a starting value without inserting anything until the assignment happens.

### Comprehensions express one transformation

Read a list comprehension in three steps. First locate the input following the word for. Then read any filter following if. Finally apply the expression at the beginning to each remaining item. The expression runs only for items that pass the filter. Dictionary comprehensions follow the same idea and produce key and value pairs. If two rows yield the same key, the last value wins.

A set comprehension keeps unique results. Sets support intersection, union and difference. A difference is directional. Subtracting submitted IDs from enrolled IDs finds missing submissions. Reversing the order finds submissions from unknown IDs. Both checks are useful, and confusing them can send reminders to the wrong people.

## Worked examples

### Example 1: Count attempts and learners separately

Assume that the following rows are already ordered by time. The pass mark is 60. Predict the length of the first result before running the example.

```python
rows = [("A", 40), ("B", 60), ("A", 90), ("C", 55)]
passed = [sid for sid, score in rows if score >= 60]
latest = {sid: score for sid, score in rows}
review = [sid for sid, score in latest.items() if score < 60]
print(passed)
print(latest)
print(review)
```

```text
['B', 'A']
{'A': 90, 'B': 60, 'C': 55}
['C']
```

The first attempt by A does not appear in passed. B meets the threshold exactly. The second attempt by A replaces the stored score of 40 with 90. C remains below the threshold. If the file is sorted by student name and score instead of time, the last observation may have no connection to recency. Check that assumption before adopting this solution.

### Example 2: Keep all attempts and find missing submissions

The teacher now wants a mean for every participant. A dictionary of lists preserves the complete history. The enrollment set includes an extra student D who has no attempt.

```python
rows = [("A", 40), ("B", 60), ("A", 90), ("C", 55)]
history = {}
for sid, score in rows:
    history.setdefault(sid, []).append(score)
means = {sid: sum(group) / len(group) for sid, group in history.items()}
missing = {"A", "B", "C", "D"} - set(history)
print(means)
print(sorted(missing))
```

```text
{'A': 65.0, 'B': 60.0, 'C': 55.0}
['D']
```

Each key enters the dictionary when its first score arrives. Every stored group therefore has at least one element, so division by zero is impossible in this example. D is absent from the dictionary. Assigning D a zero would change a missing observation into an observed failure.

### Example 3: Check the depth of a copy

```python
original = [[40], [60]]
shallow = original[:]
independent = [row[:] for row in original]
shallow[0].append(90)
print(original)
print(independent)
```

```text
[[40, 90], [60]]
[[40], [60]]
```

The append operation modifies an inner list shared by original and shallow. The independent version contains separate rows. If you replace shallow[0] with a fresh list instead, only the outer list named shallow receives that new reference.

## Applications

An attendance system can keep every check-in as an ordered event while using a set of student IDs to count unique visitors. A shopping basket can map product codes to quantities. A text analysis program can count words with a dictionary and keep the original sequence for phrase searches. In each case, define the question first and keep the original observations if future reports may need a different grouping.

## Common mistakes

- Assigning the result of append to the original variable loses the reference because append returns None.
- Using one shared empty list for several dictionary keys causes one student's scores to appear under other names. Create a fresh list per key.
- Removing items from a list while iterating through it can skip adjacent matches. Build a filtered list instead.
- Using a display name as a key can silently merge two different students. Choose a stable unique identifier.

## Revision notes

Keep a list for ordered events, a dictionary for keyed lookup and a set for membership. Trace repeated keys explicitly. Check the empty input, a value exactly at the threshold, a repeated student and a missing student. Each case tests a different assumption in the report.

## Practice questions

:::question basic
What is the result of [7, 8, 9][1:9]?
:::answer
The result is [8, 9]. The slice begins at index one and the oversized stop is clipped to the available length.
:::

:::question basic
Which expression keeps only positive numbers from values?
:::answer
Use [x for x in values if x > 0]. The filter runs before the expression, so zero and negative numbers are excluded.
:::

:::question intermediate
A receives 90 first and 40 later. What does the dictionary in Example 1 store for A?
:::answer
It stores 40 because the later assignment replaces 90. To report the best score, keep the maximum of the previous and incoming scores instead.
:::

:::question intermediate
Why does set(history) give the IDs instead of the score groups?
:::answer
Iterating over a dictionary yields its keys. The set constructor consumes that iteration, so each student ID becomes one member.
:::

:::question advanced
How can you compute means without storing every score?
:::answer
Keep a running sum and count for each student. Add the new score to the sum and increment the count for each observation. Divide once per student at the end. Storage then depends on the number of students instead of the total number of attempts.
:::

## Further learning

Add a timestamp to every row and deliberately shuffle the input. Design a report that compares timestamps before replacing a stored observation. Decide how equal timestamps should be handled and write an example that checks your decision.
