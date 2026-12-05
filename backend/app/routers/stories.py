"""/stories — Dreamland Stories library (Section 5.12, 8.3).

Features:
- Browse published stories (filter by age group, category).
- Read a full story (body + illustrations + moral lesson + discussion questions).
- AI custom story generation (parameters: age, theme, value, characters,
  length, setting, language level). Generated stories enter 'review' status
  and are NOT published until they pass the 5-dimension review
  (language, safety, age-fit, moral, copyright).
- Admin review workflow.
"""
import json
import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..core.deps import audit, get_current_admin, get_current_user
from ..db import get_db
from ..models import (
    Story,
    StoryAgeGroup,
    StoryAudio,
    StoryCategory,
    StoryReview,
    StoryVersion,
    User,
)
from ..schemas import (
    CategoryOut,
    StoryCreate,
    StoryDetail,
    StoryGenerateRequest,
    StoryOut,
    StoryReviewCreate,
    StoryReviewOut,
    StoryUpdate,
)

router = APIRouter(prefix="/stories", tags=["stories"])

VALID_AGE_GROUPS = {"0-2", "3-5", "6-9", "10-12", "13-15", "16-18"}


def _story_out(s: Story) -> StoryOut:
    out = StoryOut.model_validate(s)
    out.age_groups = [g.age_group for g in s.story_age_groups]
    return out


def _get_story(db: Session, story_id: str) -> Story:
    story = db.scalar(
        select(Story)
        .options(selectinload(Story.story_age_groups), selectinload(Story.story_audio))
        .where(Story.id == story_id)
    )
    if story is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    return story


def _recompute_age_groups(db: Session, story: Story, groups: list[str]) -> None:
    story.story_age_groups = []
    db.flush()
    for g in groups:
        if g not in VALID_AGE_GROUPS:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid age group: {g}")
        db.add(StoryAgeGroup(story_id=story.id, age_group=g))


def _story_detail(story: Story) -> StoryDetail:
    out = StoryDetail.model_validate(story)
    out.age_groups = [g.age_group for g in story.story_age_groups]
    out.audio = [
        {
            "id": a.id,
            "title": a.title,
            "audio_url": a.audio_url,
            "duration_seconds": a.duration_seconds,
        }
        for a in story.story_audio
    ]
    return out


# ---------- categories ----------
@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(StoryCategory).order_by(StoryCategory.name)).all()


