"""/consents, access grants, /privacy — parental consent and data control
(Sections 2.2, 11.2 — approval, revocation, deletion)."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.deps import audit, get_current_user, get_owned_family
from ..db import get_db
from ..models import (
    AccessGrant,
    ConsentRecord,
    FamilyMember,
    User,
)
from ..schemas import (
    AccessGrantCreate,
    AccessGrantOut,
    ConsentCreate,
    ConsentOut,
    PrivacyAction,
)

router = APIRouter(tags=["consents"])


@router.post("/consents", response_model=ConsentOut, status_code=status.HTTP_201_CREATED)
def create_consent(payload: ConsentCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Record (or record a revocation of) a consent."""
    if payload.family_id:
        get_owned_family(payload.family_id, user, db)
    record = ConsentRecord(
        user_id=user.id,
        family_id=payload.family_id,
        purpose=payload.purpose,
        detail=payload.detail,
        granted=payload.granted,
    )
    db.add(record)
    db.commit()
    audit(db, user, "consent_recorded", f"{payload.purpose} (granted={payload.granted})")
    return record


@router.get("/consents", response_model=list[ConsentOut])
def list_consents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(
        select(ConsentRecord).where(ConsentRecord.user_id == user.id).order_by(ConsentRecord.created_at.desc())
    ).all()


# ---------- access grants (teacher/professional) ----------
@router.post("/access-grants", response_model=AccessGrantOut, status_code=status.HTTP_201_CREATED)
def create_access_grant(payload: AccessGrantCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Grant explicit, revocable access to a family's data for a professional."""
    family = get_owned_family(payload.family_id, user, db)
    if family.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the family owner grants access")
    grantee = db.scalar(select(User).where(User.email == payload.grantee_email))
    if grantee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grantee user not found")
    grant = AccessGrant(
        family_id=family.id,
        grantee_user_id=grantee.id,
        purpose=payload.purpose,
        granted_by_user_id=user.id,
    )
    db.add(grant)
    db.commit()
    audit(db, user, "access_granted", f"Izin akses diberikan kepada {grantee.email} ({payload.purpose})")
    return grant


@router.get("/access-grants", response_model=list[AccessGrantOut])
def list_access_grants(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = select(AccessGrant).where(AccessGrant.active.is_(True))
    if user.role not in ("admin_content", "admin_system"):
        # owners see grants on their families; grantees see grants to them
        from ..models import Family
        owned = db.scalars(
            select(Family.id).where(Family.owner_id == user.id)
        ).all()
        stmt = stmt.where(
            (AccessGrant.family_id.in_(owned)) | (AccessGrant.grantee_user_id == user.id)
        )
    return db.scalars(stmt).all()


@router.delete("/access-grants/{grant_id}", response_model=dict)
def revoke_access_grant(grant_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    grant = db.scalar(select(AccessGrant).where(AccessGrant.id == grant_id))
    if grant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Grant not found")
    family = get_owned_family(grant.family_id, user, db)
    if family.owner_id != user.id and grant.grantee_user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to revoke")
    grant.active = False
    grant.revoked_at = datetime.now(timezone.utc)
    db.commit()
    audit(db, user, "access_revoked", f"Izin akses {grant.id} dicabut")
    return {"grant_id": grant.id, "revoked": True}


# ---------- privacy ----------
@router.post("/privacy/action", response_model=dict)
def privacy_action(payload: PrivacyAction, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """User data-rights actions: deletion request or a summary of held data.

    Deletion is implemented as a request flag here; a production deployment
    would execute the retention/deletion workflow from Section 11.1.
    """
    if payload.action == "request_deletion":
        audit(db, user, "deletion_requested", "Pengguna meminta penghapusan data")
        return {
            "status": "deletion_requested",
            "detail": (
                f"Permintaan penghapusan data tercatat. Data akan dihapus/dianonymisasi "
                f"sesuai kebijakan retensi (default {settings.default_pii_retention_days} hari)."
            ),
        }
    # download_summary — report what data the account holds (non-sensitive)
    from ..models import Child, ConsentRecord as CR, Family, FamilyMember

    fams = db.scalars(select(Family).where(Family.owner_id == user.id)).all()
    kids = db.scalars(select(Child).where(Child.family_id.in_([f.id for f in fams]))).all() if fams else []
    consents = db.scalars(select(CR).where(CR.user_id == user.id)).all()
    grants = db.scalars(select(AccessGrant).where(AccessGrant.grantee_user_id == user.id)).all()
    return {
        "status": "summary",
        "families": len(fams),
        "children": len(kids),
        "consents": len(consents),
        "active_grants_as_grantee": len(grants),
    }
