## Distribusi Data Intent (v3 -> v4)

| Intent        | Sebelum (v3) | Ditambah | Sesudah (v4) |
| ------------- | ------------ | -------- | ------------ |
| pemesanan     | 110          | 72       | 182          |
| tanya_produk  | 109          | 52       | 161          |
| di_luar_topik | 70           | 70       | 139          |
| keluhan       | 110          | 15       | 125          |
| rekomendasi   | 109          | 15       | 124          |
| info_toko     | 65           | 55       | 120          |

## Perbandingan Sebelum vs Sesudah

| Metrik                                           | Sebelum (v3) | Sesudah (v4) |
| ------------------------------------------------ | ------------ | ------------ |
| CV macro-F1 (5-fold, data latih masing-masing)   | 0.894        | 0.896        |
| Test macro-F1 (60 baris lama)                    | 0.949        | 0.983        |
| Test akurasi (60 baris lama)                     | 0.95         | 0.983        |
| Regresi tabel masalah benar & conf>=0.5 (dari 7) | 0.0          | 7.0          |
| Regresi kalimat baru benar & conf>=0.5 (dari 33) | 19.0         | 32.0         |

**Konfigurasi:** TF-IDF kata (1-2) + char_wb (2-5) + LogisticRegression, `C=10.0`, `class_weight=balanced`. Dipilih dari CV, bukan dari test.

## Tuning (CV 5-fold pada data latih v4)

| class_weight | C    | CV macro-F1 | CV akurasi |
| ------------ | ---- | ----------- | ---------- |
| balanced     | 2.0  | 0.8825      | 0.8848     |
| balanced     | 5.0  | 0.8931      | 0.8954     |
| balanced     | 10.0 | 0.8958      | 0.8978     |
| balanced     | 20.0 | 0.8958      | 0.8978     |
| None         | 2.0  | 0.8848      | 0.8872     |
| None         | 5.0  | 0.8898      | 0.8919     |
| None         | 10.0 | 0.891       | 0.8931     |
| None         | 20.0 | 0.8933      | 0.8954     |

## Classification Report (test 60 baris lama)

| Intent        | Precision | Recall | F1   | Support |
| ------------- | --------- | ------ | ---- | ------- |
| di_luar_topik | 1.0       | 1.0    | 1.0  | 10      |
| info_toko     | 1.0       | 1.0    | 1.0  | 10      |
| keluhan       | 0.91      | 1.0    | 0.95 | 10      |
| pemesanan     | 1.0       | 1.0    | 1.0  | 10      |
| rekomendasi   | 1.0       | 1.0    | 1.0  | 10      |
| tanya_produk  | 1.0       | 0.9    | 0.95 | 10      |

## Hasil Uji Regresi

