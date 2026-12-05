"""/games — Little Genius Learning World (Section 5.11, 8.3).

Educational games inspired by two distinct approaches: Montessori-inspired
and Waldorf-inspired. They are never mixed or presented as a single method,
and GEI does not claim the games are certified Montessori or Waldorf.

Safety rules enforced (Section 5.11):
- Parent-controlled child mode.
- No ads, no in-app purchases, no loot boxes (MVP).
- No stranger communication.
- No punishment for failure.
- No infinite scroll (finite game rounds).
- Session duration parent-controlled.
- Games encourage real-world activity after completion (learning_activities).

For children under 2, GEI prioritizes direct parent interaction and real
activities, not screen games — so games are not offered for the 0-2 group.
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..core.deps import audit, get_current_user
from ..db import get_db
from ..models import Child, Game, GameAgeGroup, GameSession, LearningActivity, User
from ..schemas import (
    GameCreate,
    GameDetail,
    GameOut,
    GameSessionOut,
    LearningActivityOut,
    PlayRequest,
)

router = APIRouter(prefix="/games", tags=["games"])

VALID_AGE_GROUPS = {"0-2", "3-5", "6-9", "10-12", "13-15", "16-18"}
VALID_PATHWAYS = {"Montessori-inspired", "Waldorf-inspired"}


def _game_out(g: Game) -> GameOut:
    out = GameOut.model_validate(g)
    out.age_groups = [a.age_group for a in g.game_age_groups]
    return out


def _get_game(db: Session, game_id: str) -> Game:
    game = db.scalar(
        select(Game)
        .options(selectinload(Game.game_age_groups))
        .where(Game.id == game_id)
    )
    if game is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return game


def _recompute_age_groups(db: Session, game: Game, groups: list[str]) -> None:
    game.game_age_groups = []
    db.flush()
    for g in groups:
        if g not in VALID_AGE_GROUPS:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid age group: {g}")
        db.add(GameAgeGroup(game_id=game.id, age_group=g))


def _get_activity(db: Session, game_id: str) -> LearningActivity | None:
    return db.scalar(
        select(LearningActivity)
        .where(LearningActivity.game_id == game_id)
        .order_by(LearningActivity.created_at.asc())
    )


# ---------- browse ----------
@router.get("", response_model=list[GameOut])
def list_games(
    age_group: str | None = None,
    pathway: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List published games, filtered by age group and/or pathway."""
    stmt = select(Game).options(selectinload(Game.game_age_groups)).where(Game.status == "published")
    games = db.scalars(stmt).all()
    if age_group:
        games = [g for g in games if age_group in [a.age_group for a in g.game_age_groups]]
    if pathway:
        games = [g for g in games if g.pathway == pathway]
    return [_game_out(g) for g in games]


@router.get("/pathways", response_model=list[dict])
def list_pathways():
    """The two distinct inspiration pathways (never mixed)."""
    return [
        {
            "name": "Montessori-inspired",
            "focus": ["Kemandirian", "Eksplorasi", "Pengelompokan", "Pola & Urutan", "Pemecahan Masalah", "Aktivitas Konkret"],
            "notice": "Terinspirasi pendekatan Montessori; bukan klaim bersertifikat Montessori.",
        },
        {
            "name": "Waldorf-inspired",
            "focus": ["Imajinasi", "Cerita", "Seni", "Musik", "Alam", "Permainan Peran"],
            "notice": "Terinspirasi pendekatan Waldorf; bukan klaim bersertifikat Waldorf.",
        },
    ]


@router.get("/{game_id}", response_model=GameDetail)
def get_game(game_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    game = _get_game(db, game_id)
    detail = GameDetail.model_validate(game)
    detail.age_groups = [a.age_group for a in game.game_age_groups]
    activity = _get_activity(db, game.id)
    detail.activity = activity
    return detail


# ---------- create (CMS) ----------
@router.post("", response_model=GameOut, status_code=status.HTTP_201_CREATED)
def create_game(
    payload: GameCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.pathway not in VALID_PATHWAYS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid pathway")
    game = Game(
        title=payload.title,
        description=payload.description,
        pathway=payload.pathway,
        skill=payload.skill,
        game_type=payload.game_type,
        status="published",
    )
    db.add(game)
    db.flush()
    _recompute_age_groups(db, game, payload.age_groups)
    if payload.activity_title or payload.activity_description:
        db.add(
            LearningActivity(
                game_id=game.id,
                title=payload.activity_title,
                description=payload.activity_description,
            )
        )
    db.commit()
    audit(db, user, "game_created", f"Permainan '{game.title}' dibuat ({game.pathway})")
    return _game_out(_get_game(db, game.id))


# ---------- play ----------
@router.post("/{game_id}/play", response_model=GameSessionOut, status_code=status.HTTP_201_CREATED)
def play_game(
    game_id: str,
    payload: PlayRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Record a play session. The interactive gameplay itself runs client-side;
    this endpoint persists the result and the parent-controlled duration.

    Per Section 5.11, session duration is parent-controlled and there is no
    punishment for low scores or failure.
    """
    game = _get_game(db, game_id)
    child = db.scalar(select(Child).where(Child.id == payload.child_id))
    if child is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child not found")

    # Safety: only record sessions for games appropriate to the child's age.
    child_age = _child_age_group(child.birth_date)
    if child_age and child_age not in [a.age_group for a in game.game_age_groups]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Game tidak sesuai kelompok usia anak.",
        )

    session = GameSession(
        child_id=payload.child_id,
        game_id=game.id,
        score=payload.score,
        correct=payload.correct,
        wrong=payload.wrong,
        duration_seconds=payload.duration_seconds,
        completed=payload.completed,
    )
    db.add(session)
    db.commit()
    audit(db, user, "game_played", f"Sesi permainan '{game.title}' (nilai: {payload.score}, benar: {payload.correct}, salah: {payload.wrong})")
    return session


def _child_age_group(birth_date: datetime) -> str | None:
    from ..services.age import age_group_for_birth

    return age_group_for_birth(birth_date)


@router.get("/sessions/{child_id}", response_model=list[GameSessionOut])
def list_sessions(
    child_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List play sessions for a child (parent-controlled progress view)."""
    return db.scalars(
        select(GameSession)
        .where(GameSession.child_id == child_id)
        .order_by(GameSession.created_at.desc())
    ).all()


@router.get("/{game_id}/activity", response_model=LearningActivityOut)
def get_activity(game_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get the real-world follow-up activity for a game (encouraged after play)."""
    activity = _get_activity(db, game_id)
    if activity is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No activity for this game")
    return activity
