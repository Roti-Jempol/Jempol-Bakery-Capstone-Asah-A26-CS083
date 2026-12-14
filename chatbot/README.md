# Jempol Bakery AI Chatbot API (Vercel Serverless Lite)

Layanan REST API FastAPI ringan (~18 MB dependencies) untuk chatbot pelanggan **UMKM Jempol Bakery (Samarinda)** — bagian dari proyek **Capstone Asah 2026 (Tim A26-CS083)**.

---

## 1. Deskripsi Singkat Proyek

Layanan ini menangani pemahaman pertanyaan pelanggan toko roti Jempol Bakery secara otomatis dan aman sebelum diintegrasikan ke backend Express dan widget frontend:
- **Intent Classification (Pure Python):** Inference model **TF-IDF (`word` 1–2 + `char_wb` 2–5) + Logistic Regression** (`v4`, 851 data latih) langsung dari [`intent_model_lite.json.gz`](intent_model_lite.json.gz) (~148 KB) tanpa ketergantungan berat (`scikit-learn`, `scipy`, `numpy`, `pandas`, `faiss-cpu`).
- **Katalog & Guardrails:** Pencarian 33 produk dari [`produk.csv`](produk.csv) (stdlib `csv` + `difflib` + pencocokan kata rasa/varian), rekomendasi berbasis budget & popularitas ([`populer.json`](populer.json)), informasi 5 lokasi resmi ([`info_toko.json`](info_toko.json)), soft-fallback berbasis produk, serta guardrail aturan untuk data internal/omzet, perbandingan kompetitor, stok real-time, layanan pengiriman/delivery, dan metode pembayaran.
- **RAG (`Supabase pgvector` + `kb_vectors.json` + Gemini REST API):** Embedding query menggunakan `gemini-embedding-001` (768 dim) via `httpx`, retrieval ke Supabase RPC `match_kb_chunks` dengan fallback otomatis ke [`kb_vectors.json`](kb_vectors.json) lokal, serta generasi jawaban oleh `gemini-3.1-flash-lite` (fallback ke `gemini-3.5-flash-lite` dan template statis).
- **API Docs:** Dokumentasi interaktif Scalar UI pada endpoint `GET /docs`.

---

## 2. Petunjuk Setup Environment

### Prasyarat
- **Python** 3.11+ dan `pip`
- *(Opsional untuk mode RAG)* **Gemini API Key** dan project **Supabase** dengan tabel `public.chatbot_kb_chunks` + RPC `match_kb_chunks`

