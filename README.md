# Generasi Emas Indonesia (GEI)

Implementasi perangkat lunak dari **Spesifikasi Produk dan Teknis Utama GEI v1.2** —
ekosistem pendidikan keluarga untuk orang tua/wali, pendidik, dan profesional.

Aplikasi ini mendampingi pertumbuhan anak melalui pendidikan pengasuhan, psikologi &
emosi, perkembangan anak, karakter, budaya, literasi keuangan keluarga, pembelajaran
kreatif, serta konsultasi AI berbasis *Knowledge Base* terkurasi dengan batasan
keselamatan.

## Stack (sesuai spesifikasi §17 — keputusan teknis yang dikunci)

| Komponen | Teknologi |
|---|---|
| Backend | Python **FastAPI** |
| Database | **PostgreSQL** (dev lokal: SQLite, konfigurasi via env) |
| Web | **Next.js** (React) |
| Android | **Flutter** |
| AI | Hybrid — *Knowledge Base* terkurasi + API LLM (opsional) |
| Auth | JWT (setara Supabase Auth, dapat diganti) |
| Pencarian KB | Retrieval leksikal (dapat ditingkatkan ke **pgvector**) |

Arsitektur: **modular monolith** — backend & database sebagai pusat, web dan Android
berbagi API yang sama agar aturan bisnis, keamanan, dan konten konsisten (§7.3).

## Struktur proyek

```
gei/
├── backend/          # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── main.py           # titik masuk aplikasi
│   │   ├── core/             # config, security (JWT/bcrypt), dependencies
│   │   ├── models.py         # tabel database (§8)
│   │   ├── schemas.py        # skema request/respons
│   │   ├── services/
│   │   │   ├── age.py        # mesin penyesuaian usia (§4.1)
│   │   │   ├── safety.py     # klasifikasi risiko keselamatan (§5.9)
│   │   │   └── ai.py         # pipeline konsultasi AI (§5.9)
│   │   ├── routers/          # /auth, /families, /children, /development,
│   │   │                     # /academy, /references, /consultations,
│   │   │                     # /consents, /knowledge, /admin
│   │   └── seed.py           # data awal: referensi + KB + akun demo
│   └── requirements.txt
├── web/              # Next.js (P0 UI: login, beranda, keluarga, belajar,
│                     #   perkembangan, konsultasi AI, pengaturan)
├── android/          # Flutter (P0: login, dashboard, konsultasi AI)
└── docs/
```

## Fitur yang sudah dibangun (Prioritas P0 — §6)

- **Akun orang tua/wali** — registrasi, login, JWT (tidak ada akun mandiri anak, §2.2).
- **Manajemen keluarga** — keluarga, anggota, profil anak dengan penghitungan usia
  otomatis dan kelompok usia (§4.1).
- **Parenting Academy + CMS** — artikel materi, kategori, rentang usia, alur
  *draft → review → approved → published*, reviewer, sumber (§5.1, §13).
- **Profil perkembangan & jurnal observasi** — catatan perkembangan anak (§5.3).
- **Knowledge Base** — dokumen terkurasi dengan metadata sumber (WHO/IDAI/HIMPSI/
  UNICEF) dan pencarian (§10).
- **AI Parenting Consultation** — pipeline lengkap dengan:
  -检索 referensi dari KB, jawaban bersumber,
  - **pembatasan diagnosis** (tidak mendiagnosis ADHD/autisme/depresi dll.),
  - **eskalasi keselamatan** untuk indikasi kekerasan/eksploitasi/bunuh diri/
    menyakiti diri → mengarahkan ke bantuan manusia (§5.9).
- **Keamanan & perlindungan anak** — persetujuan (*consent records*), izin akses
  guru/profesional yang dapat dicabut, hak penghapusan data, audit log, pemisahan
  data (§11).

## Menjalankan (lokal, gratis)

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
python -m app.seed            # buat tabel + data awal + akun demo
uvicorn app.main:app --reload --port 8000
```

Akun demo: **demo@gei.local** / **demo12345**

Konfigurasi via env (prefix `GEI_`), contoh `backend/.env`:

```
GEI_DATABASE_URL=sqlite:///./app/data/gei.db   # atau postgresql+psycopg://...
GEI_SECRET_KEY=ganti-ini-di-produksi
GEI_AI_API_KEY=            # kosong = mode template (tanpa LLM, tetap bersumber)
GEI_AI_API_BASE=https://api.openai.com/v1
GEI_AI_MODEL=gpt-4o-mini
```

### 2. Web (Next.js)

```bash
cd web
npm install
npm run dev                  # http://localhost:3000
```

Web men-proxy `/api/*` ke backend (port 8000) melalui `next.config.mjs`.

### 3. Android (Flutter)

```bash
cd android
flutter pub get
flutter run                  # arah ke backend (ubah GEI_API_BASE di build)
```

*(SDK Flutter tidak tersedia di lingkungan build ini; kode sumber sudah siap dan
dirancang untuk dijalankan dengan Flutter pada Windows/VS Code + perangkat Android
fisik sesuai spesifikasi §17.)*

## Verifikasi

Backend telah diuji secara end-to-end:
- login → token JWT
- profil anak → usia & kelompok usia terhitung otomatis
- konsultasi AI normal → jawaban dengan sumber terkurasi
- konsultasi diagnosis → ditolak dengan penjelasan
- konsultasi darurat (bunuh diri) → eskalasi keselamatan ke bantuan manusia
- jurnal observasi & persetujuan tersimpan

## Catatan penerapan

- **PostgreSQL**: gunakan `GEI_DATABASE_URL` saat deploy (dev memakai SQLite agar
  gratis; model SQLAlchemy portable ke Postgres).
- **pgvector**: retrieval KB saat ini leksikal/gratis; dapat ditingkatkan ke
  *vector search* dengan pgvector sesuai §7.2.
- **AI**: tanpa `GEI_AI_API_KEY`, sistem tetap menjawab dari KB dengan template
  bersumber (strategi anggaran "gratis/seminimal mungkin", §7.2).
- **Kepatuhan** (§11.3): dokumen ini implementasi teknis; penilaian kepatuhan terhadap
  UU 27/2022, PP 17/2025, dan Permenkomdigi 9/2026 tetap wajib dilakukan sebelum
  rilis publik.
