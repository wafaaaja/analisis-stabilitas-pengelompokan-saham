# Analisis Stabilitas Pengelompokan Saham Berdasarkan Karakteristik Return dan Volatilitas

Repositori ini memuat kode, dataset, dan dokumentasi pendukung penelitian mengenai stabilitas pengelompokan saham berdasarkan karakteristik return dan volatilitas pada berbagai periode observasi.

## Isi repositori

- `data/`: dataset simulasi dan dataset return saham nyata.
- `code/`: kode Python, notebook, dan dependensi.
- `visualisasi/`: dokumentasi lokasi penyimpanan visualisasi final.
- `hasil/`: lokasi keluaran hasil eksekusi kode.

## Metode utama

Pengolahan return dan volatilitas tahunan, standardisasi fitur, K-Means (3 klaster), Silhouette Score, serta Adjusted Rand Index (ARI) untuk membandingkan hasil pengelompokan antarperiode. Analisis data nyata menggunakan jendela observasi bergulir.

## Sumber data nyata

Harga saham diambil dari Yahoo Finance menggunakan `yfinance`, dengan ticker saham BEI berakhiran `.JK`. Skrip pengambilan data dan transformasi menjadi return logaritmik tersedia pada `code/unduh_data_yahoo_finance.py`. Dataset Excel yang disertakan merupakan snapshot yang digunakan dalam analisis.

## Menjalankan analisis

Gunakan Python 3.10 atau lebih baru. Dari direktori utama repositori:

```bash
pip install -r code/requirements.txt
python code/analisis.py
python code/analisis_nyata.py
```

Hasil disimpan pada `hasil/simulasi/` dan `hasil/nyata/`. Notebook simulasi dapat dibuka melalui Jupyter atau Google Colab.

## Catatan reproduksibilitas dan penggunaan data

Kode menggunakan jalur relatif terhadap struktur repositori. Pengunduhan ulang dari Yahoo Finance dapat menghasilkan nilai berbeda akibat pembaruan/koreksi data atau perbedaan tanggal pengambilan. Untuk mereplikasi analisis yang dilaporkan, gunakan file dataset snapshot yang disertakan. Periksa ketentuan penggunaan dan redistribusi data dari penyedia sebelum menggunakan atau membagikan data lebih lanjut.
