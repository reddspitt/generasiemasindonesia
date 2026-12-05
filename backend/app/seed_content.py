"""Seed the Parenting Academy with published learning articles.

Comprehensive coverage: one article per GEI pillar (§3) tagged with the
age groups it serves (§4), so the Belajar section is relevant to every
aspect and every age.

Run:  python -m app.seed_content
Idempotent — skips articles whose title already exists.
"""
from datetime import datetime, timezone

from app.db import Base, SessionLocal, engine
from app.models import ContentAgeGroup, ContentCategory, LearningContent, Reference

# Each article covers one of the 12 GEI pillars and is tagged with the age
# groups it applies to, so every age group (0-2 .. 16-18) has material.
ARTICLES = [
    {
        "title": "Dasar-Dasar Pengasuhan yang Sehat Keluarga",
        "category": "Parenting Education",
        "age_groups": ["0-2", "3-5", "6-9"],
        "body": (
            "Pengasuhan yang sehat dimulai dari memahami bahwa setiap anak unik dan perkembangannya "
            "berjalan pada temponya sendiri. Prinsip dasarnya: konsisten, hangat, dan penuh hormat. "
            "Konsistensi memberi anak rasa aman karena ia tahu apa yang dapat diharapkan dari orang "
            "tua. Kehangatan ditunjukkan lewat kehadiran, sentuhan, dan perhatian aktif — bukan "
            "hanya penyediaan kebutuhan fisik. Hormat berarti memperlakukan anak sebagai individu "
            "yang pendapat dan perasaannya didengar. Susun rutinitas harian yang dapat diandalkan "
            "(makan, tidur, bermain), karena rutinitas membantu anak merasa aman dan belajar "
            "mengelola diri. Ingat, pengasuhan bukan tentang kesempurnaan, melainkan tentang "
            "kehadiran yang konsisten dari hari ke hari."
        ),
    },
    {
        "title": "Membangun Kecerdasan Emosional dan Psikologi Anak",
        "category": "Child Psychology",
        "age_groups": ["3-5", "6-9", "10-12"],
        "body": (
            "Kecerdasan emosional anak dipupuk ketika emosinya diakui dan dibimbing, bukan ditekan. "
            "Bantu anak memberi nama perasaannya ('kamu kecewa karena...'), sehingga ia belajar "
            "mengenali emosi dari dalam. Empati dibangun lewat menghayati perasaan orang lain — "
            "mulai dari tindakan sederhana seperti memahami teman yang sedih. Kecemasan sehari-hari "
            "anak sering muncul sebagai takut akan hal baru atau perpisahan; hadirlah sebagai "
            "sumber keamanan, beri penjelasan yang realistis, dan ajarkan langkah kecil untuk "
            "menghadapinya. Rasa percaya diri tumbuh dari pengalaman berhasil mengelola diri dan "
            "dipuji atas usahanya. Konten psikologi GEI ditinjau tenaga ahli; GEI tidak memberikan "
            "diagnosis psikologis."
        ),
    },
    {
        "title": "Perkembangan Pertumbuhan Anak Berdasarkan Usia",
        "category": "Growth & Development",
        "age_groups": ["0-2", "3-5", "6-9"],
        "body": (
            "Perkembangan anak mengikuti pola umum yang bervariasi antar anak. Di usia 0-2 tahun, "
            "fokusnya pada pengenalan dunia lewat sensorik, motorik, dan ikatan dengan pengasuh. "
            "Usia 3-5 tahun, anak melesat dalam bahasa, imaginasi, dan keterampilan sosial dasar. "
            "Usia 6-9 tahun, kemandirian, logika, dan kemampuan belajar formal mulai menguat. "
            "Pantau perkembangan anak lewat observasi rutin: apakah ia mencapai kemampuan yang "
            "diharapkan di usianya, seperti berkomunikasi, bergerak, dan bersosialisasi. Catat "
            "kemampuan dan aktivitas di jurnal perkembangan. Penting: kelompok usia ini adalah "
            "pengelompokan produk, bukan diagnosis. Jika ada kekhawatiran signifikan, konsultasikan "
            "dengan dokter anak atau tenaga profesional."
        ),
    },
    {
        "title": "Mengembangkan Motorik dan Menemukan Minat Anak",
        "category": "Motor Skills & Talent",
        "age_groups": ["0-2", "3-5", "6-9"],
        "body": (
            "Motorik kasar (berjalan, melompat, berlari) dan motorik halus (menggenggam, menyusun, "
            "menggambar) berkembang lewat kesempatan bergerak dan bereksplorasi. Untuk balita, "
            "berikan ruang gerak bebas dan permainan sensorik yang aman. Untuk anak usia 3-9 tahun, "
            "aktivitas seperti menggambar, bermain balok, olahraga, dan eksperimen sederhana "
            "melatih koordinasi dan kreativitas. Minat dan bakat anak dijumpai lewat pemberian "
            "peluang beragam — seni, musik, sains, olahraga — tanpa dipaksakan ke satu arah. "
            "Sistem GEI membantu menemukan minat, bukan menetapkan label bakat permanen. Catat "
            "apa yang menarik perhatian anak dan dukung eksplorasinya secara konsisten."
        ),
    },
    {
        "title": "Membentuk Karakter, Moral, dan Etika Anak",
        "category": "Character, Moral & Ethics",
        "age_groups": ["6-9", "10-12", "13-15"],
        "body": (
            "Karakter dibentuk melalui keteladanan dan prática sehari-hari, bukan sekali nasihat. "
            "Nilai-nilai seperti kejujuran, tanggung jawab, disiplin positif, empati, dan "
            "menghargai orang lain dipelajari anak saat ia melihat orang dewasa melakukan hal itu. "
            "Saat anak berbohong atau tidak bertanggung jawab, gunakan kesempatan untuk mengajar: "
            "beri konsekuensi yang logis dan jelaskan alasannya, bukan hanya menghukum. Gotong "
            "royong dan menghargai perbedaan dibiasakan lewat kehidupan keluarga dan komunitas. "
            "Materi karakter harus sesuai usia dan konteks budaya, tanpa kekerasan atau penghinaan "
            "sebagai metode pendidikan. Konsisten antara ucapan dan tindakan orang tua adalah "
            "kunci utama."
        ),
    },
    {
        "title": "Mengenal Budaya dan Kearifan Lokal Indonesia",
        "category": "Indonesian Culture",
        "age_groups": ["6-9", "10-12", "13-15"],
        "body": (
            "Indonesia kaya akan budaya dan kearifan lokal yang patut dikenalkan pada anak. "
            "Mulai dari hal dekat: cerita rakyat, tradisi daerah, bahasa daerah, permainan "
            "tradisional, pakaian dan kesenian daerah, serta sejarah lokal. Kenalkan nilai gotong "
            "royong dan keberagaman Indonesia melalui aktivitas nyata — menghadiri acara adat, "
            "belajar lagu atau tari daerah, dan mengenal tradisi keluarga. Saat bercerita tentang "
            "cerita rakyat, jelaskan bahwa banyak cerita memiliki beberapa versi, sehingga anak "
            "belajar bahwa kebenaran tidak selalu tunggal. Setiap konten budaya perlu mencantumkan "
            "asal daerah dan sumber, serta dijelaskan bila merupakan adaptasi."
        ),
    },
    {
        "title": "Menanam Kepedulian pada Lingkungan dan Alam",
        "category": "Environment Education",
        "age_groups": ["3-5", "6-9", "10-12"],
        "body": (
            "Pendidikan lingkungan dimulai dari kebiasaan kecil di rumah. Ajarkan anak kebersihan "
            "diri dan lingkungan, pengelolaan sampah (pilah, kurangi, gunakan ulang), pengurangan "
            "plastik, serta hemat energi dan air. Menanam dan merawat tanaman memberi pengalaman "
            "langsung anak mencintai alam. Kenalkan juga hewan dan tumbuhan di sekitar rumah, "
            "serta nilai tanggung jawab sosial yang selaras dengan Pancasila. Ubah belajar menjadi "
            "tantangan keluarga: misalnya tantangan mengurangi sampah plastik selama seminggu, "
            "atau proyek kecil seperti membuat kompos. Catat kegiatan lingkungan di jurnal, dan "
            "dukung dengan aktivitas luar ruang yang menyenangkan."
        ),
    },
    {
        "title": "Kecerdasan Sosial dan Pencegahan Perundungan",
        "category": "Anti-Bullying & Social Intelligence",
        "age_groups": ["10-12", "13-15", "16-18"],
        "body": (
            "Kecerdasan sosial membantu anak membangun relasi yang sehat dan mengenali batasan. "
            "Ajarkan anak membedakan konflik biasa dengan perundungan: pengulangan, kesengajaan, "
            "dan ketidakseimbangan kuasa. Bantu anak mengenali perasaan tidak nyaman, berani "
            "mengatakan tidak, mencari teman yang mendukung, dan meminta bantuan orang dewasa yang "
            "dapat dipercaya. Di dunia digital, ingatkan anak tentang jejak digital, privasi, dan "
            "cara berinteraksi aman dengan orang lain di dunia maya. Sediakan ruang aman agar anak "
            "mau bercerita. Untuk indikasi kekerasan, eksploitasi, atau bahaya langsung, segera "
            "arahkan ke bantuan profesional atau pihak berwenang — situasi darurat bukan konsultasi "
            "biasa."
        ),
    },
    {
        "title": "Menggunakan AI sebagai Asisten Pengasuhan yang Aman",
        "category": "AI Parenting Consultation",
        "age_groups": ["6-9", "10-12", "13-15", "16-18"],
        "body": (
            "AI GEI adalah asisten edukasi keluarga berbasis pengetahuan terkurasi — ia membantu "
            "menjawab pertanyaan pengasuhan, menjelaskan perkembangan anak, dan menyarankan "
            "aktivitas sesuai usia, dengan selalu menampilkan sumber rujukan. Namun AI bukan "
            "pengganti dokter, psikolog, guru, atau tenaga profesional. AI GEI tidak mendiagnosis "
            "kondisi medis/psikologis, tidak menentukan terapi, dan tidak mengambil keputusan "
            "keuangan atas nama pengguna. Gunakan AI sebagai starting point untuk memahami topik "
            "umum, lalu libatkan tenaga profesional untuk keputusan penting. Untuk pertanyaan "
            "darurat atau berisiko tinggi, AI akan mengarahkan Anda mencari bantuan manusia yang "
            "tepat."
        ),
    },
    {
        "title": "Literasi Keuangan untuk Kesehatan Keuangan Keluarga",
        "category": "Family Financial Wellness",
        "age_groups": ["6-9", "10-12", "13-15", "16-18"],
        "body": (
            "Keuangan keluarga yang sehat dimulai dari kebiasaan kecil: mencatat pemasukan dan "
            "pengeluaran, membuat anggaran bulanan, menetapkan target tabungan, dan memahami "
            "perbedaan kebutuhan dan keinginan. Ajarkan anak literasi keuangan sejak dini melalui "
            "praktik nyata — menabung, memakai uang dengan pertimbangan, dan memahami nilai "
            "uang. Gunakan kalkulator dana darurat dan estimasi biaya pendidikan sebagai alat "
            "bantu. AI Family Financial Assistant dapat menjelaskan cara mengatur penghasilan dan "
            "mengurangi pengeluaran, namun tidak menjanjikan hasil investasi atau mengambil "
            "keputusan keuangan atas nama pengguna. Data keuangan dipisahkan dari data perkembangan "
            "anak dan tidak dikirim ke AI tanpa persetujuan pengguna."
        ),
    },
    {
        "title": "Pembelajaran Kreatif Bernuansa Montessori dan Waldorf",
        "category": "Little Genius Learning World",
        "age_groups": ["3-5", "6-9"],
        "body": (
            "Pembelajaran kreatif GEI terinspirasi dua pendekatan berbeda — Montessori dan "
            "Waldorf — dan keduanya tidak dicampur seolah-olah satu metode yang sama. Jalur "
            "Montessori-inspired menekankan kemandirian, eksplorasi, pengelompokan, pola, dan "
            "aktivitas konkret. Jalur Waldorf-inspired menekankan imajinasi, cerita, seni, "
            "musik, alam, dan permainan peran. Pilih aktivitas sesuai kelompok usia: bentuk dan "
            "warna untuk usia 2-3, pengelompokan dan pola untuk 3-4, berhitung dasar untuk 4-5, "
            "logika dan pemecahan masalah untuk 5-6 dan 7-9. Untuk anak di bawah 2 tahun, "
            "prioritaskan interaksi langsung dengan orang tua dan aktivitas nyata, bukan layar. "
            "GEI tidak mengklaim permainannya bersertifikat Montessori atau Waldorf."
        ),
    },
    {
        "title": "Cerita Edukatif untuk Kedekatan dan Imajinasi Anak",
        "category": "Dreamland Stories",
        "age_groups": ["3-5", "6-9", "10-12"],
        "body": (
            "Cerita adalah jembatan yang mempererat hubungan orang tua dan anak, sekaligus membangun "
            "bahasa, imajinasi, dan nilai kehidupan. Bacakan cerita bersama secara rutin — ini "
            "menjadi momen hangat yang anak tunggu. Pilih cerita dari kategori moral, emosi, "
            "persahabatan, keluarga, alam, cerita rakyat Indonesia, petualangan, atau pengantar "
            "tidur yang menenangkan. Setelah cerita, ajukan pertanyaan diskusi untuk memancing "
            "pemikiran anak tentang pesan moral. Cerita rakyat Indonesia memberi kesempatan "
            "mengenal kearifan lokal. Cerita yang dibuat dengan bantuan AI harus diperiksa dari "
            "sisi bahasa, keamanan, kesesuaian usia, pesan moral, dan hak cipta sebelum masuk ke "
            "perpustakaan publik."
        ),
    },
    # ---- Batch 2: deepened coverage for every age range ----
    {
        "title": "Membangun Ikatan dan Keamanan Emosi Bayi",
        "category": "Parenting Education",
        "age_groups": ["0-2"],
        "body": (
            "Ikatan antara bayi dan pengasuh adalah fondasi utama keamanan emosi. Respons yang "
            "tepat dan konsisten terhadap tangisan dan isyarat bayi membangun rasa percaya bahwa "
            "dunia ini aman. Sentuhan, suara tenang, dan kontak mata memberi bayi rasa terlindungi. "
            "Kehadiran yang hadir secara fisik dan emosional, bukan sekadar menyediakan kebutuhan "
            "fisik, membentuk dasar perkembangan emosi dan sosial anak di tahun-tahun pertama."
        ),
    },
    {
        "title": "Rutinitas Tidur dan Makan yang Mendukung Balita",
        "category": "Parenting Education",
        "age_groups": ["0-2"],
        "body": (
            "Rutinitas tidur dan makan yang teratur memberi balita rasa aman dan mendukung "
            "perkembangan otak. Susun pola yang konsisten setiap hari — waktu tidur, waktu makan, "
            "dan waktu bangun — sehingga anak tahu apa yang diharapkan. Sebelum tidur, buat "
            "rutin menenangkan seperti mandi, baca cerita singkat, atau nyanyian. Pada tahap ini, "
            "baikannya konsistensi jangka panjang lebih penting daripada kesempurnaan satu hari."
        ),
    },
    {
        "title": "Mendukung Perkembangan Bahasa Balita Sejak Dini",
        "category": "Growth & Development",
        "age_groups": ["0-2"],
        "body": (
            "Bahasa anak bermula dari suara, tatapan, dan respons sejak hari pertama. Ajak bayi "
            "berbicara melalui suara lembut, imajinasi, dan gerakan. Ulangi kata-kata yang anak "
            "coba ucapkan dan beri waktu ia merespons. Membacakan buku gambar, menyanyi, dan "
            "menceritakan aktivitas sehari-hari membangun kosakata. Setiap interaksi responsif "
            "merupakan peluang belajar bahasa yang berharga bagi balita."
        ),
    },
    {
        "title": "Menghadapi Tantrum Balita dengan Tenang dan Sabar",
        "category": "Child Psychology",
        "age_groups": ["0-2", "3-5"],
        "body": (
            "Tantrum adalah bagian normal perkembangan balita, bukan tanda anak nakal atau orang "
            "tua gagal. Balita belum memiliki kemampuan mengatur emosi yang matang, sehingga "
            "kekecewaan kecil dapat meluap. Saat tantrum: tetap tenang, pastikan keamanan fisik, "
            "beri ruang jika perlu, dan bicara dengan suara rendah. Setelah anak tenang, baru "
            "bantu ia memberi nama emosinya. Kehadiran yang tenang saat tantrum mengajar anak "
            "mengelola emosinya dengan cara yang sehat."
        ),
    },
    {
        "title": "Bermain dan Eksplorasi untuk Tumbuh Kembang Balita",
        "category": "Motor Skills & Talent",
        "age_groups": ["0-2"],
        "body": (
            "Bermain adalah cara utama balita belajar. Berikan waktu dan ruang untuk bergerak dan "
            "bereksplorasi dengan benda aman: main balok, benda dengan tekstur, dan peralatan "
            "rumah yang aman. Permainan motorik kasar (berjalan, menaiki) dan motorik halus "
            "(menggenggam, menumpuk) mendukung perkembangan fisik dan otak. Bermain bersama "
            "orang tua memberi manfaat ganda: perkembangan anak dan kedekatan hubungan."
        ),
    },
    {
        "title": "Menanamkan Disiplin Positif pada Anak Usia Dini",
        "category": "Character, Moral & Ethics",
        "age_groups": ["3-5"],
        "body": (
            "Disiplin positif berarti mengajar dan membimbing, bukan menghukum. Pada anak usia "
            "dini, jelaskan aturan dengan kata-kata sederhana dan alasan yang dapat dipahami. "
            "Berikan pilihan yang sesuai ('kamu mau mandi dulu atau memakai baju dulu?') agar anak "
            "merasa punya kendali. Konsekuensi harus logis, segera, dan konsisten. Keteladanan "
            "orang dewasa dalam mematuhi aturan sendiri adalah pengajaran paling kuat."
        ),
    },
    {
        "title": "Memupuk Kreativitas dan Imajinasi Anak",
        "category": "Little Genius Learning World",
        "age_groups": ["3-5", "6-9"],
        "body": (
            "Kreativitas tumbuh ketika anak diberi ruang untuk bereksplorasi tanpa terlalu banyak "
            "aturan baku. Berikan bahan terbuka seperti krayon, kertas, balok, dan benda rumah "
            "yang aman untuk dikokohkan. Ajak anak bercerita, bermain peran, dan membayangkan. "
            "Jangan takut anak 'berantakan' — proses bereksplorasi justru membangun pemikiran "
            "flexibel dan pemecahan masalah. Puji proses dan ide, bukan sekadar hasil akhir."
        ),
    },
    {
        "title": "Kebiasaan Sehat dan Pola Makan Anak Usia Dini",
        "category": "Growth & Development",
        "age_groups": ["3-5", "6-9"],
        "body": (
            "Kebiasaan makan sehat dibangun sejak dini lewat keteladanan dan rutinitas. Sajikan "
            "makanan bergizi seimbang, batasi makanan manis dan ultra-proses, dan hidangkan "
            "di waktu yang konsisten bersama keluarga. Ajak anak terlibat sederhana dalam "
            "menyiapkan makanan agar ia mengenal dan mau mencoba makanan baru. Jadikan makan "
            "momen positif tanpa tekanan atau paksaan — pendekatan sabar membangun kebiasaan "
            "makan yang sehat jangka panjang."
        ),
    },
    {
        "title": "Membantu Anak Mengelola Emosi dan Frustrasi",
        "category": "Child Psychology",
        "age_groups": ["6-9", "10-12"],
        "body": (
            "Anak usia sekolah mulai menghadapi frustrasi yang lebih kompleks dari soal, teman, "
            "atau hal yang tidak sesuai harapan. Bantu anak mengenali tanda-tanda emosi dalam "
            "tubuhnya dan menyebutkan apa yang dirasakan. Ajarkan langkah sederhana: tarik napas, "
            "beri jeda, dan kembali mencoba. Puji ketekunan saat anak berusaha menyelesaikan "
            "kesulitan, bukan hanya ketika berhasil. Kemampuan mengelola frustrasi adalah dasar "
            "ketahanan yang dibutuhkan sepanjang hidup."
        ),
    },
    {
        "title": "Menetapkan Batasan dan Konsekuensi yang Konsisten",
        "category": "Character, Moral & Ethics",
        "age_groups": ["6-9", "10-12"],
        "body": (
            "Batasan yang jelas dan konsisten membantu anak memahami bagaimana dunia bekerja dan "
            "memberi rasa aman. Tetapkan aturan yang dapat dipenuhi, jelaskan alasannya, dan "
            "terapkan konsekuensi yang logis serta konsisten. Konsistensi antara orang tua "
            "penting — aturan yang berubah-ubah membingungkan anak. Konsekuensi bertujuan "
            "mengajarkan, bukan mempermalukan, sehingga anak belajar tanggung jawab dan "
            "menghargai batasan."
        ),
    },
    {
        "title": "Membimbing Kebiasaan Belajar Anak Usia Sekolah",
        "category": "Growth & Development",
        "age_groups": ["6-9", "10-12"],
        "body": (
            "Kebiasaan belajar yang baik dibentuk lewat rutinitas, bukan paksaan. Siapkan tempat "
            "belajar yang tenang, tetapkan waktu belajar yang konsisten, dan bantu anak membagi "
            "pekerjaan besar menjadi langkah kecil. Ajarkan anak memeriksa pekerjaan sendiri dan "
            "bertanggung jawab atas tugasnya. Fokus pada pemahaman dan usaha, bukan sekadar "
            "nilai. Kebiasaan belajar yang terbentuk di usia sekolah menjadi fondasi keberhasilan "
            "belajar di tahap selanjutnya."
        ),
    },
    {
        "title": "Menyiapkan Anak Menghadapi Masa Remaja",
        "category": "Parenting Education",
        "age_groups": ["10-12", "13-15"],
        "body": (
            "Masa remaja membawa perubahan besar fisik, emosi, dan sosial. Mempersiapkan anak "
            "menghadapinya dimulai dari membangun komunikasi yang terbuka dan percaya sebelum "
            "masa remaja tiba. Bicarakan secara bertahap topik seperti perubahan tubuh, emosi, "
            "dan relasi sosial. Jaga agar anak merasa aman untuk bercerita tanpa takut dihukum "
            "atau disalahkan. Landasan kepercayaan yang kuat memudahkan transisi ke masa remaja."
        ),
    },
    {
        "title": "Literasi Digital dan Keamanan Bermedia Sosial",
        "category": "Anti-Bullying & Social Intelligence",
        "age_groups": ["10-12", "13-15", "16-18"],
        "body": (
            "Dunia digital adalah bagian tak terpisahkan dari kehidupan anak dan remaja. Ajarkan "
            "literasi digital: berpikir sebelum mengunggah, menjaga privasi, mengenali konten "
            "yang tidak pantas, dan waspada terhadap interaksi dengan orang asing. Bicarakan "
            "bahwa apa yang dibagikan di dunia maya meninggalkan jejak. Pastikan anak tahu "
            "cara melaporkan perundungan atau konten berbahaya, dan kapan harus meminta bantuan "
            "orang dewasa. Penggunaan yang aman dan sadar adalah bentuk kecerdasan sosial digital."
        ),
    },
    {
        "title": "Mengenal Identitas dan Membangun Harga Diri Remaja",
        "category": "Child Psychology",
        "age_groups": ["13-15", "16-18"],
        "body": (
            "Remaja sedang membangun identitas — memahami siapa diri mereka, apa yang mereka "
            "hargai, dan di mana mereka berada. Harga diri remaja yang sehat tumbuh dari "
            "pengalaman menguasai sesuatu dan diakui sebagai individu. Puji usaha dan sifat "
            "positif, bukan hanya penampilan atau hasil. Biarkan remaja mencoba, berkreasi, dan "
            "membuat pilihan dalam batas yang aman. Dukung eksplorasi diri tanpa men-dismiss "
            "perasaan atau pilihannya, agar ia tumbuh dengan harga diri yang tangguh."
        ),
    },
    {
        "title": "Komunikasi Sehat antara Orang Tua dan Remaja",
        "category": "Parenting Education",
        "age_groups": ["13-15", "16-18"],
        "body": (
            "Komunikasi dengan remaja memerlukan kesabaran dan rasa hormat. Dengarkan lebih banyak "
            "daripada berceramah, dan berusaha memahami sebelum menilai. Gunakan kalimat yang "
            "berpusat pada perasaan dan kebutuhan ('aku khawatir ketika...') daripada menuduh. "
            "Jaga kerahasiaan yang wajar agar remaja merasa aman bercerita. Komunikasi yang "
            "terbuka, meski kadang tegang, menjaga hubungan orang tua-remaja tetap kuat di tengah "
            "perubahan."
        ),
    },
    {
        "title": "Mempersiapkan Kemandirian dan Masa Depan Remaja",
        "category": "Growth & Development",
        "age_groups": ["16-18"],
        "body": (
            "Usia 16-18 tahun adalah masa transisi menuju dewasa. Persiapkan kemandirian dengan "
            "memberi tanggung jawab yang meningkat seiring usia: mengelola waktu, uang, dan "
            "keputusan sehari-hari. Ajak remaja mengeksplorasi minat, tujuan, dan rencana masa "
            "depan — pendidikan, karier, atau keterampilan. Biarkan ia membuat pilihan dan "
            "mengalami konsekuensi alami dalam batas aman. Kemandirian yang dilatih bertahap "
            "mempersiapkan remaja menghadapi kehidupan dewasa dengan percaya diri."
        ),
    },
    {
        "title": "Membantu Remaja Membuat Keputusan dan Bertanggung Jawab",
        "category": "Character, Moral & Ethics",
        "age_groups": ["16-18"],
        "body": (
            "Kemampuan membuat keputusan dan bertanggung jawab adalah keterampilan yang dilatih, "
            "bukan muncul secara tiba-tiba. Bimbing remaja melalui proses: mempertimbangkan pilihan, "
            "consekuensi, dan nilai yang dipegang. Berikan kesempatan mengambil keputusan dalam "
            "lingkup yang sesuai usia, dan biarkan ia belajar dari hasil — termasuk kesalahan — "
            "dalam batas yang aman. Tanggung jawab atas keputusan, baik hasilnya maupun tidak, "
            "membentuk karakter dan kemandirian yang kokoh."
        ),
    },
    {
        "title": "Kesehatan Mental Remaja dan Cara Mencari Bantuan",
        "category": "Child Psychology",
        "age_groups": ["13-15", "16-18"],
        "body": (
            "Kesehatan mental sama pentingnya dengan kesehatan fisik. Remaja dapat mengalami "
            "kesedihan, kecemasan, atau tekanan yang intens, dan itu adalah bagian yang perlu "
            "didengar, bukan disangkal. Kenali tanda-tanda yang perlu diperhatikan: perubahan "
            "sudah lama, menarik diri, atau hilang minat pada hal yang biasa disukai. Ajarkan "
            "remaja bahwa mencari bantuan profesional adalah langkah sehat dan proaktif. GEI tidak "
            "memberikan diagnosis — untuk penilaian dan penanganan, temui tenaga profesional "
            "yang kompeten."
        ),
    },
    {
        "title": "Persiapan Keuangan untuk Independensi Remaja",
        "category": "Family Financial Wellness",
        "age_groups": ["16-18"],
        "body": (
            "Menjelang dewasa, remaja perlu belajar mengelola keuangan sendiri. Ajarkan dasar-dasar "
            "membuat anggaran, menabung, dan memahami antara kebutuhan dan keinginan. Beri "
            "kesempatan praktis mengelola uang saku atau uang pribadi dan memantau penggunaannya. "
            "Bicarakan perencanaan biaya pendidikan, dana darurat, dan pentingnya menghindari "
            "utang yang tidak perlu. Kemampuan mengelola keuangan merupakan keterampilan "
            "kehidupan yang mendukung kemandirian remaja."
        ),
    },
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Ensure a category exists for every pillar used.
        cat_ids: dict[str, str] = {}
        for name in {a["category"] for a in ARTICLES}:
            cat = db.query(ContentCategory).filter(ContentCategory.name == name).first()
            if cat is None:
                cat = ContentCategory(name=name)
                db.add(cat)
                db.flush()
            cat_ids[name] = cat.id

        ref = db.query(Reference).filter(Reference.validation_status == "approved").first()
        now = datetime.now(timezone.utc)

        added = 0
        for a in ARTICLES:
            if db.query(LearningContent).filter(LearningContent.title == a["title"]).first():
                continue
            content = LearningContent(
                title=a["title"],
                body=a["body"],
                category_id=cat_ids[a["category"]],
                author="Tim Pendidikan GEI",
                reference_id=ref.id if ref else None,
                reviewer_name="Reviewer Ahli GEI",
                status="published",
                published_at=now,
            )
            db.add(content)
            db.flush()
            for g in a["age_groups"]:
                db.add(ContentAgeGroup(content_id=content.id, age_group=g))
            added += 1
        db.commit()
        print(f"Learning content seed complete. Added {added} article(s).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
