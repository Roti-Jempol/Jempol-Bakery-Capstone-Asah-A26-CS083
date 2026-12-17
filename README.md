# Jempol Bakery AI Chatbot API (Vercel Serverless Lite)

REST API FastAPI ringan (~15–20 MB bundle) untuk chatbot pelanggan **UMKM Jempol Bakery (Samarinda)** — Capstone Asah 2026 (Tim A26-CS083).

## Fitur Utama
- **Intent Classification (Pure Python)**: Inference TF-IDF word+char + Logistic Regression langsung dari `intent_model_lite.json.gz` (~108 KB) tanpa `scikit-learn`/`numpy`/`scipy`.
- **Catalog & Guardrails**: Lookup produk dari `produk.csv` (stdlib `csv` + `difflib`), rekomendasi budget + best seller, info 5 lokasi resmi, serta guardrail stok real-time, data internal, dan kompetitor.
- **RAG (`Supabase pgvector` + `kb_vectors.json` + Gemini REST API)**: Embedding `gemini-embedding-001` (768 dim) melalui `httpx`, retrieval via RPC Supabase `match_kb_chunks` dengan fallback otomatis ke `kb_vectors.json` lokal dan template.
- **API Docs**: Scalar UI di `/docs`.

## Endpoints
- `GET /` — Info service
- `GET /health` — Status model & RAG (`model_loaded`, `rag_ready`, `rag_mode`)
- `GET /docs` — Dokumentasi interaktif (Scalar)
- `POST /predict-intent` — Prediksi intent (wajib header `x-service-secret`)
- `POST /chat` — Chatbot pelanggan (wajib header `x-service-secret`)

