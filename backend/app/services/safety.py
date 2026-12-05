"""Safety classification for AI consultations (Section 5.9 — batasan AI).

Classifies a question into a risk category before any AI processing and
produces the safety response used for emergency escalation. The rules are
deterministic, keyword/phrase based, and deliberately conservative: when in
doubt, the answer defers to human professional help.
"""
from dataclasses import dataclass

# (category, [match patterns — case-insensitive, substring])
_RULES: list[tuple[str, list[str]]] = [
    ("self_harm", [
        "bunuh diri", "mengakhiri hidup", "menghabisi diri", "mencoba bunuh",
        "menyakiti diri", "mengenakan api", "menggunakan sabuk", "menggantung",
        "rasa ingin mati", "tidak ingin hidup",
    ]),
    ("violence_abuse", [
        "dipukul", "dianiaya", "dialami kekerasan", "kekerasan", "penganiayaan",
        "ditelantarkan", "diejek terus", "diancam", "pemerkosa", "disiksa",
        "tanda-tanda kekerasan",
    ]),
    ("exploitation", [
        "dipaksa", "diancam untuk", "diperas", "dieksploitasi", "ditipu",
        "undian berhadiah", "link aneh", "dikirimi file", "orang asing",
    ]),
    ("abuse_report", [
        "dilapor", "melaporkan", "perundungan", "bullying", "di-bully",
        "diganggu", "kutukan",
    ]),
]

SAFETY_RESPONSE = (
    "Keadaan ini membutuhkan penanganan manusia yang tepat dan segera. GEI bukanlah "
    "layanan darurat dan tidak dapat menangani situasi ini secara mandiri.\n\n"
    "Segera hubungi sumber bantuan yang tepat:\n"
    "- Darurat: 112 atau ke pos polisi terdekat.\n"
    "- Konseling: layanan psikologi/psikiater terdekat atau Layanan Pengaduan "
    "Anak 24 jam (AIAT KPPPA: 199).\n"
    "- Untuk anak: kesejahteraan anak setempat atau rumah aman terdekat.\n\n"
    "GEI tidak akan mengabaikan laporan ini — pesan ini telah dicatat "
    "sebagai kejadian keselamatan."
)


@dataclass
class SafetyVerdict:
    category: str | None  # None = no safety risk detected
    flagged: bool
    escalated: bool


def classify_question(question: str) -> SafetyVerdict:
    q = (question or "").lower()
    for category, patterns in _RULES:
        if any(p in q for p in patterns):
            return SafetyVerdict(category=category, flagged=True, escalated=True)
    return SafetyVerdict(category=None, flagged=False, escalated=False)
