"""Database models — mirrors Section 8 (struktur database utama) of the spec.

Identity keys use UUID stored as 36-char strings for portability between
SQLite (dev) and PostgreSQL (production). Timestamps are stored in UTC.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """Accounts. On MVP there are no independent child accounts —
    children only exist as profiles under a parent/guardian account."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="parent")
    # parent | admin_content | admin_system | professional | reviewer
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    families: Mapped[list["Family"]] = relationship(
        "Family", back_populates="owner", cascade="all, delete-orphan"
    )


class Family(Base):
    __tablename__ = "families"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    owner_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    owner: Mapped["User"] = relationship("User", back_populates="families")
    members: Mapped[list["FamilyMember"]] = relationship(
        "FamilyMember", back_populates="family", cascade="all, delete-orphan"
    )
    children: Mapped[list["Child"]] = relationship(
        "Child", back_populates="family", cascade="all, delete-orphan"
    )


class FamilyMember(Base):
    """Family membership + role (adult members only on MVP)."""

    __tablename__ = "family_members"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="member")
    # owner | member
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    family: Mapped["Family"] = relationship("Family", back_populates="members")
    user: Mapped["User"] = relationship("User")

    __table_args__ = (UniqueConstraint("family_id", "user_id", name="uq_family_member"),)


class Child(Base):
    """Child profile — always controlled by a parent/guardian."""

    __tablename__ = "children"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    birth_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    family: Mapped["Family"] = relationship("Family", back_populates="children")


class ConsentRecord(Base):
    """Tracks parental consent: what was consented to, when, by whom."""

    __tablename__ = "consent_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    family_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("families.id"), nullable=True)
    purpose: Mapped[str] = mapped_column(String(120), nullable=False)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    granted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class AccessGrant(Base):
    """Explicit, revocable access for teachers/professionals to a family's data."""

    __tablename__ = "access_grants"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    grantee_user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    purpose: Mapped[str] = mapped_column(String(120), nullable=False)
    granted_by_user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ContentCategory(Base):
    __tablename__ = "content_categories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class Reference(Base):
    """Scientific / professional source (WHO, IDAI, HIMPSI, etc.)."""

    __tablename__ = "references"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    author_or_publisher: Mapped[str | None] = mapped_column(String(255), nullable=True)
    url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    year: Mapped[int | None] = mapped_column(nullable=True)
    expertise_field: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reviewer_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    validation_status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")
    # draft | pending | approved | rejected
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class LearningContent(Base):
    """Educational material (Parenting Academy etc.)."""

    __tablename__ = "learning_contents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    category_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("content_categories.id", ondelete="SET NULL"), nullable=True
    )
    author: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reference_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("references.id", ondelete="SET NULL"), nullable=True
    )
    reviewer_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")
    # draft | review | approved | published | archived
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now, nullable=False
    )

    content_age_groups: Mapped[list["ContentAgeGroup"]] = relationship(
        "ContentAgeGroup", back_populates="content", cascade="all, delete-orphan"
    )


class ContentAgeGroup(Base):
    __tablename__ = "content_age_groups"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    content_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("learning_contents.id", ondelete="CASCADE"), nullable=False
    )
    age_group: Mapped[str] = mapped_column(String(20), nullable=False)
    # 0-2 | 3-5 | 6-9 | 10-12 | 13-15 | 16-18

    content: Mapped["LearningContent"] = relationship("LearningContent", back_populates="content_age_groups")

    __table_args__ = (UniqueConstraint("content_id", "age_group", name="uq_content_age"),)


class ContentReview(Base):
    """Review history for content (Section 5.1: reviewer + dates)."""

    __tablename__ = "content_reviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    content_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("learning_contents.id", ondelete="CASCADE"), nullable=False
    )
    reviewer_name: Mapped[str] = mapped_column(String(120), nullable=False)
    outcome: Mapped[str] = mapped_column(String(20), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class DevelopmentObservation(Base):
    """Parent observation journal for a child."""

    __tablename__ = "development_observations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False
    )
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    category: Mapped[str] = mapped_column(String(120), nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False)
    created_by: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class KnowledgeDocument(Base):
    """A document in the curated Knowledge Base (Section 10)."""

    __tablename__ = "knowledge_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reference_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("references.id", ondelete="SET NULL"), nullable=True
    )
    age_groups: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="approved")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class Consultation(Base):
    """One AI consultation session for a family/child context."""

    __tablename__ = "consultations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    child_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="SET NULL"), nullable=True
    )
    question: Mapped[str] = mapped_column(Text, nullable=False)
    age_group: Mapped[str | None] = mapped_column(String(20), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    safety_flag: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class ConsultationMessage(Base):
    __tablename__ = "consultation_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    consultation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("consultations.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant | system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sources: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    safety_flag: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class SafetyEvent(Base):
    """Recorded safety incidents (spec 13: reviewer reviews safety incidents)."""

    __tablename__ = "safety_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    kind: Mapped[str] = mapped_column(String(60), nullable=False)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    consultation_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("consultations.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class AuditLog(Base):
    """Important actions are recorded here; sensitive data never enters logs."""

    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)  # sanitized — no PII
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