### Langkah Setup
```powershell
git clone https://github.com/Roti-Jempol/jempol-chatbot-api.git
cd jempol-chatbot-api

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Dependency pada [`requirements.txt`](requirements.txt) hanya terdiri dari 5 library ringan:
`fastapi`, `uvicorn`, `pydantic`, `python-dotenv`, `httpx`.

### Konfigurasi `.env`

| Variabel | Default | Keterangan |
|---|---|---|
| `SERVICE_SECRET` | `jempol-secret-dev` | Token wajib pada header `x-service-secret` untuk `/predict-intent` dan `/chat`. |
| `GEMINI_API_KEY` | *(kosong)* | API key Gemini. Jika kosong, layanan tetap berjalan pada mode `template-only`. |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Model utama untuk generasi jawaban RAG. |
| `GEMINI_FALLBACK_MODEL` | `gemini-3.5-flash-lite` | Model cadangan otomatis jika model utama gagal. |
| `GEMINI_EMBED_MODEL` | `gemini-embedding-001` | Model embedding query. |
| `GEMINI_EMBED_DIM` | `768` | Dimensi vektor embedding query (L2-normalized). |
| `SUPABASE_URL` | *(kosong)* | URL project Supabase untuk RPC pgvector. |
| `SUPABASE_SERVICE_ROLE_KEY` | *(kosong)* | Key Supabase (atau isi `SUPABASE_ANON_KEY`). Jika kosong, memakai `kb_vectors.json` lokal. |
| `SUPABASE_RPC_NAME` | `match_kb_chunks` | Nama fungsi RPC Supabase untuk pencarian vektor. |
| `RAG_MATCH_THRESHOLD` | `0.35` | Ambang skor cosine similarity minimal. |
| `RAG_TOP_K` | `4` | Jumlah dokumen referensi KB yang diambil per pertanyaan. |
| `CONFIDENCE_THRESHOLD` | `0.5` | Ambang confidence minimal sebelum masuk ke soft-fallback / fallback admin. |
| `RAG_TIMEOUT_MS` | `7000` | Timeout HTTP client RAG & Gemini (milidetik). |
| `PORT` | `7860` | Port server lokal Uvicorn. |

---

## 3. Tautan Model ML (Download & Load)

Seluruh berkas model sudah tersedia di repository dan dapat diunduh langsung:

| Berkas | Ukuran | Keterangan | Tautan Download |
|---|---|---|---|
| `intent_model_lite.json.gz` | ~148 KB | Model intent v4 (`B: TF-IDF kata+char + LogReg`, `n_train=851`, `n_test=60`, `C=10.0`, 6 kelas) untuk inference pure Python | [Repo Chatbot](https://github.com/Roti-Jempol/jempol-chatbot-api/raw/main/intent_model_lite.json.gz) · [Monorepo](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model_lite.json.gz) |
| `model_info.json` | 270 B | Metadata kelas intent, threshold default (`0.5`), dan parameter training | [Repo Chatbot](https://github.com/Roti-Jempol/jempol-chatbot-api/raw/main/model_info.json) · [Monorepo](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/model_info.json) |
| `kb_vectors.json` | ~422 KB | 53 chunk Knowledge Base ter-embed (`gemini-embedding-001`, 768 dim) sebagai fallback lokal Supabase pgvector | [Repo Chatbot](https://github.com/Roti-Jempol/jempol-chatbot-api/raw/main/kb_vectors.json) · [Monorepo](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/kb_vectors.json) |
| `intent_model.joblib` | ~567 KB | Artefak `scikit-learn` referensi (tidak digunakan di runtime serverless) | [Repo Chatbot](https://github.com/Roti-Jempol/jempol-chatbot-api/raw/main/intent_model.joblib) · [Monorepo](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model.joblib) |

*(Lihat hasil evaluasi lengkap dan uji out-of-scope di [`readme_eval_snippets.md`](readme_eval_snippets.md).)*

### Download via Terminal
```powershell
curl -L -o intent_model_lite.json.gz https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model_lite.json.gz
curl -L -o model_info.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/model_info.json
curl -L -o kb_vectors.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/kb_vectors.json
```

### Cara Load & Prediksi Model (Pure Python)
```python
from pathlib import Path
from services.intent import IntentClassifier

classifier = IntentClassifier(default_threshold=0.5)
classifier.load(Path("intent_model_lite.json.gz"), Path("model_info.json"))

intent, confidence = classifier.predict("rekomen roti yg enak buat budget 20rb dong")
print(intent, confidence)
```

---

## 4. Cara Menjalankan Aplikasi

### Menjalankan Secara Lokal
Pastikan virtual environment aktif dan berkas `.env` sudah dikonfigurasi, lalu jalankan:
```powershell
uvicorn app:app --host 0.0.0.0 --port 7860
```
Atau jalankan langsung melalui entrypoint Python:
```powershell
python app.py
```

### Daftar Endpoint
| Method | Path | Auth | Keterangan |
|---|---|---|---|
| `GET` | `/` | Publik | Info service serta tautan `/docs` dan `/health` |
| `GET` | `/health` | Publik | Status model & RAG (`status`, `model_loaded`, `rag_ready`, `rag_mode`) |
| `GET` | `/docs` | Publik | Dokumentasi interaktif Scalar UI |
| `POST` | `/predict-intent` | Header `x-service-secret` | Prediksi intent (`{"text": "..."}`) → `{"intent", "confidence"}` |
| `POST` | `/chat` | Header `x-service-secret` | Layanan chatbot lengkap (`{"message": "..."}` / alias `"text"`) |

### Contoh Pengujian
```bash
# Cek status service
curl http://localhost:7860/health

# Uji endpoint /chat
curl -X POST http://localhost:7860/chat \
  -H "Content-Type: application/json" \
  -H "x-service-secret: jempol-secret-dev" \
  -d '{"message": "hrg roti coklat keju brp min?"}'
```

### Menjalankan dengan Docker
```powershell
docker build -t jempol-chatbot-api .
docker run -p 7860:7860 --env-file .env jempol-chatbot-api
```

### Deploy ke Vercel Serverless
- Atur **Root Directory** ke `chatbot` (atau root repo jika menggunakan repo `jempol-chatbot-api`).
- Konfigurasi fungsi serverless didefinisikan pada [`vercel.json`](vercel.json) (`app.py`, `maxDuration: 15`).
- Set Environment Variables di Vercel (`SERVICE_SECRET`, dan opsional `GEMINI_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`).
- Dokumentasi production aktif tersedia di `https://chat.jempolbakery.biz.id/docs`.
