"""/knowledge — curated Knowledge Base management (Section 10)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.deps import audit, get_current_admin
from ..db import get_db
from ..models import KnowledgeDocument, User
from ..schemas import KnowledgeDocumentCreate, KnowledgeDocumentOut

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/documents", response_model=KnowledgeDocumentOut, status_code=status.HTTP_201_CREATED)
def create_document(payload: KnowledgeDocumentCreate, user: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    doc = KnowledgeDocument(**payload.model_dump())
    db.add(doc)
    db.commit()
    audit(db, user, "kb_document_created", payload.title)
    return doc


@router.get("/documents", response_model=list[KnowledgeDocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.scalars(select(KnowledgeDocument).order_by(KnowledgeDocument.title)).all()


@router.get("/search", response_model=list[KnowledgeDocumentOut])
def search(
    q: str,
    age_group: str | None = None,
    limit: int = 5,
    db: Session = Depends(get_db),
):
    """Simple keyword search over approved KB documents."""
    q_l = q.lower()
    docs = db.scalars(select(KnowledgeDocument).where(KnowledgeDocument.status == "approved")).all()
    matches = [
        d for d in docs
        if q_l in d.title.lower() or q_l in d.content.lower()
    ]
    if age_group:
        matches = [d for d in matches if age_group in (d.age_groups or [])]
    return matches[:limit]