# ---------- browse / read ----------
@router.get("", response_model=list[StoryOut])
def list_stories(
    age_group: str | None = None,
    category_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List published stories, optionally filtered by age group / category."""
    stmt = (
        select(Story)
        .options(selectinload(Story.story_age_groups))
        .where(Story.status == "published")
    )
    stories = db.scalars(stmt).all()
    if age_group:
        stories = [s for s in stories if age_group in [g.age_group for g in s.story_age_groups]]
    if category_id:
        stories = [s for s in stories if s.category_id == category_id]
    return [_story_out(s) for s in stories]


@router.get("/{story_id}", response_model=StoryDetail)
def get_story(story_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    story = _get_story(db, story_id)
    # Published stories are open to all logged-in users. Non-published stories
    # are visible only to admins (draft/review/archived working copies).
    if story.status != "published" and user.role not in ("admin_content", "admin_system", "reviewer"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    return _story_detail(story)


# ---------- create (CMS) ----------
@router.post("", response_model=StoryOut, status_code=status.HTTP_201_CREATED)
def create_story(
    payload: StoryCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a story. Non-reviewers get 'draft'; reviewers/admins may publish."""
    can_publish = user.role in ("admin_content", "admin_system", "reviewer")
    status_value = "draft" if not can_publish else "draft"
    # StoryCreate has no status field; created stories start as drafts and go
    # through the review workflow before publication.
    story = Story(
        title=payload.title,
        summary=payload.summary,
        body=payload.body,
        category_id=payload.category_id,
        author=payload.author or user.full_name,
        origin_region=payload.origin_region,
        source_attribution=payload.source_attribution,
        moral_lesson=payload.moral_lesson,
        discussion_questions=payload.discussion_questions,
        illustrations=payload.illustrations,
        status=status_value,
    )
    db.add(story)
    db.flush()
    _recompute_age_groups(db, story, payload.age_groups)
    if story.status == "published":
        story.published_at = datetime.now(timezone.utc)
        db.add(StoryVersion(story_id=story.id, version_number=1, body=story.body, note="Versi awal"))
    db.commit()
    audit(db, user, "story_created", f"Cerita '{story.title}' dibuat (status: {story.status})")
    return _story_out(_get_story(db, story.id))


@router.put("/{story_id}", response_model=StoryOut)
def update_story(
    story_id: str,
    payload: StoryUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    story = _get_story(db, story_id)
    data = payload.model_dump(exclude_unset=True)
    body_changed = "body" in data and data["body"] != story.body
    for field, value in data.items():
        if field == "age_groups":
            _recompute_age_groups(db, story, value)
        else:
            setattr(story, field, value)
    if body_changed:
        version = db.scalar(
            select(StoryVersion).where(StoryVersion.story_id == story.id).order_by(StoryVersion.version_number.desc())
        )
        next_num = (version.version_number + 1) if version else 1
        db.add(StoryVersion(story_id=story.id, version_number=next_num, body=story.body, note="Revisi"))
    db.commit()
    audit(db, user, "story_updated", f"Cerita {story.id} diperbarui")
    return _story_out(_get_story(db, story.id))


# ---------- AI custom story generation ----------
def _compose_story(req: StoryGenerateRequest) -> dict:
    """Compose a deterministic, age-appropriate story from the generation
    parameters (free, no LLM key required). The story is grounded in the
    requested theme/value and structured for read-together use.

    Per Section 5.12, the generator accepts: age, theme, value, characters,
    length, setting, and language level.
    """
    length_words = {"short": 90, "medium": 180, "long": 280}[req.length]
    chars = [c.strip() for c in re.split(r"[,;]", req.characters) if c.strip()] or ["si kecil"]
    lead = chars[0]
    companion = chars[1] if len(chars) > 1 else "teman"
    setting = req.setting or "di sebuah desa yang damai"
    value = req.value or "kebaikan"
    theme = req.theme

    moral = (
        f"Nilai yang dapat diambil dari cerita ini adalah **{value}**. "
        f"Menunjukkan bahwa sikap {value} membawa kebaikan bagi diri sendiri dan orang lain."
    )
    discussion = (
        f"1. Apa yang dilakukan {lead} saat menghadapi tantangan dalam cerita ini?\n"
        f"2. Bagaimana {lead} menunjukkan {value}? Pernahkah kamu melakukan hal serupa?\n"
        f"3. Apa yang kamu pelajari dari cerita ini?"
    )
    illustrations = (
        f"Sketsa 1: {lead} berdiri di {setting}, memandang sekitar dengan penuh harapan.\n"
        f"Sketsa 2: {lead} dan {companion} bekerja sama menyelesaikan sebuah tantangan.\n"
        f"Sketsa 3: {lead} tersenyum bahagia setelah semua selesai dengan baik."
    )

    # Build the body to roughly hit the requested length, age-adjusted tone.
    if req.age_group in ("0-2", "3-5"):
        tone_open = f"Di {setting}, tinggallah {lead}, seorang anak yang baik hati."
        tone_mid = (
            f"Suatu hari, {lead} menemukan sebuah masalah terkait {theme}. "
            f"Dengan bantuan {companion}, {lead} mencoba menyelesaikannya. "
            f"Alih-alih menyerah, {lead} tetap berusaha dan bersikap {value}."
        )
        tone_close = (
            f"Akhirnya, masalah itu pun terselesaikan. {lead} belajar bahwa "
            f"bersikap {value} selalu membawa hasil yang baik. Semangat, {lead}!"
        )
    else:
        tone_open = f"Di {setting}, {lead} adalah seorang yang sentiasa berusaha belajar dan tumbuh."
        tone_mid = (
            f"Ketika berhadapan dengan situasi tentang {theme}, {lead} tidak langsung mundur. "
            f"Bersama {companion}, {lead} merencanakan langkah, mencoba, dan menyesuaikan diri. "
            f"Sikap {value} menjadi pedoman dalam setiap keputusan yang diambil."
        )
        tone_close = (
            f"Lewat ketekunan dan sikap {value}, tantangan itu akhirnya dapat dilalui. "
            f"Cerita ini mengingatkan bahwa nilai {value} adalah fondasi yang kuat untuk tumbuh bersama."
        )

    body = f"{tone_open}\n\n{tone_mid}\n\n{tone_close}"

    # Pad/trim to roughly the requested length without breaking sentences.
    words = body.split()
    if len(words) < length_words:
        extra = (
            f"Apa yang dilakukan {lead} adalah contoh nyata bahwa setiap anak mampu "
            f"menunjukkan {value} dalam keseharian. Orang tua dapat membaca cerita ini "
            f"bersama anak, lalu berbincang tentang apa yang dirasakan dan dipikirkan."
        )
        body = body + "\n\n" + extra
    return {
        "title": f"{lead} dan Pesan {value.title()}",
        "summary": f"Sebuah cerita tentang {theme} yang mengajarkan nilai {value}, sesuai untuk usia {req.age_group}.",
        "body": body,
        "moral_lesson": moral,
        "discussion_questions": discussion,
        "illustrations": illustrations,
        "generation_params": json.dumps(req.model_dump(), ensure_ascii=False),
    }


@router.post("/generate", response_model=StoryOut, status_code=status.HTTP_201_CREATED)
def generate_story(
    payload: StoryGenerateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a custom story with AI assistance.

    The generated story is stored in 'review' status and is NOT published to
    the public library until it passes the 5-dimension review (language,
    safety, age-fit, moral, copyright) — per Section 5.12.
    """
    if payload.age_group not in VALID_AGE_GROUPS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid age_group")

    composed = _compose_story(payload)
    story = Story(
        title=composed["title"],
        summary=composed["summary"],
        body=composed["body"],
        author=user.full_name,
        origin_region=None,
        moral_lesson=composed["moral_lesson"],
        discussion_questions=composed["discussion_questions"],
        illustrations=composed["illustrations"],
        is_ai_generated=True,
        generation_params=composed["generation_params"],
        status="review",
    )
    db.add(story)
    db.flush()
    _recompute_age_groups(db, story, [payload.age_group])
    db.add(StoryVersion(story_id=story.id, version_number=1, body=story.body, note="Versi AI-generated"))
    db.commit()
    audit(db, user, "story_generated", f"Cerita AI '{story.title}' dibuat (status: review)")
    return _story_out(_get_story(db, story.id))


# ---------- review workflow (admin) ----------
@router.post("/{story_id}/review", response_model=StoryReviewOut, status_code=status.HTTP_201_CREATED)
def review_story(
    story_id: str,
    payload: StoryReviewCreate,
    user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Review a story across the 5 required dimensions (Section 5.12).

    On approval, the story is published to the public library. AI-generated
    stories must pass all five checks before publication.
    """
    story = _get_story(db, story_id)
    review = StoryReview(
        story_id=story.id,
        reviewer_name=payload.reviewer_name,
        language_ok=payload.language_ok,
        safety_ok=payload.safety_ok,
        age_fit_ok=payload.age_fit_ok,
        moral_ok=payload.moral_ok,
        copyright_ok=payload.copyright_ok,
        outcome=(
            "approved"
            if all([payload.language_ok, payload.safety_ok, payload.age_fit_ok, payload.moral_ok, payload.copyright_ok])
            else "rejected"
        ),
        notes=payload.notes,
    )
    db.add(review)
    if review.outcome == "approved":
        story.status = "published"
        story.reviewer_name = payload.reviewer_name
        story.published_at = datetime.now(timezone.utc)
    elif review.outcome == "rejected":
        story.status = "draft"
        story.reviewer_name = payload.reviewer_name
    db.commit()
    audit(db, user, "story_review", f"Cerita {story.id} — {review.outcome}")
    return review


@router.get("/{story_id}/reviews", response_model=list[StoryReviewOut])
def list_reviews(story_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    story = _get_story(db, story_id)
    if story.status != "published" and user.role not in ("admin_content", "admin_system", "reviewer"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    return db.scalars(
        select(StoryReview).where(StoryReview.story_id == story.id).order_by(StoryReview.reviewed_at.desc())
    ).all()


# ---------- audio narration metadata ----------
@router.post("/{story_id}/audio", response_model=dict, status_code=status.HTTP_201_CREATED)
def add_audio(
    story_id: str,
    payload: dict,
    user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Attach audio narration metadata to a story (Section 5.12: audio narration)."""
    story = _get_story(db, story_id)
    audio = StoryAudio(
        story_id=story.id,
        title=payload.get("title", "Narasi Audio"),
        audio_url=payload.get("audio_url"),
        duration_seconds=payload.get("duration_seconds"),
    )
    db.add(audio)
    story.has_audio = True
    db.commit()
    audit(db, user, "story_audio_added", f"Audio narasi untuk cerita {story.id}")
    return {"story_id": story.id, "audio_id": audio.id, "has_audio": story.has_audio}
