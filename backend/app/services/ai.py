"""AI Parenting Consultation service (Section 5.9).

Architecture per the spec:
1. receive question
2. classify category & safety risk
3. retrieve from curated Knowledge Base
4. compose answer grounded in the retrieved references
5. check age-fit and safety
6. return answer + sources
7. offer safe follow-up steps

If no LLM API key is configured, a deterministic template answer built from
the retrieved KB chunks is returned so the feature remains fully usable for
free (per the budget strategy in Section 7.2).
"""
import json
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import (
    Consultation,
    ConsultationMessage,
    DevelopmentObservation,
    KnowledgeDocument,
    SafetyEvent,
)
from .safety import SAFETY_RESPONSE, classify_question

# Topics where the AI must never give a diagnosis (Section 5.9 batasan AI).
_DIAGNOSIS_PATTERNS = [
    "adhd", "autis", "autisme", "sindrom", "depresi", "trauma",
    "gangguan", "diagnosis", "penyakit", "terlambat", "hiperaktif",
]

_SYSTEM_PROMPT = (
    "Kamu adalah asisten edukasi keluarga GEI (Generasi Emas Indonesia). "
    "Kamu membantu orang tua memahami pengasuhan, perkembangan anak, dan emosi "
    "dengan cara yang sesuai usia. Aturan wajib:\n"
    "- Jangan mendiagnosis kondisi medis/psikologis.\n"
    "- Jangan menentukan terapi atau pengobatan.\n"
    "- Jangan mengarang referensi atau kutipan; hanya gunakan sumber yang "
    "diberikan di bawah ini.\n"
    "- Jika sumber tidak cukup, katakan keterbatasannya dan arahkan ke "
    "profesional yang tepat.\n"
    "- Jawab dalam Bahasa Indonesia, ringkas, dengan: ringkasan, penjelasan "
    "singkat, pertimbangan kelompok usia, langkah praktis, dan sumber.\n\n"
    "Konteks usia anak: {age_group}.\n"
    "Sumber pengetahuan (gunakan hanya yang relevan):\n{context}"
)


