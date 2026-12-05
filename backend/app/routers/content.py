"""/academy, /references, /admin — content management (CMS) and curation."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..core.deps import audit, get_current_admin, get_current_user, get_owned_family
from ..db import get_db
from ..models import (
    Child,
    ContentAgeGroup,
    ContentReview,
    ContentCategory,
    LearningContent,
    Reference,
    User,
)
from ..schemas import (
    CategoryCreate,
    CategoryOut,
    LearningContentCreate,
    LearningContentOut,
    LearningContentUpdate,
    ReferenceCreate,
    ReferenceOut,
    ReviewCreate,
)

router = APIRouter(tags=["content"])


def _content_out(c: LearningContent) -> LearningContentOut:
    out = LearningContentOut.model_validate(c)
    out.age_groups = [g.age_group for g in c.content_age_groups]
    return out


def _get_content(db: Session, content_id: str) -> LearningContent:
    content = db.scalar(
        select(LearningContent).options(selectinload(LearningContent.content_age_groups))
        .where(LearningContent.id == content_id)
    )
    if content is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")
    return content


def _recompute_age_groups(db: Session, content: LearningContent, groups: list[str]) -> None:
    content.content_age_groups = []
    db.flush()
    for g in groups:
        db.add(ContentAgeGroup(content_id=content.id, age_group=g))


# ---------- categories ----------
@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, user: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    if db.scalar(select(ContentCategory).where(ContentCategory.name == payload.name)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category exists")
    category = ContentCategory(name=payload.name, description=payload.description)
    db.add(category)
    db.commit()
    audit(db, user, "category_created", payload.name)
    return category


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(ContentCategory).order_by(ContentCategory.name)).all()


# ---------- references ----------
@router.post("/references", response_model=ReferenceOut, status_code=status.HTTP_201_CREATED)
def create_reference(payload: ReferenceCreate, user: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    ref = Reference(**payload.model_dump())
    db.add(ref)
    db.commit()
    audit(db, user, "reference_created", payload.title)
    return ref


@router.get("/references", response_model=list[ReferenceOut])
def list_references(db: Session = Depends(get_db)):
    return db.scalars(select(Reference).order_by(Reference.title)).all()


# ---------- learning contents (Parenting Academy) ----------
@router.post("/academy/contents", response_model=LearningContentOut, status_code=status.HTTP_201_CREATED)
def create_content(payload: LearningContentCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Parenting Academy material. Non-admins may create drafts; publishing
    requires an admin/reviewer workflow."""
    content = LearningContent(
        title=payload.title,
        body=payload.body,
        category_id=payload.category_id,
        author=payload.author or (user.full_name if user.role != "admin_content" else None),
        reference_id=payload.reference_id,
        status=payload.status if user.role in ("admin_content", "admin_system", "reviewer") else "draft",
    )
    db.add(content)
    db.flush()
    _recompute_age_groups(db, content, payload.age_groups)
    if content.status == "published":
        content.published_at = datetime.now(timezone.utc)
    db.commit()
    audit(db, user, "content_created", f"Materi '{content.title}' dibuat (status: {content.status})")
    return _content_out(_get_content(db, content.id))


@router.get("/academy/contents", response_model=list[LearningContentOut])
def list_contents(
    age_group: str | None = None,
    family_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = (
        select(LearningContent)
        .options(selectinload(LearningContent.content_age_groups))
        .where(LearningContent.status == "published")
    )
    contents = db.scalars(stmt).all()
    if age_group:
        contents = [c for c in contents if age_group in [g.age_group for g in c.content_age_groups]]
    return [_content_out(c) for c in contents]


@router.get("/academy/contents/{content_id}", response_model=LearningContentOut)
def get_content(content_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _content_out(_get_content(db, content_id))


@router.put("/academy/contents/{content_id}", response_model=LearningContentOut)
def update_content(
    content_id: str,
    payload: LearningContentUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = _get_content(db, content_id)
    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] == "published" and content.status != "published":
        if user.role not in ("admin_content", "admin_system", "reviewer"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Publishing requires reviewer/admin")
        content.published_at = datetime.now(timezone.utc)
    for field, value in data.items():
        if field == "age_groups":
            _recompute_age_groups(db, content, value)
        else:
            setattr(content, field, value)
    db.commit()
    audit(db, user, "content_updated", f"Materi {content.id} diperbarui")
    return _content_out(_get_content(db, content.id))


# ---------- admin: review workflow ----------
@router.post("/admin/contents/{content_id}/review", response_model=dict)
def review_content(
    content_id: str,
    payload: ReviewCreate,
    user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    content = _get_content(db, content_id)
    review = ContentReview(
        content_id=content.id,
        reviewer_name=user.full_name,
        outcome=payload.outcome,
        notes=payload.notes,
    )
    db.add(review)
    if payload.outcome == "approved":
        content.status = "approved"
    elif payload.outcome == "rejected":
        content.status = "archived"
    else:
        content.status = "review"
    content.reviewer_name = user.full_name
    db.commit()
    audit(db, user, "content_review", f"Materi {content.id} — {payload.outcome}")
    return {"content_id": content.id, "status": content.status, "review_id": review.id}
