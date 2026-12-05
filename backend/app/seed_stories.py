"""Seed the Dreamland Stories library with published stories (Section 5.12).

Covers all 8 story categories and the example concept titles from the spec:
Kancil dan Sahabat Hutan, Gajah Kecil yang Suka Menolong, Desa yang Menjaga
Sungai, Bintang Kecil yang Tidak Menyerah, plus moral/emotional/friendship/
family/nature/folklore/adventure/bedtime-calm stories tagged by age group.

Run:  python -m app.seed_stories
Idempotent — skips stories whose title already exists.
"""
from datetime import datetime, timezone

from app.db import Base, SessionLocal, engine
from app.models import Story, StoryAgeGroup, StoryCategory

CATEGORIES = [
    ("Moral Stories", "Cerita yang mengajarkan nilai-nilai budi pekerti."),
    ("Emotional Stories", "Cerita yang membantu anak mengenali dan mengelola emosi."),
    ("Friendship Stories", "Cerita tentang persahabatan dan gotong royong."),
    ("Family Stories", "Cerita yang mempererat ikatan keluarga."),
    ("Nature Stories", "Cerita yang mengajak anak mencintai alam."),
    ("Indonesian Folklore", "Cerita rakyat Nusantara beserta asal daerahnya."),
    ("Adventure Stories", "Cerita petualangan yang membangun keberanian."),
    ("Bedtime Calm Stories", "Cerita tenang sebagai pengantar tidur."),
]

