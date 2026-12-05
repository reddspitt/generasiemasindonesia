"""Seed Family Financial Wellness: categories + KB documents + profile.

Run:  python -m app.seed_finance
Idempotent.
"""
from datetime import datetime, timezone

from app.db import Base, SessionLocal, engine
from app.models import (
    Family,
    FamilyFinanceProfile,
    FinanceCategory,
    KnowledgeDocument,
    Reference,
    User,
)

CATEGORIES = [
    ("Gaji", "income", "Pemasukan utama dari pekerjaan"),
    ("Honor / Pekerjaan Lepas", "income", "Pemasukan dari pekerjaan sampingan"),
    ("Bantuan Keluarga", "income", "Bantuan dari keluarga"),
    ("Pemasukan Lainnya", "income", "Pemasukan selain di atas"),
    ("Makanan", "expense", "Belanja makanan dan minuman"),
    ("Transportasi", "expense", "Transportasi dan bahan bakar"),
    ("Listrik, Air, Gas", "expense", "Kebutuhan dasar rumah"),
    ("Pendidikan", "expense", "Biaya pendidikan dan kursus"),
    ("Kesehatan", "expense", "Kesehatan dan obat-obatan"),
    ("Pakaian", "expense", "Pakaian dan kebutuhan pribadi"),
    ("Hiburan", "expense", "Hiburan dan rekreasi"),
    ("Tabungan & Investasi", "expense", "Alokasi untuk menabung/investasi"),
    ("Pengeluaran Lainnya", "expense", "Pengeluaran selain di atas"),
]

KB_DOCS = [
    {
        "title": "Dasar-Dasar Anggaran Keluarga",
        "source": "materi literasi keuangan GEI",
        "age_groups": ["6-9", "10-12", "13-15", "16-18"],
        "content": (
            "Anggaran keluarga adalah rencana bagaimana penghasilan digunakan. Langkah sederhana: "
            "catat semua pemasukan, catat semua pengeluaran, kelompokkan pengeluaran ke kategori, "
            "dan tetapkan batas untuk setiap kategori. Prioritas anggaran: kebutuhan pertama "
            "(makanan, transportasi, listrik, pendidikan), kemudian tabungan dan investasi, "
            "kemudian keinginan. Tinjau anggaran setiap bulan dan sesuaikan jika diperlukan. "
            "Anggaran yang konsisten membantu keluarga mengelola keuangan dengan sadar dan terkendali."
        ),
    },
    {
        "title": "Membedah Kebutuhan dan Keinginan",
        "source": "materi literasi keuangan GEI",
        "age_groups": ["6-9", "10-12", "13-15", "16-18"],
        "content": (
            "Kebutuhan adalah hal yang mutlak diperlukan untuk hidup dan berfungsi (makanan, "
            "tempat tinggal, pendidikan, kesehatan). Keinginan adalah hal yang menyenangkan tapi "
            "tidak mutlak (hiburan, barang mewah, makan di luar). Mengelola keuangan dimulai dari "
            "mengenali perbedaan ini: penuhi kebutuhan terlebih dahulu, lalu alokasikan sisa untuk "
            "keinginan secara bijak. Ajarkan anak sejak dini untuk mempertimbangkan apakah suatu "
            "hal merupakan kebutuhan atau keinginan sebelum membelanjakan uang."
        ),
    },
    {
        "title": "Membangun Dana Darurat",
        "source": "materi literasi keuangan GEI",
        "age_groups": ["10-12", "13-15", "16-18"],
        "content": (
            "Dana darurat adalah uang yang disiapkan untuk pengeluaran tak terduga — kehilangan "
            "pekerjaan, sakit, atau kebutuhan mendesak. Idealnya setara dengan beberapa bulan "
            "pengeluaran bulanan. Langkah membangunnya: hitung pengeluaran bulanan, tentukan "
            "target dana darurat (misal 3-6 bulan pengeluaran), dan sisihkan sejumlah tetap setiap "
            "bulan sampai tercapai. Simpan dana darurat di tempat yang mudah diakses dan aman, "
            "terpisah dari uang belanja sehari-hari."
        ),
    },
    {
        "title": "Mengenal Tabungan dan Investasi Dasar",
        "source": "materi literasi keuangan GEI",
        "age_groups": ["13-15", "16-18"],
        "content": (
            "Tabungan adalah menyisihkan uang untuk tujuan tertentu dengan menyimpannya secara "
            "aman. Investasi adalah menaruh uang agar dapat berkembang, namun membawa risiko — "
            "imbal hasil tidak dijamin dan nilai bisa naik maupun turun. Sebelum berinvestasi, "
            "pastikan kebutuhan dasar dan dana darurat sudah terpenuhi. Pahami instrumen yang "
            "dipilih, risikonya, dan jangka waktunya. Jangan tergiur janji keuntungan pasti — "
            "investasi yang sah selalu memiliki risiko. Untuk keputusan investasi, libatkan "
            "penasihat keuangan yang berwenang."
        ),
    },
    {
        "title": "Literasi Keuangan dan Pencegahan Penipuan",
        "source": "materi literasi keuangan GEI",
        "age_groups": ["10-12", "13-15", "16-18"],
        "content": (
            "Pencegahan penipuan dimulai dari kewaspadaan. Waspadai tawaran yang menjanjikan "
            "keuntungan cepat atau pasti, permintaan data pribadi atau kata sandi, tautan atau "
            "file mencurigakan, dan tekanan untuk segera memutuskan. Jangan membagikan data "
            "pribadi, PIN, atau kredensial perbankan kepada siapa pun. Verifikasi tawaran melalui "
            "sumber resmi. Edukasi keluarga — terutama anak dan remaja — agar terbiasa berpikir "
            "sebelum merespons tawaran keuangan yang tidak wajar."
        ),
    },
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # categories
        for name, kind, desc in CATEGORIES:
            if db.query(FinanceCategory).filter_by(name=name, kind=kind).first():
                continue
            db.add(FinanceCategory(name=name, kind=kind, description=desc))

        # KB docs
        ref = db.query(Reference).filter(Reference.validation_status == "approved").first()
        for d in KB_DOCS:
            if db.query(KnowledgeDocument).filter_by(title=d["title"]).first():
                continue
            db.add(KnowledgeDocument(
                title=d["title"],
                content=d["content"],
                source=d["source"],
                reference_id=ref.id if ref else None,
                age_groups=d["age_groups"],
                status="approved",
            ))

        # finance profile for the demo family
        demo = db.query(User).filter_by(email="demo@gei.local").first()
        if demo:
            fam = db.query(Family).filter_by(owner_id=demo.id).first()
            if fam and not db.query(FamilyFinanceProfile).filter_by(family_id=fam.id).first():
                db.add(FamilyFinanceProfile(family_id=fam.id, currency="IDR"))

        db.commit()
        print("Finance seed complete.")
        print(f"  Categories: {db.query(FinanceCategory).count()}")
        print(f"  Finance KB docs: {db.query(KnowledgeDocument).filter(KnowledgeDocument.title.in_([d['title'] for d in KB_DOCS])).count()}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
