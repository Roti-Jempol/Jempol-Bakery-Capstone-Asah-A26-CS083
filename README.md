# Jempol Bakery — Sistem Pencatatan Penjualan, Keuangan Harian & Chatbot AI

**Capstone Asah 2026 — Tim A26-CS083**  
Platform digital terintegrasi untuk **UMKM Jempol Bakery (Samarinda)** yang mencakup panel publik, panel admin pencatatan penjualan 3 jalur, serta layanan chatbot AI berbasis Machine Learning & RAG.

---

## 1. Deskripsi Singkat Proyek

Jempol Bakery adalah UMKM roti rumahan di Samarinda yang melayani penjualan melalui tiga jalur utama: **toko/outlet/lapak**, **mobil roti keliling**, dan **online** (Instagram `@jempolbakery.smd` / WhatsApp `082323625549`). Proyek ini dibangun untuk memusatkan pencatatan transaksi harian, memantau pendapatan per jalur secara transparan, serta menyediakan kanal informasi katalog dan asisten virtual pelanggan.

### Arsitektur Monorepo

| Direktori | Layanan & Teknologi | Dokumentasi |
|---|---|---|
| `frontend/` | Aplikasi web publik & dashboard admin (**React 18**, **Vite**, **Tailwind CSS v3**, **shadcn/ui**, **Axios**) | [frontend/README.md](frontend/README.md) |
| `backend/` | REST API pencatatan penjualan, katalog, ulasan, FAQ & gateway chatbot (**Node.js**, **Express 5**, **Supabase**, **JWT**) | [backend/README.md](backend/README.md) |
| `chatbot/` | Layanan AI Chatbot Serverless Lite (~18 MB dependency) dengan **FastAPI**, **Intent Classifier Pure Python**, **Supabase pgvector RAG**, dan **Gemini REST API** | [chatbot/README.md](chatbot/README.md) |
| `.github/workflows/` | CI/CD deployment otomatis ke Vercel (`deploy-vercel.yml`) | [deploy-vercel.yml](.github/workflows/deploy-vercel.yml) |

### Fitur Utama
- **Panel Publik:** Beranda profil UMKM, katalog 33 varian roti, FAQ accordion, form ulasan pelanggan, dan widget **Chatbot AI** yang berjalan di seluruh halaman publik.
- **Panel Admin (JWT):** Pencatatan transaksi 3 jalur (`toko`, `mobil`, `online`), rekap penjualan harian & bulanan + ekspor PDF, dashboard pendapatan, pengelolaan katalog produk (CRUD + upload gambar), dan daftar ulasan masuk.
- **Chatbot AI & Guardrails:** Klasifikasi 6 intent (`tanya_produk`, `rekomendasi`, `pemesanan`, `keluhan`, `info_toko`, `di_luar_topik`), rekomendasi berbasis budget & popularitas, guardrail keamanan (penolakan data omzet/keuangan internal, perbandingan kompetitor, cek stok real-time, pesan antar, dan metode pembayaran), serta RAG berbasis `pgvector` + `gemini-3.1-flash-lite`.

---

## 2. Petunjuk Setup Environment

### Prasyarat
- **Node.js** v20+ & **npm** (untuk `backend/` dan `frontend/`)
- **Python** 3.11+ & `pip` (untuk `chatbot/`)
- Akun & project **Supabase** (PostgreSQL + ekstensi `pgvector` untuk RAG)
- *(Opsional untuk mode RAG Gemini)* **Gemini API Key** dari Google AI Studio

### Langkah 1 — Clone Repository
```powershell
git clone https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083.git
cd Jempol-Bakery-Capstone-Asah-A26-CS083
```

### Langkah 2 — Setup Database Supabase
1. Buka **Supabase Dashboard → SQL Editor**, lalu jalankan skrip skema utama dari [`backend/database/schema.sql`](backend/database/schema.sql) untuk membuat tabel `admins`, `produk`, `transaksi`, `detail_transaksi`, `ulasan`, `faq`, dan `riwayat_chat`.
2. Untuk mengaktifkan retrieval vector RAG di Supabase, pastikan ekstensi `vector` aktif beserta tabel `public.chatbot_kb_chunks` (768 dimensi) dan fungsi RPC `match_kb_chunks`. *(Jika belum disetup, layanan chatbot otomatis menggunakan fallback lokal [`chatbot/kb_vectors.json`](chatbot/kb_vectors.json).)*

