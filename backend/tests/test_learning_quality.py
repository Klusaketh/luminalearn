import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.security import create_access_token
from app.models.content import Topic
from app.models.user import UserRole
from app.services import topic_guide
from app.services.practice_service import load_problems
from app.services.quiz_service import quiz_service
from tests.conftest import create_verified_learner

CLASSES = "/api/v1/classrooms"
QUIZ = "/api/v1/quiz"


@pytest.mark.parametrize(
    "title",
    [
        "Lists, Dictionaries & Comprehensions",
        "SQL JOINs",
        "Python Lists",
        "Linear Algebra",
        "Calculus",
        "Probability & Statistics",
        "Algorithms",
    ],
)
def test_offline_sets(title):
    items = quiz_service._get_curated_fallback_questions(title, 10)
    assert len({q["prompt"] for q in items}) == 10
    assert len({q["options"].index(q["correct_answer"]) for q in items}) > 1
    for q in items:
        assert len(set(q["options"])) == 3
        assert q["correct_answer"] not in q["misconception_map"]


@pytest.mark.asyncio
async def test_unsupported_topic_and_invalid_answers(authed_client):
    response = await authed_client.post(
        QUIZ + "/generate", json={"topic": "Unlisted topic"}
    )
    assert response.status_code == 503
    session = (
        await authed_client.post(QUIZ + "/generate", json={"topic": "Algorithms"})
    ).json()
    result = await authed_client.post(
        QUIZ + "/submit-answer",
        json={
            "session_id": session["id"],
            "question_id": session["questions"][0]["id"],
            "selected_answer": "invented",
        },
    )
    assert result.status_code == 422


@pytest.mark.asyncio
async def test_enrollment_scope_and_schedule(authed_client, async_client):
    async def teacher():
        user = await create_verified_learner(role=UserRole.TEACHER)
        return {"Authorization": "Bearer " + create_access_token(subject=str(user.id))}

    async def submit(topic):
        session = (
            await authed_client.post(QUIZ + "/generate", json={"topic": topic})
        ).json()
        q = session["questions"][0]
        response = await authed_client.post(
            QUIZ + "/submit-answer",
            json={
                "session_id": session["id"],
                "question_id": q["id"],
                "selected_answer": q["options"][0],
            },
        )
        assert response.status_code == 200

    owner = await teacher()
    plan = {"name": "Intro", "topics": ["Algorithms"]}
    assert (await authed_client.post(CLASSES, json=plan)).status_code == 403
    room = (await async_client.post(CLASSES, json=plan, headers=owner)).json()
    await submit("Algorithms")
    for _ in range(2):
        assert (
            await authed_client.post(CLASSES + "/join", json={"code": room["code"]})
        ).status_code == 200
    student_view = (await authed_client.get(CLASSES)).json()
    assert (
        len(student_view) == 1
        and "roster" not in student_view[0]
        and "code" not in student_view[0]
    )
    await submit("Algorithms")
    await submit("Calculus")
    assert (await async_client.get(CLASSES, headers=await teacher())).json() == []
    roster = (await async_client.get(CLASSES, headers=owner)).json()[0]["roster"]
    assert len(roster) == 1 and set(roster[0]["scores"]) == {"Algorithms"}
    assert roster[0]["scores"]["Algorithms"]["total"] == 1
    summaries = (await authed_client.get(QUIZ + "/masteries")).json()
    assert len(summaries) == 2 and all(t["next_review_at"] for t in summaries)
    assert (await authed_client.delete(CLASSES + "/" + room["id"])).status_code == 200
    assert (await async_client.get(CLASSES, headers=owner)).json()[0]["roster"] == []


@pytest.mark.asyncio
async def test_private_worker_overrides_client_counts(authed_client, monkeypatch):
    problem = load_problems()["two-sum"]
    total = len(problem.tests)
    body = {"code": problem.solution, "passed": total, "total": total}
    url = "/api/v1/practice/problems/two-sum/submissions"
    assert (await authed_client.post(url, json=body)).json()["solved"]
    monkeypatch.setattr(
        settings, "PRACTICE_RUNNER_URL", "https://runner.invalid/execute"
    )
    original = httpx.AsyncClient.post
    outputs = [None] * total

    async def fake(client, target, **kwargs):
        if target != settings.PRACTICE_RUNNER_URL:
            return await original(client, target, **kwargs)
        assert json.loads(kwargs["json"]["stdin"]) == [
            case["args"] for case in problem.tests
        ]
        return httpx.Response(
            200,
            request=httpx.Request("POST", target),
            json={"run": {"code": 0, "stdout": json.dumps(outputs)}},
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake)
    result = (await authed_client.post(url, json=body)).json()
    assert not result["solved"] and result["attempts"] == 1
    outputs[:] = [case["expected"] for case in problem.tests]
    assert (await authed_client.post(url, json={**body, "passed": 0})).json()["solved"]
    outputs.clear()
    assert (await authed_client.post(url, json=body)).status_code == 503


@pytest.mark.asyncio
async def test_guide_validation_and_cache(authed_client, monkeypatch):
    async with AsyncSessionLocal() as db:
        topic = await db.scalar(select(Topic).where(~Topic.lessons.any()))
    url = f"/api/v1/content/topics/{topic.id}/guide"
    gateway = SimpleNamespace(enabled=True, generate_text=AsyncMock())
    monkeypatch.setattr(topic_guide, "gemini_gateway", gateway)
    monkeypatch.setattr(topic_guide, "_guides", {})
    gateway.generate_text.return_value = SimpleNamespace(text="incomplete")
    assert (await authed_client.post(url)).status_code == 503
    guide = "Worked example\n" + "Detailed explanation. " * 12 + "\nSelf-check\nAnswer"
    gateway.generate_text.return_value = SimpleNamespace(text=guide)
    for _ in range(2):
        assert (await authed_client.post(url)).json()["guide"] == guide
    assert gateway.generate_text.await_count == 2
