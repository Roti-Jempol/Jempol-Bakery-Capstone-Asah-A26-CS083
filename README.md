<div align="center">
  <img width="120" alt="Logo Jempol Bakery" src="frontend/public/logo-jempol.png" />

  <h1>JEMPOL BAKERY (<code>A26-CS083</code>)</h1>

  <p>
    <a href="https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083">
      <img src="https://readme-typing-svg.demolab.com?font=Plus+Jakarta+Sans&weight=600&size=18&pause=1200&color=B45309&center=true&vCenter=true&width=680&lines=Pencatatan+Penjualan+3+Jalur%3A+Toko%2C+Mobil+%26+Online;Chatbot+AI+Pure-Python+%2B+RAG+Gemini+%26+pgvector;Katalog+33+Roti%2C+Rekap+Harian+%26+Dasbor+Keuangan" alt="Typing Animation" />
    </a>
  </p>

  <p>
    <img src="https://img.shields.io/github/last-commit/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/main?style=flat-square&logo=github&label=Last%20Update" alt="Last Commit" />
    <img src="https://img.shields.io/github/repo-size/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083?style=flat-square&label=Repo%20Size" alt="Repo Size" />
    <img src="https://img.shields.io/website?url=https%3A%2F%2Fchat.jempolbakery.biz.id%2Fhealth&style=flat-square&up_message=Online&down_message=Standby&label=Chatbot%20API" alt="Chatbot API Status" />
  </p>

  <p>
    <img src="https://img.shields.io/badge/React-Vite-61DAFB?style=flat-square&logo=react&logoColor=black" alt="React Vite" />
    <img src="https://img.shields.io/badge/Node.js-Express_5-000000?style=flat-square&logo=express&logoColor=white" alt="Node.js Express" />
    <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/FastAPI-AI_Service-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/Supabase-PostgreSQL_%2B_pgvector-3ECF8E?style=flat-square&logo=supabase&logoColor=white" alt="Supabase" />
    <img src="https://img.shields.io/badge/RAG-Gemini_API-4285F4?style=flat-square&logo=googlegemini&logoColor=white" alt="Gemini RAG" />
    <img src="https://img.shields.io/badge/Capstone-ASAH%202026%20%7C%20A26--CS083-B45309?style=flat-square" alt="Capstone ASAH 2026" />
  </p>

  <p>
    <a href="https://chat.jempolbakery.biz.id/docs"><strong>Chatbot API Docs (Live)</strong></a> ·
    <a href="frontend/README.md">Frontend README</a> ·
    <a href="backend/README.md">Backend README</a> ·
    <a href="chatbot/README.md">Chatbot AI README</a>
  </p>
</div>

---

## Daftar Isi