### Langkah 3 — Setup Environment `chatbot/`
```powershell
cd chatbot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Isi `chatbot/.env` (lihat [`chatbot/.env.example`](chatbot/.env.example)):

| Variabel | Wajib / Default | Keterangan |
|---|---|---|
| `SERVICE_SECRET` | Wajib (`jempol-secret-dev`) | Secret header `x-service-secret`; **harus sama persis** dengan `CHATBOT_SERVICE_SECRET` di `backend/.env`. |
| `GEMINI_API_KEY` | Opsional | API key Gemini. Jika kosong, chatbot berjalan dalam mode `template-only`. |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Model generasi utama Gemini REST API. |
| `GEMINI_FALLBACK_MODEL` | `gemini-3.5-flash-lite` | Model cadangan otomatis jika model utama gagal/sibuk. |
| `GEMINI_EMBED_MODEL` | `gemini-embedding-001` | Model embedding query (output 768 dimensi via `GEMINI_EMBED_DIM=768`). |
| `SUPABASE_URL` | Opsional | URL project Supabase untuk RPC `match_kb_chunks`. |
| `SUPABASE_SERVICE_ROLE_KEY` | Opsional | Key Supabase (atau gunakan `SUPABASE_ANON_KEY`). Jika kosong, memakai `kb_vectors.json`. |
| `SUPABASE_RPC_NAME` | `match_kb_chunks` | Nama fungsi RPC pgvector di Supabase. |
| `RAG_MATCH_THRESHOLD` | `0.35` | Ambang skor kemiripan minimum untuk chunk KB. |
| `RAG_TOP_K` | `4` | Jumlah chunk teratas yang diambil per query. |
| `CONFIDENCE_THRESHOLD` | `0.5` | Ambang confidence minimal model intent sebelum fallback. |
| `RAG_TIMEOUT_MS` | `7000` | Batas timeout HTTP request RAG & Gemini (milidetik). |
| `PORT` | `7860` | Port lokal Uvicorn. |

### Langkah 4 — Setup Environment `backend/`
```powershell
cd ..\backend
npm install
Copy-Item .env.example .env
```
Isi `backend/.env` (lihat [`backend/.env.example`](backend/.env.example)):
- `PORT=5000`, `NODE_ENV=development`
- `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`
- `JWT_SECRET` (string acak rahasia) & `JWT_EXPIRES_IN=1d`
- `CHATBOT_API_URL=http://localhost:7860`
- `CHATBOT_SERVICE_SECRET` *(harus sama dengan `SERVICE_SECRET` di `chatbot/.env`)*
- `CHATBOT_TIMEOUT_MS=15000`

Buat akun admin awal (jika database baru):
```powershell
node scripts/seedAdmin.js
```
*(Kredensial default: username `admin`, password `adminJempol2026!`)*

### Langkah 5 — Setup Environment `frontend/`
```powershell
cd ..\frontend
npm install
Copy-Item .env.example .env
```
Isi `frontend/.env` (lihat [`frontend/.env.example`](frontend/.env.example)):
- `VITE_API_BASE_URL=http://localhost:5000`
- `VITE_LOOKER_EMBED_URL=` *(opsional, URL embed iframe Looker Studio)*

---

## 3. Tautan Model ML (Download & Load)

Model intent & vektor Knowledge Base sudah disertakan di folder `chatbot/` dan dapat diunduh langsung dari repository GitHub berikut:

