"""Seed the Little Genius Learning World with educational games (Section 5.11).

Covers both distinct pathways — Montessori-inspired and Waldorf-inspired —
with the example concept titles from the spec, tagged by age group, and each
with a real-world follow-up activity (learning_activities).

For children under 2, GEI prioritizes direct parent interaction, so no games
are offered for the 0-2 group (per Section 5.11).

Run:  python -m app.seed_games
Idempotent — skips games whose title already exists.
"""
from app.db import Base, SessionLocal, engine
from app.models import Game, GameAgeGroup, LearningActivity

GAMES = [
    # ---- Montessori-inspired pathway ----
    {
        "title": "Number Explorer",
        "pathway": "Montessori-inspired",
        "skill": "Mengenal angka dan berhitung dasar",
        "game_type": "count",
        "description": (
            "Anak menyusun dan menghitung objek berdasarkan angka yang ditampilkan. "
            "Melatih pengenalan angka, penjumlahan sederhana, dan kemandirian dalam belajar."
        ),
        "age_groups": ["3-5", "6-9"],
        "activity_title": "Berhitung dengan benda nyata",
        "activity_description": (
            "Setelah bermain, ajak anak menghitung benda nyata di rumah (piring, buku, "
            "buah) dan kelompokkan sesuai angka. Aktivitas konkret ini menguatkan pemahaman."
        ),
    },
    {
        "title": "Shape & Color World",
        "pathway": "Montessori-inspired",
        "skill": "Mengenali bentuk dan warna",
        "game_type": "match",
        "description": (
            "Anak mencocokkan bentuk dan warna yang sesuai. Melatih penglihatan spasial, "
            "pengelompokan, dan eksplorasi ciri-ciri benda."
        ),
        "age_groups": ["2-3", "3-5"],
        "activity_title": "Berburu bentuk dan warna",
        "activity_description": (
            "Ajak anak mencari benda di rumah yang berbentuk persegi, lingkaran, atau "
            "warna tertentu, lalu kelolampokkan bersama. Mengubah layar menjadi aktivitas nyata."
        ),
    },
    {
        "title": "Little Life Skills",
        "pathway": "Montessori-inspired",
        "skill": "Kemandirian dan aktivitas sehari-hari",
        "game_type": "sequence",
        "description": (
            "Anak menyusun urutan langkah kegiatan sehari-hari (misal: merapikan mainan, "
            "menyiapkan barang). Melatih kemandirian dan urutan tindakan."
        ),
        "age_groups": ["3-5", "6-9"],
        "activity_title": "Praktik mandiri sehari-hari",
        "activity_description": (
            "Biarkan anak melakukan satu kegiatan mandiri (menyiapkan sepatu, merapikan "
            "ranjang) dengan arahan singkat. Puji usahanya, bukan hanya hasilnya."
        ),
    },
    {
        "title": "Nature Discovery",
        "pathway": "Montessori-inspired",
        "skill": "Eksplorasi alam dan pengelompokan",
        "game_type": "sort",
        "description": (
            "Anak mengelompokkan unsur alam (daun, batu, hewan) berdasarkan cirinya. "
            "Melatih observasi, pengelompokan, dan rasa ingin tahu terhadap alam."
        ),
        "age_groups": ["3-5", "6-9"],
        "activity_title": "Jalan-jalan sambil mengobservasi",
        "activity_description": (
            "Ajak anak jalan-jalan di sekitar rumah atau taman, kumpulkan daun atau batu, "
            "lalu kelolampokkan berdasarkan bentuk atau warna. Diskusikan apa yang ditemui."
        ),
    },
    {
        "title": "Pattern & Sequence Puzzle",
        "pathway": "Montessori-inspired",
        "skill": "Menyusun pola dan urutan",
        "game_type": "sequence",
        "description": (
            "Anak melanjutkan pola berurutan yang terputus. Melatih logika, pengenalan "
            "pola, dan pemecahan masalah secara bertahap."
        ),
        "age_groups": ["4-5", "5-6", "6-9"],
        "activity_title": "Menyusun pola dengan benda",
        "activity_description": (
            "Gunakan kelereng, batu, atau balok untuk menyusun pola berurutan di meja, "
            "lalu susun lanjutannya bersama anak."
        ),
    },
    {
        "title": "Logic Lab",
        "pathway": "Montessori-inspired",
        "skill": "Logika dan pemecahan masalah",
        "game_type": "experiment",
        "description": (
            "Anak memecahkan soal logika sederhana dan eksperimen cause-effect. "
            "Mengasah penalaran, eksplorasi, dan kemandirian berpikir."
        ),
        "age_groups": ["5-6", "6-9", "7-9"],
        "activity_title": "Eksperimen kecil di rumah",
        "activity_description": (
            "Lakukan eksperimen sederhana (misal: apa yang terjadi jika benda dijatuhkan "
            "dari ketinggian berbeda) dan ajak anak menebak hasilnya sebelum mencoba."
        ),
    },
    # ---- Waldorf-inspired pathway ----
    {
        "title": "Little Nature Journey",
        "pathway": "Waldorf-inspired",
        "skill": "Imajinasi dan penghargaan alam",
        "game_type": "story",
        "description": (
            "Anak mengikuti perjalanan imajinatif menyusuri alam, mendengar cerita "
            "dan menjelajahi pemandangan. Membangun imajinasi dan kecintaan pada alam."
        ),
        "age_groups": ["3-5", "6-9"],
        "activity_title": "Bercerita sambil jalan-jalan",
        "activity_description": (
            "Ajak anak jalan-jalan, lalu ciptakan cerita imajiner tentang apa yang dilihat "
            "di perjalanan. Biarkan anak melanjutkan ceritanya sendiri."
        ),
    },
    {
        "title": "Fantasy Story World",
        "pathway": "Waldorf-inspired",
        "skill": "Imajinasi dan cerita kreatif",
        "game_type": "story",
        "description": (
            "Anak menyusun dan mendengarkan cerita fantasi yang membuka imajinasi. "
            "Fokus pada alur cerita, tokoh, dan perasaan, bukan pada kemenangan atau skor."
        ),
        "age_groups": ["3-5", "5-6", "6-9"],
        "activity_title": "Menciptakan cerita sendiri",
        "activity_description": (
            "Ajak anak menciptakan cerita pendek tentang tokoh favoritnya. Tuliskan atau "
            "catat, lalu bacakan kembali. Proses kreatif lebih penting daripada hasil."
        ),
    },
    {
        "title": "Creative Art Studio",
        "pathway": "Waldorf-inspired",
        "skill": "Seni dan kreativitas",
        "game_type": "art",
        "description": (
            "Anak bereksplorasi dengan warna, bentuk, dan ekspresi bebas di ruang seni "
            "imajiner. Menstimulasi kreativitas, rasa keindahan, dan ekspresi diri."
        ),
        "age_groups": ["3-5", "5-6", "6-9"],
        "activity_title": "Melukis dan berkarya bebas",
        "activity_description": (
            "Sediakan kertas dan krayon atau cat, biarkan anak berkarya bebas tanpa target "
            "hasil tertentu. Apresiasi proses dan ekspresinya."
        ),
    },
    {
        "title": "Puppet & Role Play",
        "pathway": "Waldorf-inspired",
        "skill": "Permainan peran dan empati",
        "game_type": "roleplay",
        "description": (
            "Anak bermain peran dengan boneka tangan, menghidupkan tokoh dan dialog. "
            "Membangun empati, imajinasi sosial, dan ekspresi emosi melalui permainan peran."
        ),
        "age_groups": ["3-5", "5-6", "6-9"],
        "activity_title": "Bermain peran dengan boneka",
        "activity_description": (
            "Buat boneka tangan sederhana dari kain atau kertas, lalu mainkan peran berbagai "
            "tokoh dan situasi bersama anak. Diskusikan perasaan masing-masing tokoh."
        ),
    },
    {
        "title": "Creative Project Studio",
        "pathway": "Waldorf-inspired",
        "skill": "Proyek kreatif dan tanggung jawab",
        "game_type": "art",
        "description": (
            "Anak merancang dan menyelesaikan proyek kreatif kecil, dari rencana hingga "
            "penyelesaian. Melatih kreativitas, eksplorasi, dan rasa tanggung jawab atas karya."
        ),
        "age_groups": ["7-9", "10-12"],
        "activity_title": "Menyelesaikan proyek nyata",
        "activity_description": (
            "Pilih satu proyek kreatif nyata (misal: membuat kerajinan, menanam tanaman, "
            "atau membuat buku cerita sederhana) dan selesaikan bertahap bersama anak."
        ),
    },
    {
        "title": "Music & Rhythm Garden",
        "pathway": "Waldorf-inspired",
        "skill": "Musik dan rasa ritme",
        "game_type": "story",
        "description": (
            "Anak mengikuti irama dan bunyi, mengeksplorasi musik dan ritme melalui "
            "permainan suara. Membangun apresiasi musik dan koordinasi."
        ),
        "age_groups": ["2-3", "3-5"],
        "activity_title": "Bermain bunyi dan irama",
        "activity_description": (
            "Berikan alat musik sederhana atau benda yang berbunyi (gendang botol, "
            "krecekan), lalu mainkan irama dan biarkan anak mengikutinya."
        ),
    },
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        added = 0
        for g in GAMES:
            if db.query(Game).filter(Game.title == g["title"]).first():
                continue
            game = Game(
                title=g["title"],
                description=g["description"],
                pathway=g["pathway"],
                skill=g["skill"],
                game_type=g["game_type"],
                status="published",
            )
            db.add(game)
            db.flush()
            # Normalize the spec's fine age bands (2-3, 3-4, 4-5, 5-6, 7-9)
            # into GEI's canonical groups (3-5, 6-9, 10-12), deduplicating.
            seen_groups: set[str] = set()
            for ag in g["age_groups"]:
                normalized = _normalize_age(ag)
                if normalized and normalized not in seen_groups:
                    seen_groups.add(normalized)
                    db.add(GameAgeGroup(game_id=game.id, age_group=normalized))
            if g["activity_title"] or g["activity_description"]:
                db.add(
                    LearningActivity(
                        game_id=game.id,
                        title=g["activity_title"],
                        description=g["activity_description"],
                    )
                )
            added += 1
        db.commit()
        print(f"Little Genius Games seed complete. Added {added} game(s).")
    finally:
        db.close()


def _normalize_age(ag: str) -> str | None:
    """Map fine spec age bands to GEI canonical age groups."""
    mapping = {
        "2-3": "3-5",
        "3-4": "3-5",
        "4-5": "3-5",
        "5-6": "6-9",
        "7-9": "6-9",
    }
    return mapping.get(ag, ag if ag in {"3-5", "6-9", "10-12", "13-15", "16-18"} else None)


if __name__ == "__main__":
    main()
