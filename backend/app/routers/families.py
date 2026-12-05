"""/families and /children — family management, membership, child profiles."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.deps import audit, get_current_user, get_owned_family
from ..db import get_db
from ..models import Child, Family, FamilyMember, User
from ..schemas import (
    ChildCreate,
    ChildOut,
    ChildUpdate,
    FamilyCreate,
    FamilyMemberOut,
    FamilyOut,
)
from ..services.age import age_group_for_birth, compute_age

router = APIRouter(tags=["families"])


@router.post("/families", response_model=FamilyOut, status_code=status.HTTP_201_CREATED)
def create_family(payload: FamilyCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    family = Family(owner_id=user.id, name=payload.name)
    db.add(family)
    db.flush()
    db.add(FamilyMember(family_id=family.id, user_id=user.id, role="owner"))
    db.commit()
    audit(db, user, "family_created", f"Keluarga '{family.name}' dibuat")
    return family


@router.get("/families", response_model=list[FamilyOut])
def list_families(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role in ("admin_content", "admin_system"):
        return db.scalars(select(Family)).all()
    return db.scalars(
        select(Family).outerjoin(FamilyMember, FamilyMember.family_id == Family.id)
        .where(FamilyMember.user_id == user.id)
    ).all()


@router.get("/families/{family_id}", response_model=FamilyOut)
def get_family(family_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_owned_family(family_id, user, db)


@router.post("/families/{family_id}/members", response_model=FamilyMemberOut, status_code=status.HTTP_201_CREATED)
def add_member(
    family_id: str,
    payload: dict,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add an adult family member by their user id (payload: {"user_id": ..., "role": ...})."""
    family = get_owned_family(family_id, user, db)
    member_id = payload.get("user_id")
    if not member_id:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="user_id required")
    target = db.scalar(select(User).where(User.id == member_id))
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if family.owner_id == user.id and family.owner_id != target.id:
        # Only the family owner may add members.
        pass
    elif family.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the family owner may add members")
    existing = db.scalar(
        select(FamilyMember).where(FamilyMember.family_id == family_id, FamilyMember.user_id == member_id)
    )
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already a member")
    member = FamilyMember(family_id=family.id, user_id=member_id, role=payload.get("role", "member"))
    db.add(member)
    db.commit()
    audit(db, user, "family_member_added", f"Anggota ditambahkan ke keluarga {family.id}")
    return member


# ---------- children ----------
def _child_out(child: Child) -> ChildOut:
    out = ChildOut.model_validate(child)
    out.age = compute_age(child.birth_date)
    out.age_group = age_group_for_birth(child.birth_date)
    return out


@router.post("/children", response_model=ChildOut, status_code=status.HTTP_201_CREATED)
def create_child(payload: ChildCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a child profile under one of the user's families (payload.family_id)."""
    family = get_owned_family(payload.family_id, user, db)
    child = Child(
        family_id=family.id,
        name=payload.name,
        birth_date=payload.birth_date,
        notes=payload.notes,
    )
    db.add(child)
    db.commit()
    audit(db, user, "child_created", f"Profil anak '{child.name}' dibuat untuk keluarga {family.id}")
    return _child_out(child)


@router.get("/children", response_model=list[ChildOut])
def list_children(
    family_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Child)
    if family_id:
        # ownership is enforced at read time
        get_owned_family(family_id, user, db)
        stmt = stmt.where(Child.family_id == family_id)
    else:
        if user.role not in ("admin_content", "admin_system"):
            owned = db.scalars(
                select(Child.id).join(FamilyMember, FamilyMember.family_id == Child.family_id)
                .where(FamilyMember.user_id == user.id)
            ).all()
            stmt = stmt.where(Child.id.in_(owned))
    return [_child_out(c) for c in db.scalars(stmt).all()]


@router.get("/children/{child_id}", response_model=ChildOut)
def get_child(child_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    child = db.scalar(select(Child).where(Child.id == child_id))
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    get_owned_family(child.family_id, user, db)
    return _child_out(child)


@router.put("/children/{child_id}", response_model=ChildOut)
def update_child(child_id: str, payload: ChildUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    child = db.scalar(select(Child).where(Child.id == child_id))
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")
    get_owned_family(child.family_id, user, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(child, field, value)
    db.commit()
    audit(db, user, "child_updated", f"Profil anak {child.id} diperbarui")
    return _child_out(child)