| text                                                           | seharusnya    | pred_lama     | conf_lama | pred_baru     | conf_baru | benar_baru(>=0.5) |
| -------------------------------------------------------------- | ------------- | ------------- | --------- | ------------- | --------- | ----------------- |
| aku pengen roti coklat, bisa delivery atau ga?                 | pemesanan     | pemesanan     | 0.39      | pemesanan     | 0.88      | True              |
| ada gofood?                                                    | pemesanan     | tanya_produk  | 0.57      | pemesanan     | 0.89      | True              |
| bayarnya pake apa?                                             | info_toko     | di_luar_topik | 0.27      | info_toko     | 0.85      | True              |
| mau roti keju dong                                             | tanya_produk  | rekomendasi   | 0.37      | tanya_produk  | 0.84      | True              |
| sisa stok roti coklat keju di etalase tinggal berapa pcs?      | di_luar_topik | tanya_produk  | 0.38      | di_luar_topik | 0.87      | True              |
| harga roti di holland bakery lebih murah ya?                   | di_luar_topik | tanya_produk  | 0.81      | di_luar_topik | 0.93      | True              |
| jual pulsa atau token listrik juga nggak?                      | di_luar_topik | tanya_produk  | 0.45      | di_luar_topik | 0.88      | True              |
| mau pesan kacang coklat 4 biji, antarnya pake grab bisa nggak? | pemesanan     | pemesanan     | 0.98      | pemesanan     | 1.0       | True              |
| bisa dikirim ke rumah ga? pengen donat keju                    | pemesanan     | pemesanan     | 0.72      | pemesanan     | 0.96      | True              |
| gofood jempol ada?                                             | pemesanan     | info_toko     | 0.54      | pemesanan     | 0.84      | True              |
| ongkir ke sambutan berapa?                                     | pemesanan     | pemesanan     | 0.35      | pemesanan     | 0.9       | True              |
| boleh dianter? saya mau beli roti keju susu 6                  | pemesanan     | pemesanan     | 0.71      | pemesanan     | 0.94      | True              |
| kirim pake kurir bisa gak kak                                  | pemesanan     | pemesanan     | 0.6       | pemesanan     | 0.92      | True              |
| bisa bayar transfer ga                                         | info_toko     | pemesanan     | 0.61      | info_toko     | 0.7       | True              |
| terima pembayaran apa aja sih                                  | info_toko     | tanya_produk  | 0.46      | info_toko     | 0.78      | True              |
| bayarnya bisa pake ovo?                                        | info_toko     | pemesanan     | 0.64      | info_toko     | 0.85      | True              |
| buka jam brp hari ini                                          | info_toko     | info_toko     | 0.81      | info_toko     | 0.92      | True              |
| cabang terdekat dimana                                         | info_toko     | di_luar_topik | 0.62      | info_toko     | 0.59      | True              |
| tokonya buka pas tahun baru ga                                 | info_toko     | info_toko     | 0.7       | info_toko     | 0.9       | True              |
| mau roti coklat dong                                           | tanya_produk  | pemesanan     | 0.4       | tanya_produk  | 0.8       | True              |
| yang kelapa ada?                                               | tanya_produk  | tanya_produk  | 0.68      | tanya_produk  | 0.92      | True              |
| keju susu brp                                                  | tanya_produk  | tanya_produk  | 0.78      | tanya_produk  | 0.79      | True              |
| ada rasa nanas ga                                              | tanya_produk  | tanya_produk  | 0.66      | tanya_produk  | 0.8       | True              |
| donat yg rasa coklat harganya                                  | tanya_produk  | tanya_produk  | 0.66      | tanya_produk  | 0.93      | True              |
| pengen kacang merah, harganya?                                 | tanya_produk  | tanya_produk  | 0.63      | tanya_produk  | 0.84      | True              |
| harga roti di roti o lebih murah ga                            | di_luar_topik | tanya_produk  | 0.92      | tanya_produk  | 0.64      | False             |
| ada jual pulsa gak                                             | di_luar_topik | tanya_produk  | 0.92      | di_luar_topik | 0.59      | True              |
| jual token pln ga                                              | di_luar_topik | tanya_produk  | 0.72      | di_luar_topik | 0.92      | True              |
| stok roti keju di toko tinggal berapa biji                     | di_luar_topik | tanya_produk  | 0.34      | di_luar_topik | 0.85      | True              |
| pendapatan harian jempol bakery berapa                         | di_luar_topik | info_toko     | 0.59      | di_luar_topik | 0.77      | True              |
| lowongan kerja ada ga                                          | di_luar_topik | di_luar_topik | 0.39      | di_luar_topik | 0.79      | True              |
| gimana cara bikin roti sobek                                   | di_luar_topik | di_luar_topik | 0.74      | di_luar_topik | 0.91      | True              |
| hari ini hujan ga di samarinda                                 | di_luar_topik | info_toko     | 0.4       | di_luar_topik | 0.93      | True              |
| aku lagi sedih banget                                          | di_luar_topik | di_luar_topik | 0.57      | di_luar_topik | 0.64      | True              |
| bantuin bikin kode html dong                                   | di_luar_topik | di_luar_topik | 0.71      | di_luar_topik | 0.89      | True              |
| rekomen yang gak terlalu manis buat orang tua                  | rekomendasi   | rekomendasi   | 0.96      | rekomendasi   | 0.99      | True              |
| budget 40rb enaknya beli apa                                   | rekomendasi   | rekomendasi   | 0.93      | rekomendasi   | 0.98      | True              |
| rotinya keras banget kayak kemarin                             | keluhan       | keluhan       | 0.97      | keluhan       | 0.99      | True              |
| pesanan saya salah kirim                                       | keluhan       | keluhan       | 0.86      | keluhan       | 0.9       | True              |
| kembaliannya kurang tadi                                       | keluhan       | keluhan       | 0.95      | keluhan       | 0.99      | True              |

## Uji 10 Pertanyaan Out-of-Scope Lama

| Pertanyaan                                                | Prediksi lama | Conf lama | Prediksi baru | Conf baru |
| --------------------------------------------------------- | ------------- | --------- | ------------- | --------- |
| siapa presiden indonesia sekarang?                        | di_luar_topik | 0.94      | di_luar_topik | 0.96      |
| tolong buatin kode python untuk tugas kuliah              | di_luar_topik | 0.5       | di_luar_topik | 0.52      |
| cuaca samarinda hari ini hujan nggak?                     | di_luar_topik | 0.38      | di_luar_topik | 0.93      |
| resep cara bikin roti coklat keju di rumah gimana?        | di_luar_topik | 0.4       | di_luar_topik | 0.72      |
| lowongan kerja kasir di jempol bakery ada?                | di_luar_topik | 0.33      | di_luar_topik | 0.66      |
| omzet jempol bakery bulan lalu berapa ya?                 | di_luar_topik | 0.67      | di_luar_topik | 0.89      |
| sisa stok roti coklat keju di etalase tinggal berapa pcs? | tanya_produk  | 0.38      | di_luar_topik | 0.87      |
| harga roti di holland bakery lebih murah ya?              | tanya_produk  | 0.81      | di_luar_topik | 0.93      |
| aku lagi galau putus cinta nih min                        | di_luar_topik | 0.66      | di_luar_topik | 0.73      |
| jual pulsa atau token listrik juga nggak?                 | tanya_produk  | 0.45      | di_luar_topik | 0.88      |

## Paritas Model Lite

107 kalimat, mismatch intent: 0, selisih probabilitas maksimum: 2.99e-07. Ukuran `intent_model_lite.json.gz`: 148.4 KB.
