"""Reviewed offline items: prompt | answer | distractors | rationale."""

from random import SystemRandom

from fastapi import HTTPException

_rng = SystemRandom()
_BANK = {
    "lists, dictionaries & comprehensions": """
What is [n*n for n in range(3)]?|[0,1,4]|[1,4,9]|[0,1,2]|The input is zero through two and each value is squared.
What does list({1:2,3:4}) produce in modern Python?|[1,3]|[2,4]|[1,2,3,4]|Dictionary iteration yields keys in insertion order.
What is len({1:2,1:5})?|1|2|5|The second assignment replaces the first value.
Which can be a dictionary key?|(1,2)|[1,2]|{1,2}|A tuple of integers is hashable.
What is {}.get("k",7)?|7|None|KeyError|The default applies when the key is absent.
Which expression copies the outer list a?|a[:]|a.clear()|a.sort()|A full slice allocates a new list.
What does [n for n in [0,2,4] if n] produce?|[2,4]|[0,2,4]|[0]|Zero is false in a condition.
What is len({x%2 for x in range(6)})?|2|6|3|The only distinct remainders are zero and one.
What does {x:x+1 for x in [2]} return?|{2:3}|{3:2}|[3]|The expression before the colon supplies the key.
What is [2,4,6][1:]?|[4,6]|[2]|[2,4]|The slice starts at position one and runs to the end.
""",
    "python lists": """
What does [2,4,6][-1] return?|6|2|4|Negative indices count from the end.
What is [1,2,3][1:3]?|[2,3]|[1,2]|[2]|The start is included and the stop is excluded.
What does a.append(3) return for a normal list?|None|3|The updated list|Append changes a in place.
Which operation removes and returns the last item of a nonempty list a?|a.pop()|a.clear()|a.remove(-1)|Pop defaults to the last index.
Which creates a shallow copy of list a?|a[:]|b = a|a.append(a)|A full slice builds a separate outer list.
What is [1] * 3?|[1,1,1]|[3]|3|List multiplication repeats the sequence.
What is len([[1,2],3])?|2|3|1|Only outer items count.
Which adds two individual integers to list a?|a.extend([1,2])|a.append([1,2])|a.insert(0,[1,2])|Extend iterates through the new items.
What is [3,1,3].index(3)?|0|2|1|Index returns the first matching position.
What happens when reading [4][1]?|IndexError|None|4|The only valid nonnegative index here is zero.
""",
    "sql joins": """
Which join returns matched pairs only?|INNER JOIN|LEFT JOIN|FULL OUTER JOIN|An inner join excludes unmatched rows.
Which join guarantees every left row survives before filtering?|LEFT JOIN|INNER JOIN|RIGHT JOIN|A left join pads missing right columns with NULL.
How many rows result from 3 rows CROSS JOIN 4 rows?|12|7|4|Every left row pairs with each right row.
How many pairs match a key found twice on the left and three times on the right?|6|3|5|An equality join emits every matching combination.
Which join preserves unmatched rows on both sides?|FULL OUTER JOIN|RIGHT JOIN|INNER JOIN|Both inputs contribute unmatched rows.
Does NULL = NULL produce a match in a standard equality join?|No|Yes|Only with integers|SQL equality yields unknown for NULL operands.
How can a table relate employees to their managers in that same table?|Self join using aliases|UNION ALL|CROSS JOIN without a condition|Aliases distinguish two roles of the same relation.
Where should a right-side status condition go to preserve all left rows in a LEFT JOIN?|In ON|In WHERE as r.status = 1|In ORDER BY|ON restricts matches before null padding.
Which counts actual matched right IDs after a LEFT JOIN if r.id is non-null in its table?|COUNT(r.id)|COUNT(*)|COUNT(1)|COUNT of a column ignores NULL placeholders.
Which predicate finds unmatched rows after a LEFT JOIN on a non-null right key?|r.id IS NULL|r.id = NULL|r.id IS NOT NULL|Unmatched rows have a null-padded key.
""",
    "calculus": """
Differentiate x³.|3x²|x²|3x|Apply the power rule.
What is the derivative of sin(x) in radians?|cos(x)|−cos(x)|−sin(x)|The sine slope is cosine.
Evaluate the integral of 2x from 0 to 3.|9|6|3|Evaluate x² at the endpoints and subtract.
Find the limit of sin(x)/x as x approaches zero.|1|0|Infinity|In radians sine is asymptotic to x near zero.
Differentiate exp(2x).|2 exp(2x)|exp(2x)|exp(x)|The chain rule contributes a factor of two.
Differentiate ln(x) for x positive.|1/x|x|ln(x)|The logarithm has reciprocal slope.
Where is the minimum of (x−4)²?|4|−4|0|The square is smallest when its base vanishes.
What is the second derivative of 5x²?|10|5|10x|Differentiate 10x once more.
Sum 1 + 1/2 + 1/4 + ...|2|1|Diverges|Use 1/(1−r) with ratio one half.
Which rule differentiates x sin(x) directly?|Product rule|Quotient rule alone|Constant rule|Both factors vary with x.
""",
    "linear algebra": """
What is the determinant of [[2,0],[0,3]]?|6|5|0|Multiply the diagonal entries of a triangular matrix.
What is the rank of a zero matrix?|0|1|Its row count|It has no independent columns.
Which dot product indicates orthogonality of real vectors?|0|1|−1|Orthogonal vectors have zero inner product.
What are the eigenvalues of diag(3,7)?|3 and 7|0 and 10|1 and 1|A diagonal matrix scales each coordinate axis by its diagonal entry.
What shape is a 2×3 matrix times a 3×4 matrix?|2×4|3×3|4×2|The outer dimensions determine the result.
What is the Euclidean norm of (3,4)?|5|7|25|Take the square root of 9 plus 16.
Which determinant makes a square matrix singular?|0|1|−1|Zero determinant means no inverse exists.
What is the dimension of the span of (1,2) and (2,4)?|1|2|0|The second vector is twice the first.
What is the trace of [[1,2],[3,4]]?|5|10|−2|Add the main diagonal entries.
A matrix has 5 columns and rank 3. What is its nullity?|2|3|8|Rank plus nullity equals the number of columns.
""",
    "probability": """
What is the probability of two heads in two independent fair flips?|1/4|1/2|3/4|Multiply the two half probabilities.
If P(A)=0.3, what is P(not A)?|0.7|0.3|1.3|Complement probabilities sum to one.
What is the expected value of a fair six-sided die numbered 1 to 6?|3.5|3|6|Average the six equally likely outcomes.
What is the variance of a constant?|0|1|The constant|There is no spread around its mean.
What is P(A given B) when P(A and B)=0.2 and P(B)=0.5?|0.4|0.1|0.7|Divide the intersection by the conditioning probability.
For disjoint events of probabilities 0.2 and 0.3, find the union probability.|0.5|0.06|0.1|There is no overlap to subtract.
If X has variance 3, what is the variance of 2X?|12|6|3|Variance scales by the square of the multiplier.
What is the median of 1, 3, 100?|3|1|100|The median is the middle ordered value.
What is the probability of at least one head in two independent fair flips?|3/4|1/4|1/2|Subtract the probability of two tails from one.
Which distribution counts successes in n independent trials with fixed success probability?|Binomial|Uniform continuous|Exponential|The count is a sum of independent identical Bernoulli variables.
""",
    "algorithms": """
Which traversal finds minimum edge counts from one vertex in an unweighted graph?|BFS|DFS|Inorder|BFS expands vertices in distance layers.
What does standard binary search require of an array?|Sorted order|Distinct elements|Even length|Order lets the search discard a half.
What is the worst-case time for standard merge sort?|Θ(n log n)|Θ(n²)|Θ(log n)|Each of logarithmically many levels takes linear work.
What stops a terminating recursive descent?|Base case|Global variable|Extra loop|The base case returns without recurring.
Which structure implements FIFO?|Queue|Stack|Max heap|The first inserted element leaves first.
What is the worst-case time to scan an unsorted array for a missing element?|Θ(n)|Θ(1)|Θ(log n)|Every item must be inspected.
Which weights are sufficient for standard Dijkstra correctness?|Nonnegative|All negative|Any real weights|Negative edges can invalidate a settled distance.
What does memoization store?|Previously computed results|Only input sizes|Only failed calls|Repeated subproblems can reuse their results.
Which structure supports efficient repeated extraction of the smallest key?|Min heap|FIFO queue|Unsorted stack|A min heap maintains a minimum at its root.
Which property defines stable sorting?|Equal keys retain relative order|Constant memory|Linear time|Stability concerns ties and original order.
""",
}
_ALIASES = {
    "probability & statistics": "probability",
    "mathematics": "mixed",
    "python list": "python lists",
    "sql join": "sql joins",
    "joins": "sql joins",
    "data structures and algorithms": "algorithms",
}


