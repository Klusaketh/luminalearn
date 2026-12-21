"""Opt-in classrooms. Never expose personal submissions or pre-enrollment attempts."""

import secrets
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Integer, cast, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user, get_db
from app.models.classroom import Classroom, Enrollment
from app.models.quiz import QuizAttempt, QuizSession
from app.models.user import User, UserRole

router = APIRouter(prefix="/classrooms", tags=["Classrooms"])


class Plan(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=80)
    topics: list[str] = Field(min_length=1, max_length=16)


class Invitation(BaseModel):
    code: str = Field(min_length=1, max_length=32)


def educator(user: User) -> bool:
    return user.role in (UserRole.TEACHER, UserRole.ADMIN)


@router.post("", status_code=201)
async def create(
    plan: Plan,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    if not educator(user):
        raise HTTPException(403, "Educator access required.")
    if any(not t or len(t) > 150 for t in plan.topics) or len(
        {t.lower() for t in plan.topics}
    ) != len(plan.topics):
        raise HTTPException(422, "Use distinct topics of 1–150 characters.")
    room = Classroom(
        name=plan.name,
        topics=plan.topics,
        owner=user.id,
        code=secrets.token_urlsafe(12),
    )
    db.add(room)
    await db.commit()
    return {"id": room.id, "code": room.code}


@router.post("/join")
async def join(
    invite: Invitation,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    if user.role != UserRole.STUDENT:
        raise HTTPException(403, "Student access required.")
    room = await db.scalar(
        select(Classroom).where(Classroom.code == invite.code.strip())
    )
    if not room:
        raise HTTPException(404, "Check your class code.")
    if not await db.get(Enrollment, (room.id, user.id)):
        db.add(Enrollment(room=room.id, learner=user.id))
        try:
            await db.commit()
        except IntegrityError:
            await db.rollback()
            raise HTTPException(409, "Refresh your classes and try again.") from None
    return {"name": room.name}


@router.delete("/{room_id}")
async def leave(
    room_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_active_user),
):
    enrollment = await db.get(Enrollment, (room_id, user.id))
    if not enrollment:
        raise HTTPException(404, "Enrollment not found.")
    await db.delete(enrollment)
    await db.commit()
    return {"left": True}


@router.get("")
async def rooms(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_active_user)
):
    if not educator(user):
        query = select(Classroom).join(Enrollment).where(Enrollment.learner == user.id)
        return [
            {"id": c.id, "name": c.name, "topics": c.topics}
            for c in await db.scalars(query)
        ]
    result = []
    for room in await db.scalars(select(Classroom).where(Classroom.owner == user.id)):
        members = await db.execute(
            select(User.id, User.full_name)
            .join(Enrollment)
            .where(Enrollment.room == room.id)
        )
        roster = {uid: {"name": name, "scores": {}} for uid, name in members}
        topic = func.lower(QuizSession.topic_title)
        labels = {t.lower(): t for t in room.topics}
        scores = (
            select(
                QuizAttempt.user_id,
                topic,
                func.count(),
                func.sum(cast(QuizAttempt.is_correct, Integer)),
            )
            .select_from(QuizAttempt)
            .join(QuizSession, QuizSession.id == QuizAttempt.session_id)
            .join(Enrollment, Enrollment.learner == QuizAttempt.user_id)
            .where(
                Enrollment.room == room.id,
                QuizAttempt.created_at >= Enrollment.joined,
                topic.in_(labels.keys()),
            )
            .group_by(QuizAttempt.user_id, topic)
        )
        for uid, key, total, correct in await db.execute(scores):
            if uid in roster:
                roster[uid]["scores"][labels[key]] = {
                    "total": total,
                    "correct": correct,
                }
        result.append(
            {
                "id": room.id,
                "name": room.name,
                "topics": room.topics,
                "code": room.code,
                "roster": list(roster.values()),
            }
        )
    return result