| Artefak | Ukuran | Deskripsi | Tautan Download |
|---|---|---|---|
| `intent_model_lite.json.gz` | ~148 KB | Model produksi **v4** (`TF-IDF word(1,2) + char_wb(2,5) + LogisticRegression`, `C=10.0`, `class_weight="balanced"`, 851 data latih / 60 data uji) dalam format tabel JSON terkompresi untuk inference pure Python | [Download `intent_model_lite.json.gz`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model_lite.json.gz) |
| `model_info.json` | 270 B | Metadata model (`classes`, `threshold_default: 0.5`, `n_train: 851`, `n_test: 60`, `C: 10.0`) | [Download `model_info.json`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/model_info.json) |
| `kb_vectors.json` | ~422 KB | 53 chunk Knowledge Base (34 produk, FAQ, populer, lokasi, info toko) yang sudah di-embed dengan `gemini-embedding-001` (768 dim) sebagai cadangan lokal Supabase pgvector | [Download `kb_vectors.json`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/kb_vectors.json) |
| `intent_model.joblib` | ~567 KB | Artefak pipeline `scikit-learn` referensi (tidak dipakai di runtime serverless) | [Download `intent_model.joblib`](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model.joblib) |

*(Catatan: Detail evaluasi model, metrik CV/Test, dan hasil uji out-of-scope tersedia di [`chatbot/readme_eval_snippets.md`](chatbot/readme_eval_snippets.md).)*

### Download via Terminal
```powershell
curl -L -o chatbot/intent_model_lite.json.gz https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model_lite.json.gz
curl -L -o chatbot/model_info.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/model_info.json
curl -L -o chatbot/kb_vectors.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/kb_vectors.json
```

### Cara Load & Inference Model (Pure Python — Tanpa `scikit-learn`)
Jalankan dari folder `chatbot/`:
```python
from pathlib import Path
from services.intent import IntentClassifier

classifier = IntentClassifier(default_threshold=0.5)
classifier.load(
    Path("intent_model_lite.json.gz"),
    Path("model_info.json"),
)

intent, confidence = classifier.predict("hrg roti coklat keju brp min?")
print(intent, confidence)  # contoh output: tanya_produk 0.96...
```

*(Alternatif jika ingin memuat artefak referensi `intent_model.joblib` di lingkungan yang memiliki `joblib` dan `scikit-learn`:)*
```python
import joblib
from services.intent import preprocess

pipeline = joblib.load("intent_model.joblib")
probs = pipeline.predict_proba([preprocess("hrg roti coklat keju brp min?")])[0]
```

---

## 4. Cara Menjalankan Aplikasi

Jalankan ketiga layanan secara berurutan pada terminal terpisah:

### 1. Jalankan Layanan Chatbot AI (`port 7860`)
```powershell
cd chatbot
.\.venv\Scripts\Activate.ps1
uvicorn app:app --host 0.0.0.0 --port 7860
```
- Service root: `http://localhost:7860/`
- Dokumentasi API (Scalar): `http://localhost:7860/docs`
- Health check: `http://localhost:7860/health`

### 2. Jalankan Backend API (`port 5000`)
```powershell
cd backend
npm run dev
```
- Health check: `http://localhost:5000/api/v1/health`
- Cek koneksi ke chatbot AI: `http://localhost:5000/api/v1/chat/health`

### 3. Jalankan Frontend Web (`port 5173`)
```powershell
cd frontend
npm run dev
```
- Aplikasi web aktif di `http://localhost:5173`

### Uji Cepat Endpoint Chatbot
```bash
# Health check
curl http://localhost:7860/health

# Chat (ganti secret sesuai SERVICE_SECRET di chatbot/.env)
curl -X POST http://localhost:7860/chat \
  -H "Content-Type: application/json" \
  -H "x-service-secret: jempol-secret-dev" \
  -d '{"message": "rekomen roti yg enak buat budget 20rb dong"}'
```

### Deployment (Vercel & Docker)
- **Vercel CI/CD:** Setiap push ke branch `main` otomatis membangun dan men-deploy folder yang berubah (`frontend/`, `backend/`, `chatbot/`) melalui [`.github/workflows/deploy-vercel.yml`](.github/workflows/deploy-vercel.yml). Layanan Chatbot production juga tersedia di `https://chat.jempolbakery.biz.id/docs`.
- **Docker (`chatbot/`):**
  ```powershell
  cd chatbot
  docker build -t jempol-chatbot-api .
  docker run -p 7860:7860 --env-file .env jempol-chatbot-api
  ```
