"""Pydantic request/response schemas."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ---------- auth ----------
class UserCreate(BaseModel):
    email: str
    full_name: str
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: str
    full_name: str
    role: str
    is_active: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- families ----------
class FamilyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class FamilyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    owner_id: str
    name: str
    created_at: datetime


class FamilyMemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_id: str
    user_id: str
    role: str


# ---------- children ----------
class ChildCreate(BaseModel):
    family_id: str
    name: str = Field(min_length=1, max_length=120)
    birth_date: datetime
    notes: str | None = None


class ChildUpdate(BaseModel):
    name: str | None = None
    birth_date: datetime | None = None
    notes: str | None = None


class ChildOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_id: str
    name: str
    birth_date: datetime
    notes: str | None
    # computed
    age: int | None = None
    age_group: str | None = None


# ---------- academy / content ----------
class ContentAgeGroupIn(BaseModel):
    age_group: Literal["0-2", "3-5", "6-9", "10-12", "13-15", "16-18"]


class LearningContentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    body: str = Field(min_length=1)
    category_id: str | None = None
    author: str | None = None
    reference_id: str | None = None
    age_groups: list[Literal["0-2", "3-5", "6-9", "10-12", "13-15", "16-18"]] = []
    status: Literal["draft", "review", "approved", "published", "archived"] = "draft"


class LearningContentUpdate(BaseModel):
    title: str | None = None
    body: str | None = None
    category_id: str | None = None
    author: str | None = None
    reference_id: str | None = None
    age_groups: list[Literal["0-2", "3-5", "6-9", "10-12", "13-15", "16-18"]] | None = None
    status: Literal["draft", "review", "approved", "published", "archived"] | None = None


class LearningContentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    body: str
    category_id: str | None
    author: str | None
    reference_id: str | None
    reviewer_name: str | None
    status: str
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
    age_groups: list[str] = []


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str | None


class ReferenceCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author_or_publisher: str | None = None
    url: str | None = None
    year: int | None = None
    expertise_field: str | None = None
    reviewer_name: str | None = None
    validation_status: Literal["draft", "pending", "approved", "rejected"] = "draft"


class ReferenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    author_or_publisher: str | None
    url: str | None
    year: int | None
    expertise_field: str | None
    reviewer_name: str | None
    validation_status: str


# ---------- development journal ----------
class ObservationCreate(BaseModel):
    observed_at: datetime
    category: str = Field(min_length=1, max_length=120)
    note: str = Field(min_length=1)


class ObservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    child_id: str
    observed_at: datetime
    category: str
    note: str
    created_at: datetime


# ---------- knowledge base ----------
class KnowledgeDocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    source: str | None = None
    reference_id: str | None = None
    age_groups: list[str] = []
    status: Literal["draft", "approved", "rejected"] = "approved"


class KnowledgeDocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    content: str
    source: str | None
    reference_id: str | None
    age_groups: list[str]
    status: str


# ---------- consultation ----------
class ConsultationCreate(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    child_id: str | None = None


class SourceOut(BaseModel):
    title: str
    source: str | None = None
    reference_id: str | None = None


class ConsultationResult(BaseModel):
    consultation_id: str
    answer: str
    sources: list[SourceOut]
    safety_flag: str | None
    escalated: bool


# ---------- consents / access / privacy ----------
class ConsentCreate(BaseModel):
    family_id: str | None = None
    purpose: str = Field(min_length=1, max_length=120)
    detail: str | None = None
    granted: bool = True


class ConsentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: str
    family_id: str | None
    purpose: str
    detail: str | None
    granted: bool
    created_at: datetime


class AccessGrantCreate(BaseModel):
    family_id: str
    grantee_email: str
    purpose: str = Field(min_length=1, max_length=120)


class AccessGrantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_id: str
    grantee_user_id: str
    purpose: str
    granted_by_user_id: str
    active: bool
    created_at: datetime


class PrivacyAction(BaseModel):
    action: Literal["request_deletion", "download_summary"]


# ---------- admin ----------
class ReviewCreate(BaseModel):
    outcome: Literal["approved", "rejected", "changes_requested"]
    notes: str | None = None


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: str | None
    action: str
    detail: str | None
    created_at: datetime


# ---------- finance (Section 5.10 / 8.2) ----------
class FinanceTransactionCreate(BaseModel):
    family_id: str
    type: Literal["income", "expense"]
    amount: float = Field(gt=0)
    category_id: str | None = None
    note: str | None = None
    date: datetime


class FinanceTransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_id: str
    category_id: str | None
    type: str
    amount: float
    note: str | None
    date: datetime
    created_at: datetime


class FinanceSummary(BaseModel):
    income: float
    expense: float
    balance: float
    by_category: list[dict]


class BudgetCreate(BaseModel):
    family_id: str
    month: str  # YYYY-MM
    amount: float = Field(gt=0)
    category_id: str | None = None


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_id: str
    month: str
    category_id: str | None
    amount: float


class SavingsGoalCreate(BaseModel):
    family_id: str
    name: str = Field(min_length=1, max_length=120)
    target_amount: float = Field(gt=0)
    current_amount: float = Field(default=0, ge=0)
    target_date: datetime | None = None


class SavingsGoalUpdate(BaseModel):
    current_amount: float | None = None
    target_amount: float | None = None
    target_date: datetime | None = None


class SavingsGoalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_id: str
    name: str
    target_amount: float
    current_amount: float
    target_date: datetime | None


class RecurringPaymentCreate(BaseModel):
    family_id: str
    name: str = Field(min_length=1, max_length=120)
    amount: float = Field(gt=0)
    frequency: Literal["monthly", "weekly", "yearly"] = "monthly"
    next_date: datetime


class RecurringPaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    family_id: str
    name: str
    amount: float
    frequency: str
    next_date: datetime


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    kind: str
    description: str | None


class FinanceConsultationCreate(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    family_id: str


class CalculatorRequest(BaseModel):
    family_id: str
    kind: Literal["emergency_fund", "education_cost"]
    # emergency_fund: monthly_expense, months_of_coverage
    # education_cost: monthly_saving, years, expected_return_rate (percent)
    monthly_expense: float | None = None
    months_of_coverage: float | None = None
    monthly_saving: float | None = None
    years: float | None = None
    expected_return_rate: float | None = None  # percent, e.g. 6.0


class CalculatorResult(BaseModel):
    kind: str
    summary: str
    details: dict


# ---------- Dreamland Stories (Section 5.12 / 8.3) ----------
class CategoryOut(BaseModel):
    id: str
    name: str
    description: str | None = None

    model_config = {"from_attributes": True}


class StoryAgeGroupOut(BaseModel):
    age_group: str

    model_config = {"from_attributes": True}


class StoryOut(BaseModel):
    id: str
    title: str
    summary: str
    category_id: str | None = None
    author: str | None = None
    origin_region: str | None = None
    source_attribution: str | None = None
    moral_lesson: str
    has_audio: bool
    is_ai_generated: bool
    status: str
    published_at: datetime | None = None
    created_at: datetime
    age_groups: list[str] = []

    model_config = {"from_attributes": True}


class StoryDetail(BaseModel):
    id: str
    title: str
    summary: str
    body: str
    category_id: str | None = None
    author: str | None = None
    origin_region: str | None = None
    source_attribution: str | None = None
    moral_lesson: str
    discussion_questions: str
    illustrations: str
    has_audio: bool
    is_ai_generated: bool
    generation_params: str | None = None
    status: str
    published_at: datetime | None = None
    created_at: datetime
    age_groups: list[str] = []
    audio: list[dict] = []

    model_config = {"from_attributes": True}


class StoryCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    summary: str = ""
    body: str = Field(min_length=20)
    category_id: str | None = None
    author: str | None = None
    origin_region: str | None = None
    source_attribution: str | None = None
    moral_lesson: str = ""
    discussion_questions: str = ""
    illustrations: str = ""
    age_groups: list[str] = []


class StoryUpdate(BaseModel):
    title: str | None = None
    summary: str | None = None
    body: str | None = None
    category_id: str | None = None
    author: str | None = None
    moral_lesson: str | None = None
    discussion_questions: str | None = None
    illustrations: str | None = None


class StoryGenerateRequest(BaseModel):
    """Parameters for AI custom story generation (Section 5.12)."""
    age_group: str = Field(description="0-2 | 3-5 | 6-9 | 10-12 | 13-15 | 16-18")
    theme: str = Field(min_length=2, max_length=120)
    value: str = Field(default="", max_length=120, description="Moral value to convey")
    characters: str = Field(default="", max_length=200, description="Comma-separated characters")
    length: Literal["short", "medium", "long"] = "medium"
    setting: str = Field(default="", max_length=120)
    language_level: str = Field(default="sederhana", max_length=40)
    # The generated story enters 'review' status; it is not published until reviewed.


class StoryReviewCreate(BaseModel):
    reviewer_name: str = Field(min_length=2, max_length=120)
    language_ok: bool = True
    safety_ok: bool = True
    age_fit_ok: bool = True
    moral_ok: bool = True
    copyright_ok: bool = True
    notes: str | None = None


class StoryReviewOut(BaseModel):
    id: str
    story_id: str
    reviewer_name: str
    language_ok: bool
    safety_ok: bool
    age_fit_ok: bool
    moral_ok: bool
    copyright_ok: bool
    outcome: str
    notes: str | None = None
    reviewed_at: datetime

    model_config = {"from_attributes": True}


# ---------- Little Genius Games (Section 5.11 / 8.3) ----------
class GameAgeGroupOut(BaseModel):
    age_group: str

    model_config = {"from_attributes": True}


class LearningActivityOut(BaseModel):
    id: str
    game_id: str
    title: str
    description: str

    model_config = {"from_attributes": True}


class GameOut(BaseModel):
    id: str
    title: str
    description: str
    pathway: str
    skill: str
    game_type: str
    status: str
    created_at: datetime
    age_groups: list[str] = []

    model_config = {"from_attributes": True}


class GameDetail(BaseModel):
    id: str
    title: str
    description: str
    pathway: str
    skill: str
    game_type: str
    status: str
    created_at: datetime
    age_groups: list[str] = []
    activity: LearningActivityOut | None = None

    model_config = {"from_attributes": True}


class GameCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = ""
    pathway: Literal["Montessori-inspired", "Waldorf-inspired"]
    skill: str = ""
    game_type: Literal["match", "sort", "sequence", "count", "story", "art", "roleplay", "experiment"] = "match"
    age_groups: list[str] = []
    activity_title: str = ""
    activity_description: str = ""


class PlayRequest(BaseModel):
    child_id: str
    score: int = Field(default=0, ge=0, description="Computed nilai (0-100)")
    correct: int = Field(default=0, ge=0)
    wrong: int = Field(default=0, ge=0)
    duration_seconds: int = Field(default=0, ge=0)
    completed: bool = False


class GameSessionOut(BaseModel):
    id: str
    child_id: str
    game_id: str
    score: int
    correct: int
    wrong: int
    duration_seconds: int
    completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}
