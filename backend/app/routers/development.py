"""/development — child development observation journal (Section 5.3)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.deps import audit, get_current_user, get_owned_family
from ..db import get_db
from ..models import Child, DevelopmentObservation, User
from ..schemas import ObservationCreate, ObservationOut

router = APIRouter(prefix="/development", tags=["development"])


def _load_child(db: Session, child_id: str, user: User) -> Child:
    child = db.scalar(select(Child).where(Child.id == child_id))
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    get_owned_family(child.family_id, user, db)  # enforces ownership
    return child


@router.post("/observations", response_model=ObservationOut, status_code=status.HTTP_201_CREATED)
def create_observation(payload: ObservationCreate, child_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """POST /development/observations?child_id=... to log an observation."""
    _load_child(db, child_id, user)
    obs = DevelopmentObservation(
        child_id=child_id,
        observed_at=payload.observed_at,
        category=payload.category,
        note=payload.note,
        created_by=user.id,
    )
    db.add(obs)
    db.commit()
    audit(db, user, "observation_created", f"Observasi '{payload.category}' untuk anak {child_id}")
    return obs


@router.get("/observations", response_model=list[ObservationOut])
def list_observations(
    child_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _load_child(db, child_id, user)
    return db.scalars(
        select(DevelopmentObservation)
        .where(DevelopmentObservation.child_id == child_id)
        .order_by(DevelopmentObservation.observed_at.desc())
    ).all()
