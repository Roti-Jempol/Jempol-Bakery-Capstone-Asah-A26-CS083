# Data chatbot Jempol Bakery

Penjelasan semua data yang dipakai chatbot: dari mana asalnya, isinya apa, dan untuk apa.

## Basis pengetahuan (dipakai saat chatbot berjalan)

Berkas ini ada di akar repositori, bukan di folder ini.

| Berkas            | Asal                                                    | Isi                                                                                             |
| ----------------- | ------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `produk.csv`      | Tim Data Science                                        | 33 produk: `id_produk`, `nama_produk`, `kategori`, `harga_jual`, `daya_tahan_hari`              |
| `populer.json`    | Dihitung dari `data_flat_bersih.csv` (tim Data Science) | Peringkat popularitas produk, global dan per kategori. Tidak berisi jumlah penjualan atau omzet |
| `info_toko.json`  | Informasi resmi Jempol Bakery yang dikumpulkan tim      | 5 lokasi dan jam buka, kontak, pembayaran, cara pemesanan                                       |
| `kb_vectors.json` | Dihasilkan dari tiga berkas di atas                     | 53 potongan pengetahuan yang sudah di-embed (`gemini-embedding-001`, 768 dimensi)               |

## Data model intent (folder `intent/`)

| Berkas                                | Isi                                                                                                 |
| ------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `dataset_intent_jempol_bakery-v3.csv` | Data latih versi 3: 573 kalimat                                                                     |
| `dataset_intent_jempol_bakery-v4.csv` | Data latih versi 4: 851 kalimat (v3 ditambah 278 kalimat)                                           |
| `test_intent_jempol_bakery.csv`       | Data uji: 60 kalimat, 10 per intent. Tidak dipakai untuk melatih                                    |
| `regresi_intent_jempol_bakery.csv`    | Set regresi: 7 kalimat yang dulu salah dan 33 kalimat baru                                          |
| `regresi2_intent_jempol_bakery.csv`   | Set regresi kedua: 22 kalimat, ditulis sebelum penambahan data putaran kedua                        |
| `aug_data.py`                         | Kalimat tambahan v4 dan isi set regresi                                                             |
| `retrain_v4.py`                       | Melatih ulang, mengevaluasi, mengekspor model ringan, dan mengecek kecocokannya dengan scikit-learn |

Kolom dataset latih:

| Kolom         | Isi                                                                                                               |
| ------------- | ----------------------------------------------------------------------------------------------------------------- |
| `text`        | Kalimat pelanggan                                                                                                 |
| `intent`      | Salah satu dari `tanya_produk`, `rekomendasi`, `pemesanan`, `keluhan`, `info_toko`, `di_luar_topik`               |
| `sumber_data` | Asal kalimat: `sintetis_katalog_produk_csv`, `sintetis_template_dibantu_ai`, atau `sintetis_manual_dibantu_ai_v4` |

Jumlah data per intent (v4): pemesanan 182, tanya_produk 161, di_luar_topik 139, keluhan 125, rekomendasi 124, info_toko 120.

**Catatan penting:** semua kalimat di atas sintetis. Kalimat dibuat tim dengan bantuan AI memakai nama produk dari katalog, bukan diambil dari percakapan pelanggan. Data uji dan set regresi juga dibuat dengan cara yang sama.

## Yang sengaja tidak disimpan di repositori

| Data                                                                               | Alasan                                                                                                      |
| ---------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `data_flat_bersih.csv`, `transaksi.csv`, `detail_transaksi.csv`, `sisa_harian.csv` | Data penjualan internal toko. Repositori ini publik, dan chatbot tidak boleh punya akses ke angka penjualan |
| `omzet_harian_bersih.csv`, `kalender.csv`, log pembersihan                         | Data keuangan dan operasional untuk dasbor, tidak terkait chatbot                                           |
| Kunci API (Gemini, Supabase) dan `SERVICE_SECRET` asli                             | Rahasia. Disimpan di environment variable                                                                   |

Untuk membuat ulang `populer.json`, jalankan notebook training (bagian 14) di komputer yang punya `data_flat_bersih.csv`.
