"""Seed the database with initial reference content and a demo account.

Run:  python -m app.seed
Creates tables, then inserts: categories, references, knowledge-base
documents, and a demo parent + family + child.
"""
from datetime import datetime, timedelta

from app.core.security import hash_password
from app.db import Base, SessionLocal, engine
from app.models import (
    Child,
    ContentCategory,
    Family,
    FamilyMember,
    KnowledgeDocument,
    Reference,
    User,
)


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("Database already seeded — skipping.")
            return

        # ---- demo account ----
        parent = User(
            email="demo@gei.local",
            full_name="Demo Orang Tua",
            role="parent",
            password_hash=hash_password("demo12345"),
        )
        db.add(parent)
        db.flush()
        family = Family(owner_id=parent.id, name="Keluarga Demo")
        db.add(family)
        db.flush()
        db.add(FamilyMember(family_id=family.id, user_id=parent.id, role="owner"))
        child = Child(
            family_id=family.id,
            name="Anak Demo",
            birth_date=datetime.now() - timedelta(days=365 * 4),
        )
        db.add(child)

        # ---- categories (12 pillars, P0 subset) ----
        for name in [
            "Parenting Education",
            "Child Psychology",
            "Growth & Development",
            "Character, Moral & Ethics",
            "Indonesian Culture",
            "Environment Education",
            "Anti-Bullying & Social Intelligence",
            "Family Financial Wellness",
            "AI Parenting Consultation",
        ]:
            db.add(ContentCategory(name=name))

        # ---- references ----
        refs = [
            Reference(
                title="Growth and development of children 0-5 years",
                author_or_publisher="World Health Organization (WHO)",
                url="https://www.who.int/news-room/fact-sheets/detail/child-growth-and-development",
                year=2023,
                expertise_field="Health & Development",
                reviewer_name="Reviewer Kesehatan GEI",
                validation_status="approved",
            ),
            Reference(
                title="Pedoman Pemantauan Pertumbuhan Anak",
                author_or_publisher="Ikatan Dokter Anak Indonesia (IDAI)",
                url="https://idai.or.id",
                year=2023,
                expertise_field="Pediatrics",
                reviewer_name="Reviewer Kesehatan GEI",
                validation_status="approved",
            ),
            Reference(
                title="Panduan Pengasuhan dan Kecerdasan Emosi Anak",
                author_or_publisher="Himpunan Psikologi Indonesia (HIMPSI)",
                url="https://himpsi.or.id",
                year=2023,
                expertise_field="Psikologi",
                reviewer_name="Reviewer Psikologi GEI",
                validation_status="approved",
            ),
            Reference(
                title="UNICEF Parenting Guidance",
                author_or_publisher="UNICEF",
                url="https://www.unicef.org",
                year=2024,
                expertise_field="Child Wellbeing",
                reviewer_name="Reviewer Kesejahteraan Anak GEI",
                validation_status="approved",
            ),
        ]
        db.add_all(refs)
        db.flush()

        # ---- knowledge base documents ----
        kb_docs = [
            KnowledgeDocument(
                title="Membangun Keamanan Emosional Anak Usia Dini",
                source="WHO / UNICEF — panduan pengasuhan",
                reference_id=refs[0].id,
                age_groups=["0-2", "3-5"],
                content=(
                    "Keamanan emosional anak dibangun melalui respons yang konsisten, "
                    "sentuhan hangat, dan pengakuan terhadap emosi anak. Ketika anak "
                    "memperlihatkan kemarahan atau kecemasan, help mereka mengidentifikasi "
                    "perasaan tersebut dengan kata-kata sederhana, lalu menemani sampai "
                    "emosi mereda. Jangan mengabaikan atau menghukum emosi anak; ini "
                    "membentuk dasar rasa percaya diri dan hubungan sehat di masa depan."
                ),
            ),
            KnowledgeDocument(
                title="Perkembangan Bahasa dan Komunikasi Anak 3-5 Tahun",
                source="IDAI — pedoman perkembangan anak",
                reference_id=refs[1].id,
                age_groups=["3-5", "6-9"],
                content=(
                    "Anak usia 3-5 tahun berkembang pesat dalam bahasa. Berbicara "
                    "sering, membaca cerita bersama, dan menanyakan hal-hal sehari-hari "
                    "mendukung perkembangan bahasa. Gunakan kalimat pendek dan jelas, "
                    "beri waktu anak merespons, dan jangan menyela. Perasaan diucapkan "
                    "dengan kata-kata membantu anak memahami diri sendiri dan orang lain."
                ),
            ),
            KnowledgeDocument(
                title="Mengelola Kemarahan Anak dengan Tenang",
                source="HIMPSI — kecerdasan emosi",
                reference_id=refs[2].id,
                age_groups=["3-5", "6-9", "10-12"],
                content=(
                    "Kemarahan anak adalah emosi normal yang perlu diarahkan, bukan "
                    "dibungkam. Saat anak marah: tetap tenang, berjongkok setinggi anak, "
                    "akui emosinya ('kamu marah karena...'), tetap menetapkan batasan "
                    "yang jelas, dan tawarkan pilihan untuk menenangkan diri. Model "
                    "pengelolaan emosi ini mengajarkan anak mengatur perasaan dengan "
                    "cara yang sehat."
                ),
            ),
            KnowledgeDocument(
                title="Mendukung Kemandirian Anak Usia 6-9 Tahun",
                source="WHO / UNICEF — perkembangan anak",
                reference_id=refs[3].id,
                age_groups=["6-9", "10-12"],
                content=(
                    "Usia 6-9 tahun adalah masa tumbuh kembang kemandirian. Berikan "
                    "tugas kecil yang sesuai usia (menyiapkan barang sendiri, membantu "
                    "pekerjaan rumah sederhana), biarkan mereka mencoba dan occasionally "
                    "gagal, dan puji usaha, bukan hanya hasil. Kemandirian yang tumbuh "
                    "dengan dukungan membangun rasa kompeten dan tanggung jawab."
                ),
            ),
            KnowledgeDocument(
                title="Kapan Meminta Bantuan Profesional untuk Anak",
                source="HIMPSI / IDAI — panduan rujukan",
                reference_id=refs[2].id,
                age_groups=["3-5", "6-9", "10-12", "13-15", "16-18"],
                content=(
                    "Beberapa tanda bahwa mungkin bermanfaat untuk berkonsultasi dengan "
                    "tenaga profesional (dokter anak, psikolog): perilaku atau emosi "
                    "yang sangat mengganggu keseharian anak dan keluarga dalam jangka "
                    "panjang, keterlambatan perkembangan yang signifikan, gejala "
                    "kecemasan atau ketakutan yang intens, atau perubahan pola tidur dan "
                    "makan yang drastis. Meminta bantuan adalah langkah proaktif, bukan "
                    "kegagalan. GEI tidak memberikan diagnosis — temukan tenaga "
                    "profesional yang kompeten untuk penilaian."
                ),
            ),
        ]
        db.add_all(kb_docs)
        db.commit()
        print("Seed complete.")
        print("  Demo login: demo@gei.local / demo12345")
        print(f"  Family id: {family.id}  Child id: {child.id}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