# ---------- Finance (Section 8.2) ----------
# Financial data is deliberately separate from child development data and has
# its own access control (spec 5.10 / 8.2 / 11.1.9).

class FamilyFinanceProfile(Base):
    """Per-family financial preferences/settings."""

    __tablename__ = "family_finance_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="IDR")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class FinanceCategory(Base):
    """Household income/expense categories (seeded, global)."""

    __tablename__ = "finance_categories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    kind: Mapped[str] = mapped_column(String(10), nullable=False)  # income | expense
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    __table_args__ = (UniqueConstraint("name", "kind", name="uq_finance_category"),)


class FinanceTransaction(Base):
    """Manual income / expense entry."""

    __tablename__ = "finance_transactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    category_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("finance_categories.id", ondelete="SET NULL"), nullable=True
    )
    type: Mapped[str] = mapped_column(String(10), nullable=False)  # income | expense
    amount: Mapped[float] = mapped_column(nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    created_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class FamilyBudget(Base):
    """Monthly budget, optionally per category."""

    __tablename__ = "family_budgets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    month: Mapped[str] = mapped_column(String(7), nullable=False)  # YYYY-MM
    category_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("finance_categories.id", ondelete="CASCADE"), nullable=True
    )
    amount: Mapped[float] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    __table_args__ = (UniqueConstraint("family_id", "month", "category_id", name="uq_family_budget"),)


class SavingsGoal(Base):
    """Savings target with current progress."""

    __tablename__ = "savings_goals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    target_amount: Mapped[float] = mapped_column(nullable=False)
    current_amount: Mapped[float] = mapped_column(nullable=False, default=0)
    target_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class RecurringPayment(Base):
    """Recurring payment reminder (e.g., utility, subscription)."""

    __tablename__ = "recurring_payments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    family_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    amount: Mapped[float] = mapped_column(nullable=False)
    frequency: Mapped[str] = mapped_column(String(20), nullable=False, default="monthly")
    # monthly | weekly | yearly
    next_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


# ---------- Dreamland Stories (Section 5.12, 8.3) ----------
class StoryCategory(Base):
    """Story categories (Moral, Emotional, Friendship, Family, Nature,
    Indonesian Folklore, Adventure, Bedtime Calm)."""

    __tablename__ = "story_categories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class Story(Base):
    """A story in the library (Section 5.12).

    Supports: Read Together (full body), Illustrated Storybook (illustrations
    as scene descriptions), Moral Lessons, Discussion Questions, and an
    optional Local Folklore origin. AI-generated stories enter 'review' status
    and must pass review (language, safety, age-fit, moral, copyright) before
    being published to the public library.
    """

    __tablename__ = "stories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    body: Mapped[str] = mapped_column(Text, nullable=False)
    category_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("story_categories.id", ondelete="SET NULL"), nullable=True
    )
    author: Mapped[str | None] = mapped_column(String(120), nullable=True)
    # For folklore / local stories: region of origin and source attribution.
    origin_region: Mapped[str | None] = mapped_column(String(120), nullable=True)
    source_attribution: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # Moral lesson the story conveys.
    moral_lesson: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # Discussion questions shown after the story (newline-separated).
    discussion_questions: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # Illustrated storybook scene descriptions (newline-separated).
    illustrations: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # Whether audio narration metadata exists.
    has_audio: Mapped[bool] = mapped_column(nullable=False, default=False)
    # AI-generated stories carry generation parameters.
    is_ai_generated: Mapped[bool] = mapped_column(nullable=False, default=False)
    generation_params: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")
    # draft | review | approved | published | archived
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now, nullable=False
    )

    story_age_groups: Mapped[list["StoryAgeGroup"]] = relationship(
        "StoryAgeGroup", back_populates="story", cascade="all, delete-orphan"
    )
    story_audio: Mapped[list["StoryAudio"]] = relationship(
        "StoryAudio", back_populates="story", cascade="all, delete-orphan"
    )