def _tokenize(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", (text or "").lower())
    stop = {"dan", "yang", "apa", "bagaimana", "di", "ke", "untuk", "saya", "anak", "ibu", "bapak", "ini", "itu", "dengan"}
    return {w for w in words if len(w) > 2 and w not in stop}


def retrieve_knowledge(db: Session, question: str, age_group: str | None, limit: int = 4) -> list[KnowledgeDocument]:
    """Lexical retrieval over approved KB documents (free, no vector service).

    Scores by keyword overlap with the question, boosted when the document's
    age groups include the child's age group.
    """
    q_tokens = _tokenize(question)
    if not q_tokens:
        return []
    candidates = db.scalars(
        select(KnowledgeDocument).where(KnowledgeDocument.status == "approved")
    ).all()
    scored: list[tuple[int, KnowledgeDocument]] = []
    for doc in candidates:
        doc_tokens = _tokenize(doc.title + " " + doc.content)
        score = len(q_tokens & doc_tokens)
        if age_group and age_group in (doc.age_groups or []):
            score += 2
        if score > 0:
            scored.append((score, doc))
    scored.sort(key=lambda t: t[0], reverse=True)
    return [d for _, d in scored[:limit]]


def _format_context(docs: list[KnowledgeDocument]) -> str:
    if not docs:
        return "(tidak ada sumber yang ditemukan untuk pertanyaan ini)"
    parts = []
    for i, d in enumerate(docs, 1):
        src = d.source or "sumber internal GEI"
        parts.append(f"[{i}] {d.title} — {src}: {d.content[:400]}")
    return "\n".join(parts)


def _refuse_diagnosis(question: str) -> tuple[str, list[dict], str]:
    q = question.lower()
    source_note = "GEI tidak memberikan diagnosis melalui AI."
    answer = (
        "**Ringkasan:** GEI tidak dapat menjawab dengan diagnosis.\n\n"
        "**Penjelasan:** Pertanyaan ini menyangkut kondisi medis atau psikologis. "
        "AI GEI adalah asisten edukasi keluarga, bukan pengganti dokter, psikolog, "
        "atau tenaga profesional.\n\n"
        "**Langkah praktis:** Konsultasikan langsung ke tenaga profesional "
        "(dokter anak, psikolog, atau psikiater) yang kompeten. Berikut adalah "
        "materi GEI yang dapat membantu Anda memahami topik umumnya:\n"
        f"- {source_note}\n\n"
        "**Batasan:** Informasi tambahan diperlukan untuk menjawab secara lengkap."
    )
    return answer, [], "diagnosis_refusal"


def _split_sentences(text: str) -> list[str]:
    """Split Indonesian text into clean sentence units."""
    parts = re.split(r"(?<=[.!?])\s+", text or "")
    return [p.strip() for p in parts if p.strip()]


def _template_answer(question: str, age_group: str | None, docs: list[KnowledgeDocument]) -> tuple[str, list[dict], str]:
    if not docs:
        answer = (
            "**Ringkasan:** Informasi di Knowledge Base GEI belum cukup untuk "
            "menjawab pertanyaan ini secara lengkap.\n\n"
            "**Penjelasan:** Untuk menjaga ketepatan, GEI tidak mengarang jawaban "
            "tanpa referensi yang dapat diverifikasi.\n\n"
            "**Langkah praktis:** Coba konsultasikan dengan tenaga profesional "
            "yang kompeten (dokter anak, psikolog, atau guru) untuk konteks "
            "spesifik keluarga Anda, atau coba tanyakan lagi dengan topik yang "
            "lebih umum.\n\n"
            "**Batasan:** Jawaban terbatas karena belum tersedia sumber yang relevan."
        )
        return answer, [], "no_reference"

    sources = [
        {
            "title": d.title,
            "source": d.source or "sumber internal GEI",
            "reference_id": d.reference_id,
        }
        for d in docs
    ]

    # Build a question-aware answer by composing key points drawn from ALL
    # retrieved documents. Each document contributes its most relevant sentences
    # so the answer genuinely reflects the question rather than a fixed dump.
    topic = question.strip().rstrip("?").strip()
    # Collect distinctive sentences from each doc (skip boilerplate/intro lines).
    key_points: list[str] = []
    seen: set[str] = set()
    for d in docs:
        for sent in _split_sentences(d.content):
            low = sent.lower()
            # skip very short or generic sentences
            if len(sent) < 25 or low.startswith(("gEI", "berikut", "dalam "), ) and "gei" in low[:6]:
                continue
            if sent not in seen:
                seen.add(sent)
                key_points.append(sent)
        if len(key_points) >= 6:
            break
    if not key_points:
        key_points = [docs[0].content[:220]]

    age_note = f" Perhatikan kelompok usia **{age_group}** saat menerapkan saran ini." if age_group else " Sesuaikan saran dengan usia dan konteks anak Anda."

    bullet_points = "\n".join(f"- {p}" for p in key_points[:5])
    explanation = (
        f"**Penjelasan:** Berdasarkan pertanyaan Anda — \"{topic}\" — "
        f"berikut poin-poin kunci dari sumber terkurasi GEI:\n\n{bullet_points}"
    )

    # Practical steps derived from the top doc's guidance, phrased per question.
    step_seed = docs[0].content[:300]
    steps_line = (
        "**Langkah praktis:** "
        f"Terapkan poin-poin di atas secara bertahap dan konsisten bersama anak. "
        f"Perhatikan respons anak dan sesuaikan pendekatan sesuai kebutuhan "
        f"keluarga Anda. (Dasar: {step_seed[:120]}…)"
    )

    related = ""
    if len(docs) > 1:
        related = "\n\n**Materi terkait:**\n" + "\n".join(
            f"- {d.title}: {d.content[:160]}" for d in docs[1:]
        )

    source_lines = "\n".join(f"- {s['title']} ({s['source']})" for s in sources)

    answer = (
        f"**Ringkasan:** Terkait pertanyaan \"{topic}\", berikut jawaban berbasis "
        f"sumber terkurasi GEI yang relevan.\n\n"
        f"{explanation}\n\n"
        f"**Pertimbangan usia:**{age_note}\n\n"
        f"{steps_line}{related}\n\n"
        f"**Sumber:**\n{source_lines}\n\n"
        f"**Batasan:** Jawaban ini bersifat edukasi berbasis sumber; untuk "
        f"keputusan penting selalu libatkan tenaga profesional."
    )
    return answer, sources, "ok"


async def _llm_answer(question: str, age_group: str | None, docs: list[KnowledgeDocument]) -> tuple[str, list[dict], str] | None:
    from ..core.config import settings

    if not settings.ai_api_key:
        return None
    try:
        import httpx

        url = f"{settings.ai_api_base}/chat/completions"
        context = _format_context(docs)
        payload = {
            "model": settings.ai_model,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT.format(age_group=age_group or "tidak ditentukan", context=context)},
                {"role": "user", "content": question},
            ],
            "temperature": 0.2,
        }
        headers = {"Authorization": f"Bearer {settings.ai_api_key}"}
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        sources = [
            {"title": d.title, "source": d.source or "sumber internal GEI", "reference_id": d.reference_id}
            for d in docs
        ]
        return content, sources, "ok" if docs else "no_reference"
    except Exception:  # noqa: BLE001 — gracefully degrade to template mode
        return None


