"""/consultations — AI Parenting Consultation (Section 5.9)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.deps import audit, get_current_user, get_owned_family
from ..db import get_db
from ..models import Child, Consultation, User
from ..schemas import ConsultationCreate, ConsultationResult
from ..services.age import age_group_for_birth
from ..services.ai import consult

router = APIRouter(prefix="/consultations", tags=["consultations"])


@router.post("", response_model=ConsultationResult, status_code=status.HTTP_201_CREATED)
async def create_consultation(
    payload: ConsultationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Ask the AI parenting assistant.

    Safety rules are enforced server-side: emergency indicators are
    escalated to human-help guidance and never answered as ordinary advice.
    """
    child = None
    age_group = None
    if payload.child_id:
        child = db.scalar(select(Child).where(Child.id == payload.child_id))
        if child is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
        get_owned_family(child.family_id, user, db)
        age_group = age_group_for_birth(child.birth_date)

    result = await consult(
        db, user_id=user.id, question=payload.question, child_id=payload.child_id, age_group=age_group
    )
    audit(db, user, "consultation_created", f"Konsultasi AI dibuat (escalated={result['escalated']})")
    return ConsultationResult(**result)


@router.get("", response_model=list[dict])
def list_consultations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Consultation).where(Consultation.user_id == user.id).order_by(Consultation.created_at.desc())
    ).all()
    return [
        {
            "consultation_id": r.id,
            "question": r.question,
            "age_group": r.age_group,
            "safety_flag": r.safety_flag,
            "created_at": r.created_at,
        }
        for r in rows
    ]