def offline_questions(topic: str, count: int) -> list[dict]:
    key = " ".join(topic.casefold().split())
    key = _ALIASES.get(key, key)
    bank = _BANK.get(key, "")
    if key == "mixed":
        bank = "".join(_BANK[k] for k in ("calculus", "linear algebra", "probability"))
    rows = bank.strip().splitlines()
    rows = [row for row in rows if row]
    if len(rows) < count:
        raise HTTPException(
            503,
            "No offline quiz for this topic. Try a preset, SQL JOINs or Python Lists, or retry when AI is available.",
        )
    result = []
    for row in _rng.sample(rows, count):
        prompt, answer, wrong, other, why = row.split("|")
        result.append(
            {
                "prompt": prompt,
                "options": [answer, wrong, other],
                "correct_answer": answer,
                "explanation": why,
                "blooms_level": "understanding",
                "source_reference": "LuminaLearn offline bank",
                "misconception_map": {wrong: why, other: why},
            }
        )
    return result


def distribute_answers(items: list[dict]) -> list[dict]:
    """Shuffle before persistence. Retry one position if every answer aligns."""
    positions = set()
    for item in items:
        _rng.shuffle(item["options"])
        positions.add(item["options"].index(item["correct_answer"]))
    if len(items) > 1 and len(positions) == 1:
        options = _rng.choice(items)["options"]
        old = positions.pop()
        new = _rng.choice([index for index in range(len(options)) if index != old])
        options[old], options[new] = options[new], options[old]
    return items