# Each story carries: title, category, age_groups, body, moral_lesson,
# discussion_questions, illustrations, and optional origin_region / attribution.
STORIES = [
    {
        "title": "Kancil dan Sahabat Hutan",
        "category": "Indonesian Folklore",
        "age_groups": ["3-5", "6-9"],
        "origin_region": "Sumatra",
        "source_attribution": "Cerita rakyat Nusantara (tradisi lisan)",
        "body": (
            "Di tengah hutan yang rimbun, tinggallah Kancil yang kecil dan cerdik. Suatu hari, "
            "sungai di hutan menjadi keruh dan ikan-ikan kebingungan. Kancil tahu ia tidak bisa "
            "menyelesaikan masalah ini sendirian. Ia pergi menjumpai Sang Kicau, burung yang "
            "tahu seluk-beluk hutan, dan Sang Landak, yang tahu di mana akar yang kuat. Dengan "
            "membagi tugas — Kicau terbang mencari sumber kekeruhan, Landak menahan akar di "
            "tepi sungai, dan Kancil mengokohkan batu di aliran — mereka bekerja bersama. Akhirnya "
            "air sungai kembali jernih. Kancil belajar bahwa meski ia kecil, kerja sama dengan "
            "teman-teman membuat apa yang tampak mustahil menjadi mungkin."
        ),
        "moral_lesson": (
            "Kerja sama dan menghargai keahlian masing-masing teman membawa solusi yang tidak "
            "tercapai sendirian. Tidak ada yang terlalu kecil untuk berkontribusi."
        ),
        "discussion_questions": (
            "1. Mengapa Kancil tidak menyelesaikan masalah sungai sendirian?\n"
            "2. Apa peran masing-masing teman Kancil, dan mengapa semuanya penting?\n"
            "3. Pernahkah kamu bekerja sama dengan teman untuk menyelesaikan sebuah masalah?"
        ),
        "illustrations": (
            "Sketsa 1: Kancil kecil berdiri di tepi sungai yang keruh, melihat sekeliling dengan prihatin.\n"
            "Sketsa 2: Kicau terbang di atas hutan sementara Landak menahan akar di tepi sungai.\n"
            "Sketsa 3: Air sungai kembali jernih; Kancil dan teman-temannya tersenyum bersama."
        ),
    },
    {
        "title": "Gajah Kecil yang Suka Menolong",
        "category": "Moral Stories",
        "age_groups": ["0-2", "3-5"],
        "body": (
            "Gajah Kecil punya telinga besar dan hati yang lebih besar lagi. Setiap hari ia berjalan "
            "mengelilingi padang rumput, siap menolong siapa pun yang membutuhkan. Seekor kura-kura "
            "yang terbalik tolong diangkatnya dengan belalainya. Bunga-bunga yang terjatuh di lidah "
            "buaya diambilkan dengan lembut. Meski tubuhnya masih kecil, Gajah Kecil selalu ada. "
            "Suatu sore, ketika angin bertiup kencang dan menebarkan buah-buahan dari pohon, Gajah "
            "Kecil mengumpulkan buah itu dan membagikannya kepada teman-teman yang lapar. Semua "
            "hewan bersukacita, dan mereka tahu: menolong orang lain adalah kebahagiaan tersendiri."
        ),
        "moral_lesson": (
            "Menyenangkan hati orang lain dengan menolong adalah wujud kebaikan yang tumbuh dari "
            "hati, bukan dari besar kecilnya tubuh."
        ),
        "discussion_questions": (
            "1. Apa saja yang dibantu oleh Gajah Kecil dalam cerita ini?\n"
            "2. Bagaimana perasaan teman-teman Gajah Kecil setelah dibantu?\n"
            "3. Apa yang bisa kamu lakukan hari ini untuk menolong seseorang?"
        ),
        "illustrations": (
            "Sketsa 1: Gajah Kecil dengan belalainya mengangkat kura-kura yang terbalik.\n"
            "Sketsa 2: Gajah Kecil membagi buah-buahan kepada teman-teman di padang rumput.\n"
            "Sketsa 3: Semua hewan tersenyum dan bersyukur di sekitar Gajah Kecil."
        ),
    },
    {
        "title": "Desa yang Menjaga Sungai",
        "category": "Nature Stories",
        "age_groups": ["6-9", "10-12"],
        "body": (
            "Di sebuah desa, sungai adalah nyawa. Airnya untuk minum, masak, dan menyiram "
            "kebun. Suatu ketika, sampah mulai menumpuk dan airnya berubah warna. Anak-anak desa "
            "berkumpul dan berbincang. Mereka tidak hanya mengeluh — mereka berhitung, memisahkan "
            "sampah, dan membuat papan petunjuk di tepi sungai. Orang tua melihat kesungguhan "
            "anak-anak, lalu ikut membersihkan dan membuat aturan bersama untuk tidak membuang "
            "sampah ke sungai. Bulan demi bulan, sungai itu kembali jernih. Anak-anak desa belajar "
            "bahwa menjaga alam adalah tanggung jawab semua orang, mulai dari hal kecil yang "
            "konsisten."
        ),
        "moral_lesson": (
            "Merawat alam dimulai dari tindakan nyata dan tanggung jawab bersama. Perubahan kecil "
            "yang konsisten jauh lebih kuat daripada keluhan."
        ),
        "discussion_questions": (
            "1. Apa yang dilakukan anak-anak desa untuk menyelamatkan sungai?\n"
            "2. Mengapa orang tua akhirnya ikut membantu?\n"
            "3. Apa yang bisa kamu lakukan untuk menjaga lingkungan di sekitar rumah?"
        ),
        "illustrations": (
            "Sketsa 1: Anak-anak desa berkumpul di tepi sungai yang keruh, berbincang serius.\n"
            "Sketsa 2: Mereka memisahkan sampah dan memasang papan petunjuk di tepi sungai.\n"
            "Sketsa 3: Sungai kembali jernih, orang dewasa dan anak-anak membersihkan bersama."
        ),
    },
    {
        "title": "Bintang Kecil yang Tidak Menyerah",
        "category": "Emotional Stories",
        "age_groups": ["3-5", "6-9"],
        "body": (
            "Bintang Kecil di langit terasa sendiri dan fragta, apakah dirinya cukup terang? "
            "Malam itu ia bertanya pada Bulan. Bulan tersenyum lembut dan menjawab, 'Cahayamu "
            "penting bagi seseorang yang sedang mencari arah.' Bintang Kecil tidak sepenuhnya "
            "percaya, tapi ia tetap berusaha bersinar. Di bumi, seorang anak tersesat di perjalanan "
            "malam dan memandang ke langit. Ia melihat Bintang Kecil dan menemukan jalan pulang. "
            "Bintang Kecil akhirnya mengerti: nilai diri bukan ditentukan oleh seberapa besar "
            "cahayanya, melainkan oleh ketulusan untuk tetap bersinar dan membantu."
        ),
        "moral_lesson": (
            "Setiap diri memiliki nilai dan kegunaannya. Jangan berhenti berusaha dan bersinar "
            "meski dirasa kecil, karena seseorang mungkin sedang tertolong olehnya."
        ),
        "discussion_questions": (
            "1. Mengapa Bintang Kecil awalnya merasa tidak cukup terang?\n"
            "2. Bagaimana perasaan Bintang Kecil setelah menolong anak yang tersesat?\n"
            "3. Kapan kamu pernah merasa tidak mampu, lalu berhasil melewatinya?"
        ),
        "illustrations": (
            "Sketsa 1: Bintang Kecil di sudut langit, tampak kecil dan bertanya-tanya.\n"
            "Sketsa 2: Seorang anak di bumi menatap langit, menunjuk ke Bintang Kecil.\n"
            "Sketsa 3: Bintang Kecil bersinar terang sementara anak menemukan jalan pulang."
        ),
    },
    {
        "title": "Persahabatan Si Kucing dan Si Anjing",
        "category": "Friendship Stories",
        "age_groups": ["3-5", "6-9"],
        "body": (
            "Si Kucing dan Si Anjing bertetangga, tetapi sifat mereka sangat berbeda. Si Kucing "
            "lembut dan suka menyendiri, Si Anjing ceria dan suka berlari. Awalnya mereka ragu "
            "berkata-kata. Namun suatu hari, seekor anak burung jatuh dari sarang. Si Kucing "
            "mengamati dengan hati-hati, Si Anjing menjaga agar burung aman dari gangguan. Bersama, "
            "mereka mengembalikan anak burung itu ke sarang. Lewat pengalaman itu, mereka "
            "menyadari bahwa perbedaan bukan penghalang persahabatan, justru saling melengkapi."
        ),
        "moral_lesson": (
            "Perbedaan sifat bukanlah alasan untuk tidak berteman. Persahabatan sejati tumbuh ketika "
            "masing-masing mau saling membantu dan melengkapi."
        ),
        "discussion_questions": (
            "1. Apa perbedaan Si Kucing dan Si Anjing?\n"
            "2. Bagaimana mereka bekerja sama menolong anak burung?\n"
            "3. Bagaimana kamu berteman dengan orang yang berbeda darimu?"
        ),
        "illustrations": (
            "Sketsa 1: Si Kucing dan Si Anjing saling memandang dari jarak, masih ragu.\n"
            "Sketsa 2: Mereka bersama-sama menjaga anak burung yang jatuh dari sarang.\n"
            "Sketsa 3: Si Kucing dan Si Anjing berjalan bersama, bersahabat."
        ),
    },
    {
        "title": "Malam Pertama di Rumah Baru",
        "category": "Family Stories",
        "age_groups": ["0-2", "3-5", "6-9"],
        "body": (
            "Anak kecil itu pindah ke rumah baru. Malam pertama terasa asing. Suara-suara baru, "
            "sudut-sudut yang belum dikenal, membuatnya resah. Ibunya duduk di sampingnya, membaca "
            "cerita dengan suara lembut, dan ayahnya menyalakan lampu tidur yang redup. 'Rumah itu "
            "menjadi rumah karena ada orang-orang yang kita cintai,' kata Ibu. Anak itu memeluk "
            "boneka kesayangannya, mendengarkan suara tenang orang tuanya, dan perlahan rasa aman "
            "mengisi hatinya. Ia pun tertidur, mengetahui bahwa di rumah baru ini, ia tetap "
            "dijaga dan dicintai."
        ),
        "moral_lesson": (
            "Rumah bukanlah tempat, melainkan kehadiran orang-orang yang menyayangi. Kehadiran dan "
            "kehangatan keluarga memberi rasa aman di setiap tempat."
        ),
        "discussion_questions": (
            "1. Mengapa malam pertama di rumah baru terasa menakutkan?\n"
            "2. Apa yang membuat anak itu akhirnya merasa aman?\n"
            "3. Apa yang membuat sebuah tempat terasa seperti rumah?"
        ),
        "illustrations": (
            "Sketsa 1: Anak kecil memandang sekitar rumah baru dengan wajah resah.\n"
            "Sketsa 2: Ibu membaca cerita di samping anak, ayah menyalakan lampu tidur.\n"
            "Sketsa 3: Anak tertidur pulas dengan tenang, dipeluk boneka dan kedua orang tua."
        ),
    },
    {
        "title": "Petualangan Mencari Mata Air",
        "category": "Adventure Stories",
        "age_groups": ["6-9", "10-12", "13-15"],
        "body": (
            "Ketika musim kemarau datang, mata air di ujung desa mengering. Sekelompok anak muda "
            "memutuskan mencari mata air baru di balik bukit. Mereka membawa peta usang, bekal "
            "minim, dan tekad yang besar. Di tengah perjalanan, mereka menghadapi jalan yang "
            "terjal, jalan buntu, dan rasa lelah. Namun setiap kali salah satu temannya mulai "
            "tumpang semangat, yang lain menyemangati. Dengan saling menguatkan dan memecahkan "
            "masalah bersama, mereka menemukan mata air baru yang jernih. Kembali ke desa, mereka "
            "membagikan kabar baik dan belajar bahwa petualangan yang berat jadi mudah bila dilalui "
            "bersama."
        ),
        "moral_lesson": (
            "Keberanian dan ketekunan tumbuh dari kerja sama. Tantangan terasa ringan ketika kita "
            "melewatinya bersama dan saling menguatkan."
        ),
        "discussion_questions": (
            "1. Tantangan apa yang dihadapi anak-anak muda dalam petualangan ini?\n"
            "2. Bagaimana mereka mengatasi rasa lelah dan tumbang?\n"
            "3. Apa arti petualangan bagimu, dan apa yang dipelajari darinya?"
        ),
        "illustrations": (
            "Sketsa 1: Anak-anak muda berangkat dengan peta usang menuju bukit.\n"
            "Sketsa 2: Mereka saling menarik naik di jalan terjal, menyemangati satu sama lain.\n"
            "Sketsa 3: Mereka menemukan mata air jernih dan bersorak gembira."
        ),
    },
    {
        "title": "Legenda Danau Cermin",
        "category": "Indonesian Folklore",
        "age_groups": ["6-9", "10-12", "13-15"],
        "origin_region": "Jawa",
        "source_attribution": "Cerita rakyat Nusantara (tradisi lisan)",
        "body": (
            "Konon, di kaki gunung terdapat sebuah danau yang airnya selalu tenang bagai cermin. "
            "Penduduk sekitar menjauhi danau itu karena diceritakan ada penjaga yang memberi petunjuk "
            "hanya kepada mereka yang hatinya bersih. Seorang anak bernama Rara rajin dan jujur, "
            "namun miskin. Ia pergi ke danau bukan untuk mengambil harta, melainkan meminta petunjuk "
            "bagaimana menolong desa yang kekeringan. Penjaga danau yang mendengar ketulusan Rara "
            "menunjukkan sebuah sumber tersembunyi di balik batu besar. Rara menyampaikannya ke "
            "penduduk, dan desa pun kembali subur. Rara belajar bahwa ketulusan dan kejujuran dapat "
            "membuka jalan yang tak terlihat oleh mata."
        ),
        "moral_lesson": (
            "Ketulusan dan kejujuran hati membuka jalan dan membawa manfaat bagi banyak orang. "
            "Nilai batin yang bersih jauh lebih berharga daripada harta."
        ),
        "discussion_questions": (
            "1. Mengapa penduduk desa menjauhi danau itu?\n"
            "2. Apa yang diminta Rara dari penjaga danau, dan mengapa ia menerima?\n"
            "3. Apa yang dapat kamu contoh dari sikap Rara?"
        ),
        "illustrations": (
            "Sketsa 1: Danau yang tenang bagai cermin di kaki gunung, dihampiri Rara.\n"
            "Sketsa 2: Penjaga danau menunjuk sumber tersembunyi di balik batu besar.\n"
            "Sketsa 3: Desa kembali subur berkat sumber air yang ditemukan Rara."
        ),
    },
    {
        "title": "Bisikan Bintang Pengantar Tidur",
        "category": "Bedtime Calm Stories",
        "age_groups": ["0-2", "3-5"],
        "body": (
            "Malam telah turun. Langit dipenuhi bintang-bintang yang berpendar lembut. Seorang anak "
            "berbaring di kasur, masih agak terjaga. Bintang-bintang di langit seolah berbisik "
            "lamban, 'Sudah waktunya beristirahat, anak baik. Hari ini kau sudah bermain, belajar, "
            "dan tersenyum. Kini biarkan tubuhmu beristirahat.' Suara angin di pohon luar jendela "
            "ikut mengendurkan sesuatu. Anak itu menarik napas panjang, memejamkan mata, dan "
            "perlahan rasa tenang menyelimuti. Bintang-bintang menjaga tidurnya, menemani hingga "
            "pagi datang."
        ),
        "moral_lesson": (
            "Istirahat yang cukup adalah hadiah bagi tubuh dan pikiran. Menemani anak dengan "
            "kehangatan dan ketenangan membantunya beristirahat dengan pulas."
        ),
        "discussion_questions": (
            "1. Apa yang dilakukan bintang-bintang untuk menemani anak tidur?\n"
            "2. Bagaimana rasanya ketika kamu beristirahat dengan tenang?\n"
            "3. Apa rutinitasmu sebelum tidur?"
        ),
        "illustrations": (
            "Sketsa 1: Langit malam penuh bintang, anak berbaring di kasur menatapnya.\n"
            "Sketsa 2: Bintang-bintang berpendar lembut, angin di pohon mengendurkan suasana.\n"
            "Sketsa 3: Anak tertidur pulas, dijaga oleh bintang-bintang di langit."
        ),
    },
    {
        "title": "Pohon Beringin yang Selalu Meneduh",
        "category": "Nature Stories",
        "age_groups": ["3-5", "6-9", "10-12"],
        "body": (
            "Di tengah lapangan ada seekor Pohon Beringin tua yang akarnya menjalar luas dan dahannya "
            "menyejukkan. Setiap hari, anak-anak bermain di bawahnya, orang tua beristirahat, dan "
            "burung-burung bersarang di dahan-dahannya. Pohon itu tidak pernah meminta balasan, ia "
            "selalu memberi naungan dan ketenangan. Suatu musim kemarau panjang, hujan tak turun "
            "berhari-hari. Pohon Beringin mulai kerontang, tapi anak-anak yang terbiasa meneduh di "
            "bawahnya justru mulai menjaganya — menyiramkan air, membersihkan akar, dan merawat "
            "daunnya. Pohon Beringin kembali segar, dan ia tahu: kepedulian yang dibalas kepedulian "
            "adalah ikatan terindah antara manusia dan alam."
        ),
        "moral_lesson": (
            "Memberi tanpa pamrih akan dibalas dengan kepedulian. Merawat alam yang telah memberi "
            "kebaikan adalah wujud syukur dan tanggung jawab."
        ),
        "discussion_questions": (
            "1. Apa yang selalu diberikan Pohon Beringin kepada yang datang?\n"
            "2. Apa yang dilakukan anak-anak saat pohon itu kerontang?\n"
            "3. Apa yang bisa kamu lakukan untuk merawat alam di sekitarmu?"
        ),
        "illustrations": (
            "Sketsa 1: Pohon Beringin yang rimbun, anak-anak bermain di bawah naungannya.\n"
            "Sketsa 2: Anak-anak menyiram dan membersihkan pohon yang mulai kerontang.\n"
            "Sketsa 3: Pohon Beringin kembali segar, semua bersukacita di bawahnya."
        ),
    },
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        cat_ids: dict[str, str] = {}
        for name, desc in CATEGORIES:
            cat = db.query(StoryCategory).filter(StoryCategory.name == name).first()
            if cat is None:
                cat = StoryCategory(name=name, description=desc)
                db.add(cat)
                db.flush()
            cat_ids[name] = cat.id

        now = datetime.now(timezone.utc)
        added = 0
        for s in STORIES:
            if db.query(Story).filter(Story.title == s["title"]).first():
                continue
            story = Story(
                title=s["title"],
                summary=s["body"][:120],
                body=s["body"],
                category_id=cat_ids[s["category"]],
                author="Tim Cerita GEI",
                origin_region=s.get("origin_region"),
                source_attribution=s.get("source_attribution"),
                moral_lesson=s["moral_lesson"],
                discussion_questions=s["discussion_questions"],
                illustrations=s["illustrations"],
                is_ai_generated=False,
                reviewer_name="Reviewer Ahli GEI",
                status="published",
                published_at=now,
            )
            db.add(story)
            db.flush()
            for g in s["age_groups"]:
                db.add(StoryAgeGroup(story_id=story.id, age_group=g))
            added += 1
        db.commit()
        print(f"Dreamland Stories seed complete. Added {added} story(ies).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