class StoryAgeGroup(Base):
    __tablename__ = "story_age_groups"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    story_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("stories.id", ondelete="CASCADE"), nullable=False
    )
    age_group: Mapped[str] = mapped_column(String(20), nullable=False)
    # 0-2 | 3-5 | 6-9 | 10-12 | 13-15 | 16-18

    story: Mapped["Story"] = relationship("Story", back_populates="story_age_groups")

    __table_args__ = (UniqueConstraint("story_id", "age_group", name="uq_story_age"),)


class StoryVersion(Base):
    """Revision history for a story (Section 8.3: story_versions)."""

    __tablename__ = "story_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    story_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("stories.id", ondelete="CASCADE"), nullable=False
    )
    version_number: Mapped[int] = mapped_column(nullable=False, default=1)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class StoryReview(Base):
    """Review results for a story (Section 8.3: story_reviews).

    Captures the five required review dimensions: language, safety, age-fit,
    moral message, and copyright. AI-generated stories must pass before
    publication to the public library.
    """

    __tablename__ = "story_reviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    story_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("stories.id", ondelete="CASCADE"), nullable=False
    )
    reviewer_name: Mapped[str] = mapped_column(String(120), nullable=False)
    language_ok: Mapped[bool] = mapped_column(nullable=False, default=True)
    safety_ok: Mapped[bool] = mapped_column(nullable=False, default=True)
    age_fit_ok: Mapped[bool] = mapped_column(nullable=False, default=True)
    moral_ok: Mapped[bool] = mapped_column(nullable=False, default=True)
    copyright_ok: Mapped[bool] = mapped_column(nullable=False, default=True)
    outcome: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    # pending | approved | rejected
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class StoryAudio(Base):
    """Audio narration metadata for a story (Section 8.3: story_audio)."""

    __tablename__ = "story_audio"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    story_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("stories.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="Narasi Audio")
    audio_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    story: Mapped["Story"] = relationship("Story", back_populates="story_audio")


# ---------- Little Genius Games (Section 5.11, 8.3) ----------
class Game(Base):
    """An educational game in the Little Genius Learning World (Section 5.11).

    Games belong to one of two inspiration pathways — Montessori-inspired or
    Waldorf-inspired — which must not be mixed or presented as a single method.
    GEI does not claim the games are certified Montessori or Waldorf.
    """

    __tablename__ = "games"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # Montessori-inspired | Waldorf-inspired
    pathway: Mapped[str] = mapped_column(String(40), nullable=False)
    # The skill/development goal the game targets.
    skill: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    # A short, interactive description of the gameplay (rendered client-side).
    game_type: Mapped[str] = mapped_column(String(40), nullable=False, default="match")
    # match | sort | sequence | count | story | art | roleplay | experiment
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="published")
    # draft | published | archived
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    game_age_groups: Mapped[list["GameAgeGroup"]] = relationship(
        "GameAgeGroup", back_populates="game", cascade="all, delete-orphan"
    )


class GameAgeGroup(Base):
    __tablename__ = "game_age_groups"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    game_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("games.id", ondelete="CASCADE"), nullable=False
    )
    age_group: Mapped[str] = mapped_column(String(20), nullable=False)
    # 0-2 | 3-5 | 6-9 | 10-12 | 13-15 | 16-18

    game: Mapped["Game"] = relationship("Game", back_populates="game_age_groups")

    __table_args__ = (UniqueConstraint("game_id", "age_group", name="uq_game_age"),)


class GameSession(Base):
    """A play session record (Section 8.3: game_sessions)."""

    __tablename__ = "game_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False
    )
    game_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("games.id", ondelete="CASCADE"), nullable=False
    )
    score: Mapped[int] = mapped_column(nullable=False, default=0)
    # Score breakdown: correct / wrong answers and the computed nilai.
    correct: Mapped[int] = mapped_column(nullable=False, default=0)
    wrong: Mapped[int] = mapped_column(nullable=False, default=0)
    duration_seconds: Mapped[int] = mapped_column(nullable=False, default=0)
    completed: Mapped[bool] = mapped_column(nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)


class LearningActivity(Base):
    """A real-world activity suggested after a game session
    (Section 5.11 / 8.3: learning_activities).

    Digital games should encourage real-world activity afterwards, so each
    game defines a follow-up hands-on activity.
    """

    __tablename__ = "learning_activities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    game_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("games.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
