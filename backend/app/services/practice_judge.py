"""Optional private Piston-compatible execution worker. Compare outputs in the API."""

import asyncio
import json

import httpx
from fastapi import HTTPException

from app.core.config import settings

_slots = asyncio.Semaphore(4)
# This file is sent to the isolated worker. Never import or execute student code here.
_DRIVER = """
import json, contextlib, io, sys
sys.path.insert(0, ".")
with contextlib.redirect_stdout(io.StringIO()):
    import solution
    fn = getattr(solution, {name!r})
    values = [fn(*args) for args in json.loads(input())]
print(json.dumps(values, default=lambda x: sorted(x, key=repr), allow_nan=False))
"""


def grade_outputs(values, cases, compare):
    if not isinstance(values, list) or len(values) != len(cases):
        raise ValueError("Malformed result")

    def normalize(value):
        if compare == "unordered" and isinstance(value, list):
            return sorted(value, key=repr)
        return value

    return sum(
        normalize(got) == normalize(case["expected"])
        for got, case in zip(values, cases, strict=True)
    )


async def evaluate(problem, code: str) -> int:
    payload = {
        "language": "python",
        "version": "*",
        "files": [
            {"name": "main.py", "content": _DRIVER.format(name=problem.function_name)},
            {"name": "solution.py", "content": code},
        ],
        "stdin": json.dumps([case["args"] for case in problem.tests]) + "\n",
        "run_timeout": 3000,
        "run_memory_limit": 134217728,
    }
    try:
        async with (
            asyncio.timeout(12),
            _slots,
            httpx.AsyncClient(timeout=8, trust_env=False) as client,
        ):
            response = await client.post(settings.PRACTICE_RUNNER_URL, json=payload)
            response.raise_for_status()
            run = response.json()["run"]
            if run["code"] != 0:
                raise HTTPException(
                    422, "Code did not finish successfully on the verification worker."
                )
            return grade_outputs(
                json.loads(run["stdout"]), problem.tests, problem.compare
            )
    except (
        httpx.HTTPError,
        ValueError,
        KeyError,
        TypeError,
        TimeoutError,
        RecursionError,
    ) as exc:
        raise HTTPException(
            503, "Verification failed. This result was not saved."
        ) from exc