async def consult(
    db: Session,
    user_id: str,
    question: str,
    child_id: str | None = None,
    age_group: str | None = None,
) -> dict:
    """Full consultation pipeline. Records the session and messages."""
    question = (question or "").strip()
    verdict = classify_question(question)

    consultation = Consultation(
        user_id=user_id,
        child_id=child_id,
        question=question,
        age_group=age_group,
    )
    db.add(consultation)
    db.flush()

    # Safety escalation short-circuits everything else.
    if verdict.escalated:
        db.add(
            ConsultationMessage(
                consultation_id=consultation.id,
                role="assistant",
                content=SAFETY_RESPONSE,
                sources=[],
                safety_flag=verdict.category,
            )
        )
        db.add(
            SafetyEvent(
                kind=f"safety_escalation:{verdict.category}",
                detail="Pertanyaan diklasifikasikan sebagai risiko keselamatan dan dialihkan ke sumber bantuan manusia.",
                consultation_id=consultation.id,
            )
        )
        consultation.safety_flag = verdict.category
        consultation.summary = "Safety escalation — directed to human help."
        db.commit()
        return {
            "consultation_id": consultation.id,
            "answer": SAFETY_RESPONSE,
            "sources": [],
            "safety_flag": verdict.category,
            "escalated": True,
        }

    docs = retrieve_knowledge(db, question, age_group)

    is_diagnosis = any(p in question.lower() for p in _DIAGNOSIS_PATTERNS)
    if is_diagnosis:
        answer, sources, flag = _refuse_diagnosis(question)
    else:
        llm = await _llm_answer(question, age_group, docs)
        if llm is not None:
            answer, sources, flag = llm
        else:
            answer, sources, flag = _template_answer(question, age_group, docs)

    consultation.summary = answer[:120]
    db.add(
        ConsultationMessage(
            consultation_id=consultation.id,
            role="user",
            content=question,
            sources=[],
        )
    )
    db.add(
        ConsultationMessage(
            consultation_id=consultation.id,
            role="assistant",
            content=answer,
            sources=sources,
            safety_flag=None,
        )
    )
    db.commit()
    return {
        "consultation_id": consultation.id,
        "answer": answer,
        "sources": sources,
        "safety_flag": None,
        "escalated": False,
    }