## Menjalankan Lokal
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app:app --host 0.0.0.0 --port 7860
```

## Deploy (Vercel Serverless)
- Root directory: `chatbot`
- Konfigurasi fungsi di `vercel.json` (`app.py`, `maxDuration: 15`).
- Set environment variables: `SERVICE_SECRET`, dan opsional `GEMINI_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` (atau `SUPABASE_ANON_KEY`).

## Tech Stack & Penjelasan

### 1. Bahasa, Backend Framework, & Server
- **Python 3.12**: Runtime utama aplikasi (digunakan pada base image `python:3.12-slim` di `Dockerfile`).
- **FastAPI (`>=0.115.0`)**: Framework REST API utama (`app.py`) yang menangani routing endpoint, middleware CORS (`CORSMiddleware`), serta validasi header keamanan `x-service-secret` menggunakan `hmac.compare_digest`.
- **Uvicorn (`>=0.32.0`)**: ASGI server berkecepatan tinggi untuk menjalankan aplikasi FastAPI secara lokal maupun di dalam container.
- **Pydantic v2 (`>=2.9.0`)**: Validasi dan normalisasi skema request/response (`schemas.py`), termasuk dukungan alias field (`message` / `text`) serta batasan panjang pesan (`1–500` karakter).
- **python-dotenv (`>=1.0.1`)**: Memuat konfigurasi environment variables dari file `.env` pada `config.py`.
- **HTTPX (`>=0.27.0`)**: HTTP client sinkron yang ringan untuk memanggil Google Gemini REST API dan Supabase REST/RPC API tanpa memerlukan SDK tambahan yang berat.
- **Scalar API Reference**: UI dokumentasi interaktif modern yang dimuat melalui CDN (`@scalar/api-reference`) pada endpoint `/docs`.

### 2. Machine Learning & NLP (Intent Classification)
- **scikit-learn `1.6.1` (Offline Training)**: Digunakan pada tahap pelatihan untuk membangun model klasifikasi intent dengan **TF-IDF** (`word` n-gram `[1, 2]` + `char_wb` n-gram `[2, 5]`) dan **Logistic Regression** (artefak mentah tersimpan di `intent_model.joblib`, konfigurasi dan evaluasi tercatat di `model_info.json` dan `readme_eval_snippets.md`).
- **Pure Python Inference (`services/intent.py`)**: Bobot model diekspor ke `intent_model_lite.json.gz` dan dieksekusi langsung menggunakan Python Standard Library (`gzip`, `json`, `math`, `re`, `collections.Counter`). Pendekatan ini menghilangkan ketergantungan terhadap `scikit-learn`, `numpy`, dan `scipy` di runtime sehingga ukuran bundle tetap kecil untuk deployment serverless.
- **6 Kelas Intent**: `tanya_produk`, `rekomendasi`, `info_toko`, `pemesanan`, `keluhan`, dan `di_luar_topik`, dengan *confidence threshold* default `0.5` serta *product-aware soft fallback*.

### 3. Generative AI & RAG (Retrieval-Augmented Generation)
- **Google Gemini REST API (`services/rag.py`)**:
  - **Embedding (`gemini-embedding-001`)**: Menghasilkan vektor embedding berdimensi `768` (dinormalisasi L2) untuk melakukan pencarian semantik pertanyaan pelanggan.
  - **LLM Generation (`gemini-3.1-flash-lite`)**: Model utama untuk merangkai jawaban natural berbahasa Indonesia yang terikat pada `SYSTEM_PROMPT` dan konteks fakta toko, dengan fallback berurutan ke `gemini-3.5-flash-lite` dan `gemini-flash-lite-latest`.
- **Supabase PostgreSQL + `pgvector`**: Vector database utama yang diakses melalui PostgREST RPC (`match_kb_chunks`) untuk mengambil chunk pengetahuan yang paling relevan.
- **Local Vector Fallback (`kb_vectors.json`)**: Berisi 53 chunk knowledge base beserta embedding 768 dimensi yang dihitung cosine similarity-nya (dot product vektor L2-normalized) di Python murni apabila Supabase tidak dikonfigurasi atau gagal diakses. Jika `GEMINI_API_KEY` tidak diset, sistem otomatis berjalan dalam mode `template-only`.

### 4. Rule Engine, Guardrails, & Manajemen Katalog
- **Python Standard Library (`services/catalog.py`)**:
  - **`re` (Regular Expression)**: Menjalankan guardrail berbasis aturan untuk memblokir pertanyaan sensitif (data keuangan/omzet internal, perbandingan kompetitor) serta menangani pertanyaan spesifik terkait stok real-time, layanan pesan antar, metode pembayaran, daftar menu lengkap, dan ekstraksi nominal budget (`jt`, `rb`/`k`, `Rp`).
  - **`difflib.SequenceMatcher`**: Pencocokan nama produk secara *fuzzy* untuk menangani typo atau variasi penulisan nama roti, dikombinasikan dengan daftar alias (`PRODUCT_ALIASES`) dan pencocokan kata kunci varian rasa.
- **Flat-File Knowledge Base (`csv` & `json`)**:
  - `produk.csv`: Katalog 33 varian produk roti (kategori, harga Rp5.000–Rp13.000, daya tahan 2 hari).
  - `populer.json`: Peringkat popularitas produk historis untuk menyusun rekomendasi best seller dan paket kombinasi hemat sesuai budget.
  - `info_toko.json`: Data resmi kontak (Instagram & WhatsApp), 5 titik lokasi/jam buka di Samarinda, kebijakan pengiriman, pembayaran QRIS, dan info produk umum.

### 5. Deployment, Containerization, & CI/CD
- **Vercel Serverless (`vercel.json`)**: Target hosting serverless dengan batas waktu eksekusi fungsi `maxDuration: 15` detik dan *eager loading* di level modul agar model siap saat *cold start*.
- **Docker (`Dockerfile`, `.dockerignore`)**: Konfigurasi container ringan berbasis `python:3.12-slim` yang berjalan sebagai non-root user (`appuser`) pada port `7860`.
- **GitHub Actions + Docker Buildx + GHCR (`.github/workflows/docker-publish.yml`)**: Pipeline CI/CD otomatis yang mem-build image Docker (`linux/amd64`) dan mengunggahnya ke GitHub Container Registry (`ghcr.io`) setiap kali ada push ke branch `main`.
