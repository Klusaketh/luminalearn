# LuminaLearn coding practice

This folder holds the problems for the coding sandbox (`/practice` in the web app). Learners write Python in the browser, run it against each problem's tests, climb a hint ladder, and ask the Socratic tutor for help.

## How solutions are run

Code runs **in the learner's browser** with [Pyodide](https://pyodide.org) (Python compiled to WebAssembly) inside a Web Worker. The FastAPI process never executes learner code. An optional private worker can run a second check before saving. The page stops the worker after a time limit, so an infinite loop cannot freeze the tab.

[`harness.py`](harness.py) judges a solution. The API sends it to the browser with each problem, and the backend test suite runs it against every reference solution, so the browser and the tests always agree.

## Layout

```
content/practice/
  harness.py                       runs a solution against tests (browser and test suite)
  problems/<slug>/
    problem.json                   metadata, hints and tests
    statement.md                   the problem statement shown to learners (Markdown, KaTeX math)
    starter.py                     the code the editor starts with
    solution.py                    a reference solution; never sent to the browser
```

## problem.json

```json
{
  "title": "Two Sum",
  "difficulty": "Easy",
  "order": 1,
  "tags": ["Arrays", "Hashing"],
  "related_topic": "hash-functions-collisions",
  "function": "two_sum",
  "compare": "exact",
  "hints": ["nudge", "scaffold", "parallel example"],
  "tests": [{ "args": [[2, 7, 11, 15], 9], "expected": [0, 1] }]
}
```

- `difficulty` is `Easy`, `Medium` or `Hard`. `order` sets the position in the list.
- `related_topic` is a topic slug from `content/subjects/data-structures-and-algorithms/syllabus.json`; the problem page links to that lesson.
- `function` is the name the tests call with `*args`. Results are compared as JSON data: tuples become lists and sets become sorted lists.
- `compare` is `exact`, or `unordered` when the order of a returned list does not matter.
- `hints` are exactly three, matching the tutor's hint ladder: a nudge, a scaffold, and a parallel example from a different problem. A hint never contains the full solution.
- Write at least five tests, including edge cases such as empty input, a single element, duplicates and negative numbers.

## Checks

```bash
cd backend && pytest tests/test_practice.py
```

The tests require every reference solution to pass all of its tests, every starter to fail at least one, every `related_topic` to exist, and every problem to have a statement and three hints.

## Verifying saved runs

By default, progress is personal and unverified. To enable independent evaluation, set the backend environment variable `PRACTICE_RUNNER_URL` to the full execute endpoint of a private, isolated Piston-compatible worker with Python installed. Keep the worker separate from the API and database. Limit network access, output size, memory, CPU and concurrent executions at the worker. Do not send learner code to an unapproved public service.

With this setting enabled, the API sends the solution and test arguments to the worker and compares its outputs with the expected results locally. Only verified runs count toward progress in this mode. Existing browser-only records stay in the database. Worker failures do not fall back to accepting the browser's scores. These are public practice cases, so passing them is insufficient evidence for a proctored exam.
