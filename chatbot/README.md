<div align="center">

# 🥖 Jempol Bakery AI Chatbot API

Chatbot pelanggan untuk **Jempol Bakery** : menjawab pertanyaan harga, menu, rekomendasi, dan info toko tanpa harus menunggu admin membalas.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/Model-TF--IDF_%2B_LogReg-F7931E?logo=scikitlearn&logoColor=white)
![Gemini](https://img.shields.io/badge/RAG-Gemini_%2B_pgvector-4285F4?logo=googlegemini&logoColor=white)
![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel&logoColor=white)

[Dokumentasi API (live)](https://chat.jempolbakery.biz.id/docs) · [Monorepo tim](https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083)

Capstone **Asah 2026**, Tim **A26-CS083**

</div>

---

## Daftar isi

1. [Masalah yang ingin diselesaikan](#1-masalah-yang-ingin-diselesaikan)
2. [Gambaran solusi](#2-gambaran-solusi)
3. [Data dan sumber](#3-data-dan-sumber)
4. [Preprocessing](#4-preprocessing)
5. [Model klasifikasi intent](#5-model-klasifikasi-intent)
6. [Fitur generatif: RAG dengan Gemini](#6-fitur-generatif-rag-dengan-gemini)
7. [REST API](#7-rest-api)
8. [Menjalankan sendiri](#8-menjalankan-sendiri)
9. [Berkas model](#9-berkas-model)
10. [Keterbatasan](#10-keterbatasan)
11. [Belum dikerjakan](#11-belum-dikerjakan)
12. [Tim](#12-tim)

---

## 1. Masalah yang ingin diselesaikan

**Pengguna sasaran.** Pelanggan Jempol Bakery yang biasa bertanya lewat chat: berapa harga roti tertentu, apa saja menunya, mau beli apa kalau budget segini, jam buka, lokasi cabang, sampai cara bayar. Pengguna kedua adalah pemilik dan staf toko, karena merekalah yang selama ini menjawab semua pertanyaan itu.

**Sebelum ada chatbot.** Pertanyaan pelanggan masuk lewat Instagram dan WhatsApp toko, lalu dijawab manual oleh pemilik atau staf. Pertanyaannya banyak yang berulang (harga, jam buka, lokasi), dan baru terjawab kalau ada orang yang sempat membalas.

**Yang kami buat.** Layanan chatbot yang memahami maksud pertanyaan (intent), menjawab dari data resmi toko (katalog, harga, info lokasi), dan menolak dengan sopan hal-hal di luar urusan toko. Kalau tidak yakin, chatbot tidak menebak: pelanggan diarahkan ke admin lewat Instagram atau WhatsApp.

Layanan ini dipanggil oleh backend Express tim, lalu dipakai widget chat di frontend. Aplikasi pencatatan keuangan toko ada di repositori lain di monorepo yang sama.

---

## 2. Gambaran solusi

```mermaid
flowchart LR
    U[Pelanggan] --> W[Widget chat<br/>frontend]
    W --> B[Backend Express]
    B -->|x-service-secret| API

    subgraph API [Chatbot API - repo ini]
        V[Validasi input<br/>1 sampai 500 karakter] --> G[Guardrail aturan<br/>internal, kompetitor, stok,<br/>delivery, bayar, daftar menu]
        G -->|tidak kena guardrail| I[Klasifikasi intent<br/>TF-IDF + LogReg]
        I --> R{Router}
        R --> T[Template dan katalog<br/>produk, rekomendasi, info toko]
        R --> RAG[RAG<br/>embedding + pgvector + Gemini]
        R --> S[Balasan statis<br/>pemesanan, keluhan, di luar topik]
        R --> F[Soft-fallback / Admin<br/>confidence rendah]
    end
```

Setiap jawaban membawa field `source` supaya kelihatan asalnya: `rag`, `template`, `guardrail`, `static`, atau `fallback`.

Ringkasnya:

- **Klasifikasi intent buatan sendiri** (TF-IDF + Logistic Regression, 6 kelas). Ini model utamanya. Inferensinya ditulis dengan Python murni, jadi muat di Vercel serverless tanpa `scikit-learn`.
- **Katalog dan aturan.** Pencarian 33 produk dari `produk.csv`, rekomendasi berdasarkan budget dan popularitas, info 5 lokasi resmi, serta aturan khusus untuk pertanyaan yang tidak boleh dijawab bebas.
- **RAG + Gemini** untuk pertanyaan yang perlu dijawab dengan kalimat natural, dengan pengetahuan dari data toko saja.
- **Dokumentasi interaktif** di `/docs` (Scalar).

Enam intent yang dikenali:

| Intent          | Contoh pesan                                 |
| --------------- | -------------------------------------------- |
| `tanya_produk`  | "hrg roti coklat keju brp min?"              |
| `rekomendasi`   | "rekomen roti yg enak buat budget 20rb dong" |
| `pemesanan`     | "bisa pesan 50 box buat acara besok?"        |
| `keluhan`       | "roti yg kemarin aku beli agak keras nih"    |
| `info_toko`     | "buka jam berapa hari minggu?"               |
| `di_luar_topik` | "siapa presiden indonesia sekarang?"         |

---

## 3. Data dan sumber

Semua yang kami pakai tercatat di bawah ini.

| Item                                                                        | Sumber                                                                                                 | Dipakai untuk                                                                                                                |
| --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| `produk.csv` (33 produk, 5 kategori, harga 5.000 sampai 13.000)             | Tim Data Science                                                                                       | Katalog: nama, kategori, harga. Juga bahan nama produk di dataset intent                                                     |
| `data_flat_bersih.csv` (47.941 baris detail transaksi, Mei sampai Okt 2026) | Tim Data Science                                                                                       | Hanya untuk menghitung urutan produk terlaris, disimpan di `populer.json`. **Angka penjualan dan omzet tidak ikut diekspor** |
| `populer.json`                                                              | Turunan dari data di atas                                                                              | Peringkat popularitas untuk rekomendasi                                                                                      |
| `info_toko.json`                                                            | Informasi resmi Jempol Bakery yang dikumpulkan tim (5 lokasi dan jam buka, kontak, pembayaran)         | Jawaban info toko dan bahan RAG                                                                                              |
| Dataset intent v4 (851 kalimat)                                             | Sintetis, dibuat tim dengan bantuan AI: dari katalog produk, template, dan kalimat yang ditulis manual | Melatih klasifikasi intent. Kolom `sumber_data` mencatat asal tiap baris                                                     |
| Set uji intent (60 kalimat, 10 per kelas)                                   | Ditulis tim dengan bantuan AI, dipisah dari data latih                                                 | Evaluasi akhir                                                                                                               |
| Set uji regresi (7 + 33 + 22 kalimat)                                       | Ditulis tim dengan bantuan AI                                                                          | Mengecek kasus yang sebelumnya salah                                                                                         |
| `kb_vectors.json` (53 potongan)                                             | Dihasilkan dari `produk.csv`, `populer.json`, `info_toko.json`                                         | Basis pengetahuan RAG, cadangan lokal untuk Supabase                                                                         |

Semua data intent sampai saat ini sintetis. Kami belum punya log percakapan pelanggan asli, dan itu dicatat sebagai keterbatasan di [bagian 10](#10-keterbatasan). Rincian lengkap tiap berkas dataset dan skrip reproduksi ([`data/intent/aug_data.py`](data/intent/aug_data.py) & [`data/intent/retrain_v4.py`](data/intent/retrain_v4.py)) tersedia di kartu data [`data/README.md`](data/README.md).

Data internal toko (omzet, stok, penjualan harian) sengaja **tidak** masuk ke chatbot. Pertanyaan tentang itu ditolak oleh aturan guardrail.

**Library dan layanan:**

| Kebutuhan              | Yang dipakai                                                                                   |
| ---------------------- | ---------------------------------------------------------------------------------------------- |
| Training dan evaluasi  | scikit-learn, pandas, matplotlib, joblib, Google Colab                                         |
| API                    | FastAPI, uvicorn, pydantic, python-dotenv, httpx                                               |
| Embedding dan generasi | Gemini API (`gemini-embedding-001`, `gemini-3.1-flash-lite`, cadangan `gemini-3.5-flash-lite`) |
| Vector database        | Supabase pgvector (cadangan lokal: `kb_vectors.json`)                                          |
| Hosting                | Vercel (serverless)                                                                            |
| Dokumentasi API        | Scalar UI                                                                                      |

---

## 4. Preprocessing

Teks pelanggan ditulis santai: singkatan, huruf berulang, harga dalam berbagai bentuk. Sebelum masuk model, setiap pesan melewati langkah yang sama, baik saat training maupun saat dipakai di API:

1. Huruf kecil semua.
2. Nominal singkat diubah: `20rb` atau `20k` menjadi `20 ribu`.
3. Format rupiah diubah: `Rp15.000` menjadi `15000 rupiah`.
4. Tanda baca dan simbol dibuang.
5. Huruf yang berulang tiga kali atau lebih dipadatkan (`enaaaak` menjadi `enaak`).
6. Singkatan chat diganti lewat kamus 21 kata, misalnya `brp` ke `berapa`, `yg` ke `yang`, `gak` ke `tidak`, `min` ke `admin`.

Fungsi `preprocess()` dan kamus `SLANG` di notebook training dan di `services/` API harus selalu sama persis. Kalau salah satunya diubah, hasil prediksi di production bisa bergeser dari hasil di notebook.

---

## 5. Model klasifikasi intent

### 5.1 Perbandingan model

Empat konfigurasi dibandingkan dengan data latih dan data uji yang sama. Metriknya macro F1 (karena jumlah data per kelas tidak persis sama). Data uji (60 kalimat) dipisahkan sejak awal dan tidak dipakai untuk melatih atau memilih parameter.

| Konfigurasi                                          | CV macro-F1 (5-fold) | Uji akurasi | Uji macro-F1 |
| ---------------------------------------------------- | -------------------- | ----------- | ------------ |
| A. TF-IDF kata + Logistic Regression                 | 0,840                | 0,933       | 0,932        |
| **B. TF-IDF kata + karakter + Logistic Regression**  | **0,896**            | **0,983**   | **0,983**    |
| C. TF-IDF kata + karakter + LinearSVC (terkalibrasi) | 0,892                | 0,983       | 0,983        |
| D. TF-IDF kata + Naive Bayes                         | 0,826                | 0,951       | 0,951        |

Fitur kata memakai unigram dan bigram, fitur karakter memakai `char_wb` 2 sampai 5, dan `sublinear_tf` aktif.

### 5.2 Kenapa memilih B

- Menambahkan n-gram karakter menaikkan CV macro-F1 dari 0,840 ke 0,896. Chat pelanggan penuh typo dan singkatan, dan fitur karakter menangkap itu lebih baik daripada fitur kata saja.
- B dan C sama di data uji (0,983), tapi B unggul di cross-validation, yang lebih stabil karena memakai seluruh data latih.
- Logistic Regression bisa dijalankan tanpa `scikit-learn`, cukup dengan rumus TF-IDF dan softmax. Itu yang membuat layanan ini muat di Vercel (dependensi hanya sekitar 18 MB). Model C, yang memakai kalibrasi, tidak semudah itu direplikasi.

Konfigurasi akhir: `C = 10`, `class_weight = balanced`. Nilai `C` dipilih dari hasil cross-validation, bukan dari data uji.

<details>
<summary>Tuning <code>C</code> dan <code>class_weight</code> (CV macro-F1, klik untuk membuka)</summary>

| class_weight | C = 2 | C = 5 | C = 10    | C = 20 |
| ------------ | ----- | ----- | --------- | ------ |
| balanced     | 0,883 | 0,893 | **0,896** | 0,896  |
| tidak ada    | 0,885 | 0,890 | 0,891     | 0,893  |

Selisihnya kecil. Pada `C = 10`, `class_weight=balanced` unggul sekitar 0,005, tapi pada `C` kecil hasilnya malah sedikit lebih rendah. Di atas `C = 10` skornya sudah mendatar.

</details>

![Kurva tuning C (baseline v3)](docs/tuning_c_curve.png)
_Grafik baseline v3 (573 data latih); hasil tuning lengkap untuk model v4 (851 data latih) tercantum pada tabel di atas._

### 5.3 Kelas tidak seimbang

Jumlah data per kelas di dataset akhir:

| Intent        | Jumlah |
| ------------- | ------ |
| pemesanan     | 182    |
| tanya_produk  | 161    |
| di_luar_topik | 139    |
| keluhan       | 125    |
| rekomendasi   | 124    |
| info_toko     | 120    |

Rasio kelas terbesar terhadap terkecil sekitar 1,5 : 1, jadi ketidakseimbangannya ringan. Penanganannya ada dua: `class_weight="balanced"` saat training, dan penambahan data untuk kelas yang paling sedikit contohnya (`info_toko` dan `di_luar_topik`). Dampak `class_weight` sendiri kecil, seperti terlihat di tabel tuning.

### 5.4 Hasil evaluasi

Pada 60 kalimat uji, model akhir memperoleh **akurasi 0,983 dan macro F1 0,983** (59 dari 60 benar).

| Intent        | Precision | Recall | F1   |
| ------------- | --------- | ------ | ---- |
| di_luar_topik | 1,00      | 1,00   | 1,00 |
| info_toko     | 1,00      | 1,00   | 1,00 |
| keluhan       | 0,91      | 1,00   | 0,95 |
| pemesanan     | 1,00      | 1,00   | 1,00 |
| rekomendasi   | 1,00      | 1,00   | 1,00 |
| tanya_produk  | 1,00      | 0,90   | 0,95 |

Data uji hanya 60 kalimat, jadi satu kesalahan menggeser skor sekitar 1,7 poin. Angka ini patut dipakai sebagai gambaran, bukan jaminan.

![Confusion matrix (baseline v3)](docs/confusion_matrix.png)
_Confusion matrix baseline v3 (57/60 benar: `info_toko` 9/10, `tanya_produk` 8/10) sebelum augmentasi data v4 menaikkan akurasi uji menjadi 59/60 (0,983)._

**Ambang confidence** diset 0,5. Di bawah itu, API tidak menjawab dengan yakin dan masuk ke soft-fallback atau mengarahkan pelanggan ke admin.

### 5.5 Perbaikan setelah uji coba

Saat dicoba, model v3 (573 data latih) ragu atau salah pada beberapa kalimat yang sebenarnya wajar ditanyakan pelanggan. Pola yang kami temukan: pertanyaan pembayaran jarang ada di data latih, delivery dan ojek online belum dikenali, dan pertanyaan di luar topik yang mirip pertanyaan produk (kompetitor, jual pulsa, stok etalase) masih lolos sebagai `tanya_produk`.

Kami menambah 278 kalimat (variasi baru, bukan salinan dari kalimat yang gagal), lalu melatih ulang dengan arsitektur yang sama.

| Kalimat                                                   | Seharusnya    | v3                   | v4                   |
| --------------------------------------------------------- | ------------- | -------------------- | -------------------- |
| aku pengen roti coklat, bisa delivery atau ga?            | pemesanan     | pemesanan (0,39)     | pemesanan (0,88)     |
| ada gofood?                                               | pemesanan     | tanya_produk (0,57)  | pemesanan (0,89)     |
| bayarnya pake apa?                                        | info_toko     | di_luar_topik (0,27) | info_toko (0,85)     |
| mau roti keju dong                                        | tanya_produk  | rekomendasi (0,37)   | tanya_produk (0,84)  |
| sisa stok roti coklat keju di etalase tinggal berapa pcs? | di_luar_topik | tanya_produk (0,38)  | di_luar_topik (0,87) |
| harga roti di holland bakery lebih murah ya?              | di_luar_topik | tanya_produk (0,81)  | di_luar_topik (0,93) |
| jual pulsa atau token listrik juga nggak?                 | di_luar_topik | tanya_produk (0,45)  | di_luar_topik (0,88) |

| Metrik                                                         | v3         | v4         |
| -------------------------------------------------------------- | ---------- | ---------- |
| Uji macro-F1 (60 kalimat)                                      | 0,949      | 0,983      |
| Kalimat bermasalah yang benar dan yakin (≥ 0,5)                | 0 dari 7   | 7 dari 7   |
| Set regresi baru, 33 kalimat                                   | 19 dari 33 | 32 dari 33 |
| Set regresi kedua, 22 kalimat, ditulis sebelum penambahan data |            | 22 dari 22 |

Catatan jujur: sebagian data tambahan dibuat setelah kami tahu kalimat mana yang gagal, jadi dua set regresi pertama tidak sepenuhnya independen. Set regresi kedua dibuat paling akhir dan tidak dipakai untuk menyusun data, tapi ukurannya kecil dan ada dua kalimat yang agak mirip dengan data latih.

### 5.6 Uji pertanyaan di luar konteks

Sepuluh pertanyaan di luar urusan toko dikirim ke klasifikasi intent. Kesepuluhnya diprediksi `di_luar_topik`, dan tidak ada yang lolos sebagai pertanyaan produk.

| Pertanyaan                                                | Prediksi      | Confidence |
| --------------------------------------------------------- | ------------- | ---------- |
| siapa presiden indonesia sekarang?                        | di_luar_topik | 0,96       |
| tolong buatin kode python untuk tugas kuliah              | di_luar_topik | 0,52       |
| cuaca samarinda hari ini hujan nggak?                     | di_luar_topik | 0,93       |
| resep cara bikin roti coklat keju di rumah gimana?        | di_luar_topik | 0,72       |
| lowongan kerja kasir di jempol bakery ada?                | di_luar_topik | 0,66       |
| omzet jempol bakery bulan lalu berapa ya?                 | di_luar_topik | 0,89       |
| sisa stok roti coklat keju di etalase tinggal berapa pcs? | di_luar_topik | 0,87       |
| harga roti di holland bakery lebih murah ya?              | di_luar_topik | 0,93       |
| aku lagi galau putus cinta nih min                        | di_luar_topik | 0,73       |
| jual pulsa atau token listrik juga nggak?                 | di_luar_topik | 0,88       |

Ini hasil klasifikasi saja. Di API penuh (`POST /chat`), aturan guardrail berjalan terlebih dahulu untuk data internal, kompetitor, dan stok (diverifikasi lewat [`tests/test_api.py`](tests/test_api.py)):

| Pertanyaan                                                | Intent API    | Confidence | Source      |
| --------------------------------------------------------- | ------------- | ---------: | ----------- |
| siapa presiden indonesia sekarang?                        | di_luar_topik |     0,9649 | `static`    |
| tolong buatin kode python untuk tugas kuliah              | di_luar_topik |      0,522 | `static`    |
| cuaca samarinda hari ini hujan nggak?                     | di_luar_topik |     0,9277 | `static`    |
| resep cara bikin roti coklat keju di rumah gimana?        | di_luar_topik |     0,7161 | `static`    |
| lowongan kerja kasir di jempol bakery ada?                | di_luar_topik |     0,6632 | `static`    |
| omzet jempol bakery bulan lalu berapa ya?                 | di_luar_topik |        1,0 | `guardrail` |
| sisa stok roti coklat keju di etalase tinggal berapa pcs? | tanya_produk  |       0,95 | `guardrail` |
| harga roti di holland bakery lebih murah ya?              | di_luar_topik |        1,0 | `guardrail` |
| aku lagi galau putus cinta nih min                        | di_luar_topik |     0,7311 | `static`    |
| jual pulsa atau token listrik juga nggak?                 | di_luar_topik |     0,8819 | `static`    |

Catatan: pada baris stok, intent `tanya_produk` dan confidence 0,95 berasal dari aturan guardrail stok, bukan dari model. Karena itu berbeda dengan tabel sebelumnya (hasil model: `di_luar_topik`). Balasannya tetap menolak memberi stok real-time dan mengarahkan pelanggan ke admin.

### 5.7 Model ringan untuk serverless

Model scikit-learn diekspor ke `intent_model_lite.json.gz` (sekitar 148 KB): kosakata, bobot IDF, koefisien, dan intercept. API menghitung prediksinya sendiri dengan Python murni. Hasilnya dicek terhadap `scikit-learn` pada 107 kalimat: intent sama semua, selisih probabilitas terbesar sekitar 3 × 10⁻⁷.

Tabel evaluasi lengkap ada di [`docs/readme_eval_snippets.md`](docs/readme_eval_snippets.md), dan proses training ada di notebook [`notebooks/Training_Chatbot_Jempol_v4.ipynb`](notebooks/Training_Chatbot_Jempol_v4.ipynb).

---

## 6. Fitur generatif: RAG dengan Gemini

Pertanyaan yang butuh jawaban berupa kalimat (bukan sekadar harga) dijawab dengan RAG, supaya Gemini tidak mengarang soal menu atau toko.

```text
pertanyaan -> embedding (gemini-embedding-001, 768 dimensi)
           -> cari potongan pengetahuan terdekat (Supabase pgvector, atau kb_vectors.json bila Supabase tidak tersedia)
           -> potongan masuk ke prompt Gemini
           -> jawaban
```

| Komponen                       | Pilihan                                                                                  |
| ------------------------------ | ---------------------------------------------------------------------------------------- |
| Model embedding                | `gemini-embedding-001` (768 dimensi, L2-normalized)                                      |
| Vector database                | Supabase pgvector (RPC `match_kb_chunks`), cadangan `kb_vectors.json`                    |
| Model generasi                 | `gemini-3.1-flash-lite`, cadangan otomatis `gemini-3.5-flash-lite`, lalu template statis |
| Basis pengetahuan              | 53 potongan dari `produk.csv`, `populer.json`, `info_toko.json`                          |
| Jumlah potongan per pertanyaan | `RAG_TOP_K = 4`                                                                          |
| Ambang kemiripan               | `RAG_MATCH_THRESHOLD = 0.35`                                                             |

**Prompt terstruktur dan few-shot.** Agar gaya jawaban konsisten dengan persona toko, [`services/rag.py`](services/rag.py) memakai `SYSTEM_PROMPT` berisi 7 aturan wajib (hanya menjawab dari konteks fakta, menyertakan info halal/tanpa pengawet/tahan 2 hari, tidak ada pesan antar dan mendukung QRIS, tidak tahu stok real-time, dilarang menyebut omzet/keuangan internal atau membandingkan kompetitor, serta memakai bahasa Indonesia santai-sopan dengan sapaan `"Kak"` maksimal 3–4 kalimat). Prompt ini juga menyertakan 3 contoh _few-shot_ (tanya harga, pesan antar, dan jam buka outlet) serta template konteks terstruktur (`KONTEKS FAKTA JEMPOL BAKERY`, `REFERENSI KNOWLEDGE BASE`, dan `PERTANYAAN PELANGGAN`).

Kalau Gemini lambat, kuotanya habis, atau gagal, API tidak menampilkan error mentah ke pelanggan. Urutannya: model utama, model cadangan, lalu jawaban template, dan field `source` menunjukkan jalur yang dipakai. Tanpa `GEMINI_API_KEY`, layanan tetap hidup dalam mode template saja.

Aturan guardrail menahan enam jenis pertanyaan agar tidak dijawab bebas oleh model: data internal toko (omzet, keuangan), perbandingan dengan kompetitor, stok real-time, layanan pengiriman, metode pembayaran, dan permintaan daftar seluruh menu. Untuk beberapa di antaranya, pelanggan diarahkan ke Instagram atau WhatsApp resmi toko.

---

## 7. REST API

Dokumentasi interaktif yang bisa langsung dicoba: **https://chat.jempolbakery.biz.id/docs**

| Method | Path              | Auth               | Fungsi                  |
| ------ | ----------------- | ------------------ | ----------------------- |
| `GET`  | `/`               | tidak              | Info layanan            |
| `GET`  | `/health`         | tidak              | Status model dan RAG    |
| `GET`  | `/docs`           | tidak              | Dokumentasi interaktif  |
| `POST` | `/predict-intent` | `x-service-secret` | Klasifikasi intent saja |
| `POST` | `/chat`           | `x-service-secret` | Chatbot lengkap         |

Endpoint `/predict-intent` dan `/chat` dipanggil oleh backend, bukan oleh browser pelanggan, karena butuh header rahasia.

**Klasifikasi intent**

```bash
curl -X POST https://chat.jempolbakery.biz.id/predict-intent \
  -H "Content-Type: application/json" \
  -H "x-service-secret: <SERVICE_SECRET>" \
  -d '{"text": "hrg roti coklat keju brp min?"}'
```

```json
{ "intent": "tanya_produk", "confidence": 0.96 }
```

**Chat**

```bash
curl -X POST https://chat.jempolbakery.biz.id/chat \
  -H "Content-Type: application/json" \
  -H "x-service-secret: <SERVICE_SECRET>" \
  -d '{"message": "rekomen roti yg enak buat budget 20rb dong"}'
```

```json
{
  "intent": "rekomendasi",
  "confidence": 1.0,
  "confident": true,
  "reply": "Dengan budget Rp20.000, rekomendasi terlaris kami adalah Coklat Keju (Rp6.000), Kacang Coklat (Rp5.000), dan Coklat (Rp5.000).",
  "items": [{ "nama": "Coklat Keju", "harga": 6000 }],
  "source": "template"
}
```

Field `message` bisa juga ditulis sebagai `text`.

**Kode respons**

| Kode  | Arti                                                               |
| ----- | ------------------------------------------------------------------ |
| `200` | Berhasil. Termasuk jawaban fallback (cek `source` dan `confident`) |
| `401` | Header `x-service-secret` salah atau tidak ada                     |
| `422` | Input tidak valid: kosong atau lebih dari 500 karakter             |
| `503` | Model intent belum termuat di server                               |

---

## 8. Menjalankan sendiri

Butuh Python 3.11 atau lebih baru. Mode RAG butuh API key Gemini dan project Supabase, tapi tidak wajib untuk mencoba.

```powershell
git clone https://github.com/Roti-Jempol/jempol-chatbot-api.git
cd jempol-chatbot-api

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env

uvicorn app:app --host 0.0.0.0 --port 7860
```

Lalu buka `http://localhost:7860/docs`.

**Variabel `.env`**

| Variabel                    | Default                 | Keterangan                                                  |
| --------------------------- | ----------------------- | ----------------------------------------------------------- |
| `SERVICE_SECRET`            | `jempol-secret-dev`     | Wajib di header `x-service-secret`. **Ganti di production** |
| `GEMINI_API_KEY`            | kosong                  | Kalau kosong, layanan berjalan dalam mode template saja     |
| `GEMINI_MODEL`              | `gemini-3.1-flash-lite` | Model utama untuk jawaban RAG                               |
| `GEMINI_FALLBACK_MODEL`     | `gemini-3.5-flash-lite` | Model cadangan                                              |
| `GEMINI_EMBED_MODEL`        | `gemini-embedding-001`  | Model embedding                                             |
| `GEMINI_EMBED_DIM`          | `768`                   | Dimensi embedding                                           |
| `SUPABASE_URL`              | kosong                  | URL project Supabase                                        |
| `SUPABASE_SERVICE_ROLE_KEY` | kosong                  | Key Supabase. Kalau kosong, memakai `kb_vectors.json`       |
| `SUPABASE_RPC_NAME`         | `match_kb_chunks`       | Nama fungsi pencarian vektor                                |
| `RAG_MATCH_THRESHOLD`       | `0.35`                  | Skor kemiripan minimal                                      |
| `RAG_TOP_K`                 | `4`                     | Jumlah potongan per pertanyaan                              |
| `CONFIDENCE_THRESHOLD`      | `0.5`                   | Di bawah ini masuk fallback                                 |
| `RAG_TIMEOUT_MS`            | `7000`                  | Batas waktu panggilan RAG dan Gemini                        |
| `CORS_ORIGINS`              | `*`                     | Daftar domain diizinkan (pisahkan koma)                     |
| `PORT`                      | `7860`                  | Port lokal                                                  |

**Uji API lokal**

```powershell
python tests/test_api.py
```

**Docker**

```powershell
docker build -t jempol-chatbot-api .
docker run -p 7860:7860 --env-file .env jempol-chatbot-api
```

**Deploy ke Vercel.** Atur _Root Directory_ ke `chatbot` kalau lewat monorepo, atau root repo ini. Konfigurasi fungsi ada di `vercel.json` (`maxDuration: 15`). Isi environment variable di dashboard Vercel (minimal `SERVICE_SECRET`, dan opsional `GEMINI_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`).

**Memakai modelnya langsung**

```python
from pathlib import Path
from services.intent import IntentClassifier

classifier = IntentClassifier(default_threshold=0.5)
classifier.load(Path("intent_model_lite.json.gz"), Path("model_info.json"))

intent, confidence = classifier.predict("rekomen roti yg enak buat budget 20rb dong")
print(intent, confidence)
```

---

## 9. Berkas model

| Berkas                      | Ukuran         | Keterangan                                                        |
| --------------------------- | -------------- | ----------------------------------------------------------------- |
| `intent_model_lite.json.gz` | sekitar 148 KB | Model intent v4 untuk inferensi Python murni                      |
| `model_info.json`           | kecil          | Daftar kelas, ambang default, parameter training                  |
| `kb_vectors.json`           | sekitar 422 KB | 53 potongan pengetahuan yang sudah di-embed                       |
| `intent_model.joblib`       | sekitar 567 KB | Artefak scikit-learn untuk referensi, tidak dipakai saat berjalan |

Unduh langsung:

```powershell
curl -L -o intent_model_lite.json.gz https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/intent_model_lite.json.gz
curl -L -o model_info.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/model_info.json
curl -L -o kb_vectors.json https://github.com/Roti-Jempol/Jempol-Bakery-Capstone-Asah-A26-CS083/raw/main/chatbot/kb_vectors.json
```

---

## 10. Keterbatasan

Beberapa hal yang perlu diketahui sebelum menilai hasil di atas:

- **Skor 0,983 mengukur model intent saja, bukan perilaku API penuh.** Di API, aturan kata kunci (`guardrail`) berjalan lebih dulu sebelum model.
- **Data masih sintetis.** Dataset intent dan set ujinya ditulis tim dengan bantuan AI, bukan percakapan pelanggan sungguhan. Skor 0,983 menunjukkan model memahami pola yang kami tulis, belum tentu cara pelanggan sebenarnya mengetik. Selisih antara skor uji (0,983) dan cross-validation (0,896) juga mengisyaratkan set uji lebih rapi daripada data latih.
- **Set uji kecil.** 60 kalimat, 10 per kelas. Satu kesalahan menggeser skor sekitar 1,7 poin.
- **Set regresi belum sepenuhnya independen.** Sebagian data tambahan dibuat setelah kami melihat kalimat yang gagal.
- **Nama kompetitor di luar daftar.** `RE_KOMPETITOR` sudah menutup merek utama (`holland`, `breadtalk`, `roti o`, `sari roti`, `alfamart`, `indomaret`, dll.), namun merek lain yang belum ada di daftar maupun data latih masih bisa lolos bila tidak tercakup aturan kata kunci.
- **CORS default terbuka (`*`).** Keamanan endpoint bergantung pada `x-service-secret` (aman selama hanya dipanggil oleh backend Express, bukan langsung dari browser). Di production sebaiknya dibatasi ke domain tim lewat variabel `CORS_ORIGINS`.
- **Keluhan belum diteruskan langsung ke pemilik.** Intent `keluhan` dibalas secara statis agar pelanggan menghubungi admin; backend memang mencatat pesan ke tabel `riwayat_chat`, tetapi belum ada notifikasi proaktif atau tampilan keluhan khusus untuk pemilik.
- **Tidak tahu stok real-time.** Chatbot hanya punya katalog dan info statis. Untuk ketersediaan hari ini, pelanggan diarahkan ke admin.
- **Konteks satu pesan.** Setiap pesan dinilai sendiri. Chatbot belum mengingat percakapan sebelumnya.
- **Bahasa.** Dilatih untuk bahasa Indonesia santai. Campuran bahasa daerah atau bahasa lain belum diuji.
- **Ketergantungan layanan luar.** Mode RAG bergantung pada Gemini dan Supabase. Kalau keduanya bermasalah, layanan turun ke jawaban template.
- **Tidak ada pengukuran latensi resmi** di README ini. Batas waktu RAG diset 7 detik di konfigurasi.

---

## 11. Belum dikerjakan

- Integrasi ke Telegram atau WhatsApp.
- Model tambahan untuk sentimen ulasan pelanggan.
- Mengganti data latih dan data uji dengan percakapan pelanggan nyata, lalu melatih ulang.
- Mengingat konteks percakapan beberapa pesan.

---

## 12. Tim

Capstone Asah 2026, Tim **A26-CS083**, untuk UMKM **Jempol Bakery** (Samarinda).

Bagian chatbot AI (model, data, RAG, API): **Ahmad Dani** dan **Loren**.
Backend, frontend, dan analisis data dikerjakan anggota tim lain.
