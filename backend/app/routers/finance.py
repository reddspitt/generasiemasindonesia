"""/finance — Family Financial Wellness (Section 5.10).

Access control: every endpoint is family-scoped via get_owned_family.
Financial data is intentionally separate from child-development data and has
its own access boundary (spec 8.2, 11.1.9). MVP limits honored: no bank
integration, no PIN/payment credentials stored.
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..core.deps import audit, get_current_admin, get_current_user, get_owned_family
from ..db import get_db
from ..models import (
    FamilyFinanceProfile,
    FinanceCategory,
    FinanceTransaction,
    FamilyBudget,
    KnowledgeDocument,
    RecurringPayment,
    SavingsGoal,
    User,
)
from ..schemas import (
    BudgetCreate,
    BudgetOut,
    CalculatorRequest,
    CalculatorResult,
    CategoryOut,
    FinanceConsultationCreate,
    FinanceSummary,
    FinanceTransactionCreate,
    FinanceTransactionOut,
    RecurringPaymentCreate,
    RecurringPaymentOut,
    SavingsGoalCreate,
    SavingsGoalOut,
    SavingsGoalUpdate,
)

router = APIRouter(prefix="/finance", tags=["finance"])


# ---------- categories ----------
@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(FinanceCategory).order_by(FinanceCategory.kind, FinanceCategory.name)).all()


@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: dict,
    user: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    name = payload.get("name")
    kind = payload.get("kind", "expense")
    if not name:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="name required")
    if db.scalar(select(FinanceCategory).where(FinanceCategory.name == name, FinanceCategory.kind == kind)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category exists")
    cat = FinanceCategory(name=name, kind=kind, description=payload.get("description"))
    db.add(cat)
    db.commit()
    audit(db, user, "finance_category_created", f"{kind}:{name}")
    return cat


# ---------- transactions ----------
@router.post("/transactions", response_model=FinanceTransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: FinanceTransactionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(payload.family_id, user, db)
    tx = FinanceTransaction(
        family_id=family.id,
        category_id=payload.category_id,
        type=payload.type,
        amount=payload.amount,
        note=payload.note,
        date=payload.date,
        created_by=user.id,
    )
    db.add(tx)
    db.commit()
    audit(db, user, "finance_transaction_created", f"{payload.type} {payload.amount}")
    return tx


@router.get("/transactions", response_model=list[FinanceTransactionOut])
def list_transactions(
    family_id: str,
    month: str | None = None,  # YYYY-MM
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(family_id, user, db)
    stmt = select(FinanceTransaction).where(FinanceTransaction.family_id == family.id)
    if month:
        stmt = stmt.where(func.strftime("%Y-%m", FinanceTransaction.date) == month)
    return db.scalars(stmt.order_by(FinanceTransaction.date.desc())).all()


@router.get("/summary", response_model=FinanceSummary)
def summary(
    family_id: str,
    month: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(family_id, user, db)
    now = datetime.now(timezone.utc)
    month = month or now.strftime("%Y-%m")
    rows = db.scalars(
        select(FinanceTransaction).where(
            FinanceTransaction.family_id == family.id,
            func.strftime("%Y-%m", FinanceTransaction.date) == month,
        )
    ).all()
    income = sum(r.amount for r in rows if r.type == "income")
    expense = sum(r.amount for r in rows if r.type == "expense")
    by_category: dict[str, dict] = {}
    for r in rows:
        cat_name = r.category_id or "Tanpa kategori"
        # resolve name
        name = cat_name
        if r.category_id:
            c = db.get(FinanceCategory, r.category_id)
            name = c.name if c else cat_name
        key = f"{name} ({r.type})"
        by_category.setdefault(key, {"name": name, "type": r.type, "amount": 0.0})
        by_category[key]["amount"] += r.amount
    return FinanceSummary(income=income, expense=expense, balance=income - expense, by_category=list(by_category.values()))


# ---------- budgets ----------
@router.post("/budgets", response_model=BudgetOut, status_code=status.HTTP_201_CREATED)
def create_budget(
    payload: BudgetCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(payload.family_id, user, db)
    b = FamilyBudget(
        family_id=family.id,
        month=payload.month,
        category_id=payload.category_id,
        amount=payload.amount,
    )
    db.add(b)
    db.commit()
    audit(db, user, "finance_budget_created", f"{payload.month} {payload.amount}")
    return b


@router.get("/budgets", response_model=list[BudgetOut])
def list_budgets(
    family_id: str,
    month: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(family_id, user, db)
    stmt = select(FamilyBudget).where(FamilyBudget.family_id == family.id)
    if month:
        stmt = stmt.where(FamilyBudget.month == month)
    return db.scalars(stmt.order_by(FamilyBudget.month.desc())).all()


# ---------- savings goals ----------
@router.post("/savings-goals", response_model=SavingsGoalOut, status_code=status.HTTP_201_CREATED)
def create_savings_goal(
    payload: SavingsGoalCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(payload.family_id, user, db)
    g = SavingsGoal(
        family_id=family.id,
        name=payload.name,
        target_amount=payload.target_amount,
        current_amount=payload.current_amount,
        target_date=payload.target_date,
    )
    db.add(g)
    db.commit()
    audit(db, user, "savings_goal_created", payload.name)
    return g


@router.get("/savings-goals", response_model=list[SavingsGoalOut])
def list_savings_goals(family_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    family = get_owned_family(family_id, user, db)
    return db.scalars(select(SavingsGoal).where(SavingsGoal.family_id == family.id)).all()


@router.put("/savings-goals/{goal_id}", response_model=SavingsGoalOut)
def update_savings_goal(
    goal_id: str,
    payload: SavingsGoalUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    g = db.scalar(select(SavingsGoal).where(SavingsGoal.id == goal_id))
    if g is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Goal not found")
    get_owned_family(g.family_id, user, db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(g, field, value)
    db.commit()
    audit(db, user, "savings_goal_updated", g.name)
    return g


# ---------- recurring payments ----------
@router.post("/recurring-payments", response_model=RecurringPaymentOut, status_code=status.HTTP_201_CREATED)
def create_recurring(
    payload: RecurringPaymentCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(payload.family_id, user, db)
    p = RecurringPayment(
        family_id=family.id,
        name=payload.name,
        amount=payload.amount,
        frequency=payload.frequency,
        next_date=payload.next_date,
    )
    db.add(p)
    db.commit()
    audit(db, user, "recurring_payment_created", payload.name)
    return p


@router.get("/recurring-payments", response_model=list[RecurringPaymentOut])
def list_recurring(family_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    family = get_owned_family(family_id, user, db)
    return db.scalars(
        select(RecurringPayment).where(RecurringPayment.family_id == family.id).order_by(RecurringPayment.next_date)
    ).all()


# ---------- calculators ----------
@router.post("/calculator", response_model=CalculatorResult)
def calculator(
    payload: CalculatorRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    family = get_owned_family(payload.family_id, user, db)
    if payload.kind == "emergency_fund":
        if not payload.monthly_expense or not payload.months_of_coverage:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="monthly_expense & months_of_coverage required")
        target = payload.monthly_expense * payload.months_of_coverage
        summary = (
            f"Dana darurat yang direkomendasikan: **Rp {target:,.0f}** "
            f"({payload.monthly_expense:,.0f} × {payload.months_of_coverage:g} bulan)."
        )
        details = {
            "monthly_expense": payload.monthly_expense,
            "months_of_coverage": payload.months_of_coverage,
            "target_amount": round(target, 2),
            "note": "Asumsi: dana darurat menutupi pengeluaran bulanan selama periode yang dipilih. Ini estimasi, bukan jaminan.",
        }
    else:  # education_cost
        if not payload.monthly_saving or not payload.years:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="monthly_saving & years required")
        r = (payload.expected_return_rate or 0) / 100 / 12
        n = payload.years * 12
        if r == 0:
            fv = payload.monthly_saving * n
        else:
            fv = payload.monthly_saving * (((1 + r) ** n - 1) / r)
        total_contrib = payload.monthly_saving * n
        interest = fv - total_contrib
        summary = (
            f"Estimasi dana pendidikan dalam {payload.years:g} tahun: **Rp {fv:,.0f}** "
            f"(imbal hasil asumsi {payload.expected_return_rate or 0:g}% per tahun)."
        )
        details = {
            "monthly_saving": payload.monthly_saving,
            "years": payload.years,
            "expected_return_rate": payload.expected_return_rate or 0,
            "projected_amount": round(fv, 2),
            "total_contributed": round(total_contrib, 2),
            "estimated_interest": round(interest, 2),
            "note": "Angka ini adalah estimasi berdasarkan asumsi imbal hasil. Bukan janji atau jaminan hasil investasi. Libatkan profesional untuk keputusan keuangan penting.",
        }
    audit(db, user, "finance_calculator", f"{payload.kind} untuk keluarga {family.id}")
    return CalculatorResult(kind=payload.kind, summary=summary, details=details)


# ---------- AI finance assistant ----------
_FINANCE_RULES = (
    "AI Family Financial Assistant adalah asisten edukasi keuangan keluarga. "
    "Aturan wajib:\n- Tampilkan asumsi dan perhitungan yang digunakan.\n- Jangan menjanjikan "
    "hasil investasi, jaminan keuntungan, atau keuntungan pasti.\n- Jangan mengambil keputusan "
    "keuangan atas nama pengguna.\n- Jika informasi belum cukup, katakan keterbatasannya dan "
    "arahkan ke tenaga profesional (penasihat keuangan yang berwenang)."
)


def _finance_answer(question: str, docs: list[KnowledgeDocument]) -> tuple[str, list[dict], str]:
    q = question.lower()
    if any(k in q for k in ["invest", "saham", "reksadana", "kripto", "jaminan", "keuntungan"]):
        return (
            "**Ringkasan:** GEI tidak dapat menjanjikan hasil investasi atau keuntungan.\n\n"
            "**Penjelasan:** AI Family Financial Assistant adalah asisten edukasi, bukan penasihat "
            "keuangan berlisensi. Ia tidak dapat menjamin keuntungan, hasil investasi, atau "
            "menjamin suatu produk keuangan.\n\n"
            "**Langkah praktis:** Untuk keputusan investasi, konsultasikan dengan penasihat "
            "keuangan yang berwenang dan pahami risikonya. Berikut prinsip dasar yang dapat "
            "dipelajari:\n- Bedakan kebutuhan dan keinginan.\n- Buat anggaran dan menabung "
            "secara konsisten.\n- Pahami bahwa investasi memiliki risiko — imbal hasil tidak "
            "dijamin.\n\n"
            "**Batasan:** Informasi tambahan diperlukan untuk jawaban spesifik.",
            [],
            "finance_no_guarantee",
        )
    if docs:
        sources = [{"title": d.title, "source": d.source or "materi literasi keuangan GEI"} for d in docs]
        body = "\n".join(f"- {d.title}: {d.content[:200]}" for d in docs)
        answer = (
            "**Ringkasan:** Berikut panduan keuangan keluarga berbasis materi terkurasi GEI.\n\n"
            f"**Penjelasan:** {docs[0].content}\n\n"
            f"**Materi terkait:**\n{body}\n\n"
            "**Langkah praktis:** Catat pemasukan dan pengeluaran, buat anggaran bulanan, dan "
            "tentukanlah prioritas antara kebutuhan dan keinginan.\n\n"
            "**Sumber:**\n" + "\n".join(f"- {s['title']}" for s in sources)
            + "\n\n**Batasan:** Jawaban ini bersifat edukasi; untuk keputusan keuangan penting "
            "selalu libatkan tenaga profesional."
        )
        return answer, sources, "ok"
    return (
        "**Ringkasan:** Informasi di Knowledge Base GEI belum cukup untuk jawaban lengkap.\n\n"
        "**Langkah praktis:** Mulai dari hal dasar — catat pemasukan dan pengeluaran, buat "
        "anggaran bulanan, dan atur prioritas kebutuhan versus keinginan. Untuk nasihat "
        "spesifik, konsultasikan dengan penasihat keuangan yang berwenang.\n\n"
        "**Batasan:** Jawaban terbatas karena belum tersedia sumber yang relevan.",
        [],
        "no_reference",
    )


@router.post("/consult", response_model=dict, status_code=status.HTTP_201_CREATED)
def finance_consult(
    payload: FinanceConsultationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """AI finance assistant. Grounded in finance KB; shows assumptions and
    never promises investment outcomes (spec 5.10)."""
    family = get_owned_family(payload.family_id, user, db)
    q = payload.question.strip()
    # Simple lexical retrieval over approved finance KB docs.
    q_tokens = {w for w in q.lower().replace(",", " ").split() if len(w) > 3}
    docs = db.scalars(select(KnowledgeDocument).where(KnowledgeDocument.status == "approved")).all()
    scored = []
    for d in docs:
        toks = {w for w in (d.title + " " + d.content).lower().split() if len(w) > 3}
        s = len(q_tokens & toks)
        if s:
            scored.append((s, d))
    scored.sort(key=lambda t: t[0], reverse=True)
    top = [d for _, d in scored[:3]]

    answer, sources, flag = _finance_answer(q, top)
    audit(db, user, "finance_consult", f"Konsultasi keuangan (flag={flag})")
    return {"answer": answer, "sources": sources, "flag": flag, "consultation_type": "finance"}
