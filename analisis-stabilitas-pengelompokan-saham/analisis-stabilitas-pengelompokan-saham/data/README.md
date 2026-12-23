# Dataset penelitian

- `data_return_saham_nyata.xlsx`: return logaritmik harian saham BEI yang digunakan pada analisis data nyata. Sumber harga: Yahoo Finance melalui `yfinance`; kode pengunduhan tersedia di `code/unduh_data_yahoo_finance.py`.
- `data_return_saham_simulasi.xlsx`: data sintetis untuk eksperimen simulasi; memuat sheet `return_harian` dan `kelompok_laten` selain sheet petunjuk.

**Catatan:** file Excel yang disertakan merupakan snapshot dataset penelitian. Menjalankan ulang skrip unduhan dapat menghasilkan data berbeda karena pembaruan/koreksi dari penyedia data dan perbedaan tanggal pengambilan. Periksa ketentuan penggunaan Yahoo Finance sebelum redistribusi atau penggunaan lebih lanjut.