- [1. Deskripsi Singkat Proyek](#1-deskripsi-singkat-proyek)
- [2. Petunjuk Setup Environment](#2-petunjuk-setup-environment)
- [3. Tautan Model ML (Download & Load)](#3-tautan-model-ml-download--load)
- [4. Cara Menjalankan Aplikasi](#4-cara-menjalankan-aplikasi)
- [5. Tim Pengembang](#5-tim-pengembang)

---

## 1. Deskripsi Singkat Proyek

**Jempol Bakery** adalah UMKM roti rumahan di Samarinda yang melayani penjualan melalui tiga jalur utama: **toko/outlet/lapak**, **mobil roti keliling**, dan **online** (Instagram `@jempolbakery.smd` / WhatsApp `082323625549`). Sebelumnya pencatatan transaksi masih dilakukan secara manual sehingga pendapatan per jalur sulit dipantau, sementara pertanyaan pelanggan mengenai harga, rekomendasi, dan lokasi toko harus dibalas satu per satu oleh admin.

Proyek ini menghadirkan platform digital terpadu yang menggabungkan **aplikasi web publik**, **dasbor pencatatan penjualan admin**, serta **layanan Chatbot AI berbasis Machine Learning & RAG**.

### Fitur Utama

#### Sisi Pelanggan (Publik)
- **Beranda, Katalog & Lokasi Resmi:** Informasi profil UMKM, 33 varian roti (5 kategori, harga Rp5.000–Rp13.000), serta peta/jadwal 5 titik lokasi Jempol Bakery di Samarinda.
- **FAQ & Ulasan Pelanggan:** Daftar pertanyaan umum interaktif dan form pengiriman ulasan serta rating bintang 1–5.
- **Asisten Jempol (Chatbot AI Widget):** Widget chat melayang di seluruh halaman publik untuk tanya harga, rekomendasi sesuai budget & produk terlaris, lokasi/jam buka, cara pesan, dan pembayaran QRIS.

#### Sisi Admin & Operasional (Dashboard)
- **Pencatatan Transaksi 3 Jalur (`toko`, `mobil`, `online`):** Input transaksi harian cepat dengan kalkulasi nominal otomatis.
- **Rekap Penjualan & Dasbor Keuangan:** Rekap harian/bulanan per jalur beserta ekspor PDF, serta integrasi embed Looker Studio.
- **Manajemen Produk & Ulasan:** CRUD katalog roti (termasuk upload foto) dan daftar ulasan pelanggan masuk, dilindungi autentikasi **JWT**.

#### Keamanan, Guardrails & Keandalan AI
- **Guardrails & Privasi:** Menolak pertanyaan data omzet/keuangan internal dan perbandingan kompetitor (`holland`, `breadtalk`, `roti o`, `sari roti`, `alfamart`, `indomaret`, dll.), serta menangani cek stok real-time, pesan antar, dan pembayaran.
- ***Graceful Fallback* Berlapis:** Jika API Gemini sibuk/lambat/kuota habis (`gemini-3.1-flash-lite` → `gemini-3.5-flash-lite` → `gemini-flash-lite-latest`), chatbot otomatis turun ke jawaban **template katalog** dengan tetap mengembalikan `200 OK` dan penanda `source`.

### Arsitektur Sistem

```mermaid
flowchart LR
    U[Pelanggan / Admin] --> FE["Frontend<br/>React 18 + Vite (:5173)"]
    FE -->|REST API / JWT| BE["Backend Utama<br/>Express 5 (:5000)"]
    BE -->|SQL / Auth / Storage| DB[("Supabase PostgreSQL<br/>Produk, Transaksi, FAQ, Riwayat")]
    BE -->|x-service-secret| AI

    subgraph AI ["Chatbot AI — FastAPI Serverless Lite (:7860)"]
        V["Validasi 1–500 karakter"] --> G["Rule Guardrails<br/>internal, kompetitor, stok,<br/>delivery, bayar, menu"]
        G -->|lolos| M["Intent Classifier v4<br/>TF-IDF + LogReg (Pure Python)"]
        M --> R{Router}
        R --> K["Katalog & Rekomendasi Budget"]
        R --> RAG["RAG<br/>gemini-embedding-001 + pgvector + Gemini"]
        R --> S["Balasan Statis / Soft-Fallback"]
    end
```

### Tech Stack

| Layer | Teknologi | Keterangan |
|---|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS v3, shadcn/ui, Axios | Antarmuka publik, widget chatbot, dan dasbor admin |
| **Backend Utama** | Node.js, Express 5, `@supabase/supabase-js`, `jsonwebtoken`, `bcryptjs`, `multer` | REST API `/api/v1`, auth JWT, upload foto produk, dan gateway chatbot |
| **Chatbot AI** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2, `httpx` | Klasifikasi intent pure Python (~18 MB bundle), guardrails, dan REST RAG |
| **ML & Generative AI** | TF-IDF + Logistic Regression (offline via `scikit-learn`), `gemini-embedding-001`, `gemini-3.1-flash-lite` | Klasifikasi 6 intent + retrieval 768-dim & generasi jawaban natural |
| **Database & Vector** | Supabase PostgreSQL + `pgvector` (cadangan lokal `kb_vectors.json`) | Penyimpanan data transaksi/katalog dan pencarian vektor `match_kb_chunks` |
| **Deployment & CI/CD** | Vercel Serverless, GitHub Actions, Docker | Auto-deploy per folder via `.github/workflows/deploy-vercel.yml` |

### Struktur Direktori

```text
Jempol-Bakery-Capstone-Asah-A26-CS083/
├── .github/workflows/
│   └── deploy-vercel.yml          # CI/CD auto-deploy frontend, backend, chatbot ke Vercel
├── frontend/                      # Aplikasi Web React + Vite (port 5173)
│   ├── public/logo-jempol.png
│   ├── src/
│   ├── .env.example
│   └── README.md                  # Repo terpisah: Roti-Jempol/jempol-bakery-frontend
├── backend/                       # Server REST API Express 5 (port 5000)
│   ├── database/schema.sql        # Skema PostgreSQL Supabase
│   ├── scripts/seedAdmin.js       # Seeder akun admin awal
│   ├── src/
│   ├── .env.example
│   └── README.md                  # Repo terpisah: Roti-Jempol/Jempol-Bakery-BE
└── chatbot/                       # Layanan Chatbot AI FastAPI Serverless Lite (port 7860)
    ├── app.py                     # Entrypoint FastAPI + Scalar /docs + guardrails
    ├── config.py                  # Konfigurasi env, model & STATIC_REPLIES
    ├── schemas.py                 # Skema validasi Pydantic (1–500 karakter)
    ├── services/                  # intent.py (pure Python), catalog.py, rag.py (httpx)
    ├── data/                      # Kartu data (README.md), dataset v3/v4, aug_data.py, retrain_v4.py
    ├── docs/                      # readme_eval_snippets.md, confusion_matrix.png, tuning_c_curve.png
    ├── notebooks/                 # Training_Chatbot_Jempol_v4.ipynb
    ├── tests/test_api.py          # Suite pengujian API & 10 pertanyaan out-of-scope
    ├── intent_model_lite.json.gz  # Model produksi v4 (~148 KB)
    ├── kb_vectors.json            # 53 vektor embedding 768-dim (fallback lokal pgvector)
    ├── produk.csv                 # Katalog 33 varian roti
    ├── populer.json               # Peringkat popularitas produk
    ├── info_toko.json             # 5 lokasi resmi, kontak, pembayaran, pengiriman
    ├── vercel.json                # Konfigurasi serverless & excludeFiles
    └── README.md                  # Repo terpisah: Roti-Jempol/jempol-chatbot-api
```

---

## 2. Petunjuk Setup Environment

### Prasyarat
- **Node.js** versi `20+` dan **npm** (untuk `backend/` & `frontend/`)
- **Python** versi `3.11+` dan `pip` (untuk `chatbot/`)
- Project **Supabase** (PostgreSQL + ekstensi `pgvector` untuk RAG)
- *(Opsional untuk mode RAG)* **Gemini API Key** dari Google AI Studio (jika dikosongkan, chatbot tetap berjalan pada mode `template-only`)

### 1. Clone Repository
```bash
git clone https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083.git
cd Jempol-Bakery-Capstone-Asah-A26-CS083
```

### 2. Setup Database Supabase
1. Buka **Supabase Dashboard → SQL Editor**, lalu jalankan skrip [`backend/database/schema.sql`](backend/database/schema.sql) untuk membuat tabel `admins`, `produk`, `transaksi`, `detail_transaksi`, `ulasan`, `faq`, dan `riwayat_chat`.
2. Untuk mengaktifkan pencarian vektor RAG di Supabase, aktifkan ekstensi `vector` serta buat tabel `public.chatbot_kb_chunks` (768 dimensi) dan fungsi RPC `match_kb_chunks`. *(Jika belum disiapkan, chatbot otomatis memakai cadangan lokal [`chatbot/kb_vectors.json`](chatbot/kb_vectors.json).)*

### 3. Setup Layanan Chatbot AI (`chatbot/`)

<details>
<summary><strong>Perintah Setup Windows (PowerShell)</strong></summary>

```powershell
cd chatbot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
</details>

<details>
<summary><strong>Perintah Setup Linux / macOS (Bash)</strong></summary>

```bash
cd chatbot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
</details>

Dependency pada [`chatbot/requirements.txt`](chatbot/requirements.txt) hanya 5 library ringan (`fastapi`, `uvicorn`, `pydantic`, `python-dotenv`, `httpx`; total ~18 MB).

<details>
<summary><strong>Konfigurasi <code>chatbot/.env</code> (klik untuk membuka)</strong></summary>

| Variabel | Default (`chatbot/.env.example`) | Keterangan |
|---|---|---|
| `SERVICE_SECRET` | `ganti-dengan-secret-key-bersama-dwi` | Token header `x-service-secret`; **samakan** dengan `CHATBOT_SERVICE_SECRET` di `backend/.env`. |
| `GEMINI_API_KEY` | *(opsional)* | API key Gemini. Jika kosong, chatbot berjalan dalam mode `template-only`. |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Model generasi utama Gemini REST API. |
| `GEMINI_FALLBACK_MODEL` | `gemini-3.5-flash-lite` | Model cadangan otomatis jika model utama gagal/sibuk. |
| `GEMINI_EMBED_MODEL` | `gemini-embedding-001` | Model embedding query (`GEMINI_EMBED_DIM=768`). |
| `SUPABASE_URL` | *(opsional)* | URL project Supabase untuk RPC `match_kb_chunks`. |
| `SUPABASE_SERVICE_ROLE_KEY` | *(opsional)* | Key Supabase (atau isi `SUPABASE_ANON_KEY`). Jika kosong, memakai `kb_vectors.json`. |
| `SUPABASE_RPC_NAME` | `match_kb_chunks` | Nama fungsi RPC pgvector di Supabase. |
| `RAG_MATCH_THRESHOLD` | `0.35` | Ambang skor cosine similarity minimal. |
| `RAG_TOP_K` | `4` | Jumlah potongan pengetahuan per pertanyaan. |
| `CONFIDENCE_THRESHOLD` | `0.5` | Ambang confidence model intent sebelum soft-fallback / admin fallback. |
| `RAG_TIMEOUT_MS` | `7000` | Timeout panggilan HTTP RAG & Gemini (ms). |
| `CORS_ORIGINS` | `*` | Domain yang diizinkan (pisahkan koma di production). |
| `PORT` | `7860` | Port lokal Uvicorn. |

</details>

### 4. Setup Backend API (`backend/`)
```powershell
cd backend
npm install
Copy-Item .env.example .env
```

<details>
<summary><strong>Konfigurasi <code>backend/.env</code> & Seeder Admin (klik untuk membuka)</strong></summary>

```env
PORT=5000
NODE_ENV=development

SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_public_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

JWT_SECRET=rahasia_super_aman_jempol_bakery_2026
JWT_EXPIRES_IN=1d

CHATBOT_API_URL=http://localhost:7860
CHATBOT_SERVICE_SECRET=ganti-dengan-secret-key-bersama-dwi
CHATBOT_TIMEOUT_MS=15000
```

Jalankan seeder sekali untuk membuat akun admin awal (`admin` / `adminJempol2026!`):
```powershell
node scripts/seedAdmin.js
```
</details>

### 5. Setup Frontend Web (`frontend/`)
```powershell
cd frontend
npm install
Copy-Item .env.example .env
```

<details>
<summary><strong>Konfigurasi <code>frontend/.env</code> (klik untuk membuka)</strong></summary>

```env
VITE_API_BASE_URL=http://localhost:5000
VITE_LOOKER_EMBED_URL=
```
</details>

---

## 3. Tautan Model ML (Download & Load)

Model klasifikasi intent **v4** (`TF-IDF word(1,2) + char_wb(2,5) + LogisticRegression`, `C=10.0`, `class_weight="balanced"`, **851 data latih / 60 data uji**, akurasi uji **0,983** & macro-F1 **0,983**) diekspor menjadi tabel JSON terkompresi agar inferensinya berjalan cepat dengan Python murni tanpa `scikit-learn` di Vercel Serverless.

- **Kartu Data & Skrip Reproduksi:** [`chatbot/data/README.md`](chatbot/data/README.md), [`chatbot/data/intent/aug_data.py`](chatbot/data/intent/aug_data.py), [`chatbot/data/intent/retrain_v4.py`](chatbot/data/intent/retrain_v4.py)
- **Notebook & Evaluasi Lengkap:** [`chatbot/notebooks/Training_Chatbot_Jempol_v4.ipynb`](chatbot/notebooks/Training_Chatbot_Jempol_v4.ipynb) · [`chatbot/docs/readme_eval_snippets.md`](chatbot/docs/readme_eval_snippets.md)

### Berkas Model & Tautan Download

| Berkas | Ukuran | Keterangan | Tautan Download |
|---|---|---|---|
| `intent_model_lite.json.gz` | ~148 KB | Model intent **v4** terkompresi untuk inferensi Python murni (6 kelas) | [Download `intent_model_lite.json.gz`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model_lite.json.gz) |
| `model_info.json` | 270 B | Metadata kelas intent, `threshold_default: 0.5`, dan parameter training (`n_train: 851`, `C: 10.0`) | [Download `model_info.json`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/model_info.json) |
| `kb_vectors.json` | ~422 KB | 53 potongan Knowledge Base ter-embed (`gemini-embedding-001`, 768 dim) sebagai cadangan lokal `pgvector` | [Download `kb_vectors.json`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/kb_vectors.json) |
| `intent_model.joblib` | ~567 KB | Artefak `scikit-learn` referensi (tidak digunakan saat runtime serverless) | [Download `intent_model.joblib`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model.joblib) |

### Unduh via Terminal
```bash
curl -L -o chatbot/intent_model_lite.json.gz https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model_lite.json.gz
curl -L -o chatbot/model_info.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/model_info.json
curl -L -o chatbot/kb_vectors.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/kb_vectors.json
```

### Cara Load & Prediksi Model (Pure Python)
Jalankan dari direktori `chatbot/`:
```python
from pathlib import Path
from services.intent import IntentClassifier

classifier = IntentClassifier(default_threshold=0.5)
classifier.load(
    Path("intent_model_lite.json.gz"),
    Path("model_info.json"),
)

intent, confidence = classifier.predict("hrg roti coklat keju brp min?")
print(intent, confidence)
```

<details>
<summary><strong>Alternatif load artefak referensi <code>intent_model.joblib</code> (scikit-learn)</strong></summary>

```python
import joblib
from services.intent import preprocess

pipeline = joblib.load("intent_model.joblib")
probs = pipeline.predict_proba([preprocess("hrg roti coklat keju brp min?")])[0]
```
</details>

---

## 4. Cara Menjalankan Aplikasi

Jalankan ketiga layanan secara berurutan pada terminal terpisah:

1. **Layanan Chatbot AI (`port 7860`):**
   ```powershell
   cd chatbot
   .\.venv\Scripts\Activate.ps1
   uvicorn app:app --host 0.0.0.0 --port 7860
   ```
   Buka `http://localhost:7860/docs` *(production: `https://chat.jempolbakery.biz.id/docs`)* atau `http://localhost:7860/health`.

2. **Backend API (`port 5000`):**
   ```powershell
   cd backend
   npm run dev
   ```
   Verifikasi di `http://localhost:5000/api/v1/health` dan `http://localhost:5000/api/v1/chat/health`.

3. **Frontend Web (`port 5173`):**
   ```powershell
   cd frontend
   npm run dev
   ```
   Buka `http://localhost:5173` di browser.

### Uji Cepat & Automated Tests
```bash
# Health check & chat test lokal
curl http://localhost:7860/health

curl -X POST http://localhost:7860/chat \
  -H "Content-Type: application/json" \
  -H "x-service-secret: ganti-dengan-secret-key-bersama-dwi" \
  -d '{"message": "rekomen roti yg enak buat budget 20rb dong"}'
```
```powershell
# Jalankan suite tes API chatbot (endpoint, 401/422, guardrails, 10 OOS)
cd chatbot
.\.venv\Scripts\python.exe tests/test_api.py
```

### Referensi API Utama

<details>
<summary><strong>Endpoint Chatbot AI FastAPI (<code>:7860</code>) & Backend Express (<code>:5000/api/v1</code>)</strong></summary>

#### Chatbot AI (`chatbot/`)
| Method | Endpoint | Auth | Keterangan |
|---|---|---|---|
| `GET` | `/` | Publik | Info layanan & tautan `/docs`, `/health` |
| `GET` | `/health` | Publik | Status `model_loaded`, `rag_ready`, dan `rag_mode` |
| `GET` | `/docs` | Publik | Dokumentasi OpenAPI interaktif (Scalar UI) |
| `POST` | `/predict-intent` | `x-service-secret` | Prediksi intent (`{"text": "..."}`) |
| `POST` | `/chat` | `x-service-secret` | Respons chatbot lengkap (`200`, `401`, `422`, `503`) |

#### Backend Express (`backend/api/v1`)
| Method | Endpoint | Akses | Keterangan |
|---|---|---|---|
| `POST` | `/api/v1/auth/login`, `/logout`, `GET /me` | Publik / Admin | Autentikasi admin berbasis JWT |
| `GET/POST/PUT/DELETE` | `/api/v1/products` | Publik / Admin | Katalog roti & pengelolaan produk |
| `GET/POST/PUT/DELETE` | `/api/v1/transactions` | Admin | Pencatatan transaksi 3 jalur |
| `GET` | `/api/v1/recap`, `/api/v1/recap/:date` | Admin | Rekap penjualan harian & bulanan |
| `GET/POST` | `/api/v1/reviews`, `GET /api/v1/faq` | Publik / Admin | Ulasan pelanggan & FAQ |
| `POST` | `/api/v1/chat`, `GET /health`, `GET /history` | Publik / Admin | Gateway ke layanan Python AI & log riwayat |

</details>

### Deployment Produksi
- **Vercel Monorepo CI/CD:** Setiap push ke `main` otomatis men-deploy folder yang berubah (`frontend/`, `backend/`, `chatbot/`) lewat [`.github/workflows/deploy-vercel.yml`](.github/workflows/deploy-vercel.yml).
- **Docker (`chatbot/`):**
  ```powershell
  cd chatbot
  docker build -t jempol-chatbot-api .
  docker run -p 7860:7860 --env-file .env jempol-chatbot-api
  ```
- **Sinkronisasi Subtree:** Untuk menarik dari repo terpisah gunakan `--squash` (`git subtree pull --prefix=chatbot chatbot main --squash`), lalu kirim kembali dengan `git subtree push --prefix=chatbot chatbot main` (berlaku untuk remote `fe`, `be`, dan `chatbot`).

---

## 5. Tim Pengembang

Dikembangkan oleh **Tim Capstone A26-CS083** pada program **Studi Independen Asah 2026 (Dicoding Indonesia)** bekerja sama dengan **UMKM Jempol Bakery (Samarinda)**:

| ID | Nama | Learning Path | GitHub |
|---|---|---|---|
| `FS269B6X0038` | Adella Putri | AI Full-Stack Developer | [@adelladells](https://github.com/adelladells) |
| `FS269B6Y0484` | Dwi Pebriyanto Pradana | AI Full-Stack Developer | [@Wipebri](https://github.com/Wipebri) |
| `DS269B6X0833` | Jen Agresia Misti | Data Science Specialist | [@JenAM06](https://github.com/JenAM06) |
| `DS269b6X1651` | Shafa Rizqi Nur Wahidah | Data Science Specialist | [@shafariz](https://github.com/shafariz) |
| `AE269B6Y0082` | Ahmad Dani | Next-Gen AI Engineer | [@ahmddanii](https://github.com/ahmddanii) |
| `AE269b6X0155` | Alvionej Resna Lawrend Pandiangan | Next-Gen AI Engineer | [@nerolaeno](https://github.com/nerolaeno) |
