# Kode analisis

Jalankan perintah dari folder utama repositori setelah memasang dependensi dari `code/requirements.txt`.

```bash
pip install -r code/requirements.txt
python code/analisis.py
python code/analisis_nyata.py
```

- `core.py`: fungsi fitur return/volatilitas, K-Means, Silhouette, ARI, dan generator simulasi.
- `analisis.py`: replikasi dan eksperimen data simulasi.
- `analisis_nyata.py`: analisis rolling pada dataset saham nyata dan menghasilkan grafik.
- `unduh_data_yahoo_finance.py`: skrip untuk mengambil ulang data harga dari Yahoo Finance.
- `simulasi_clustering_saham.ipynb`: notebook eksplorasi yang dapat dijalankan di Jupyter/Google Colab.

Hasil eksekusi disimpan di folder `hasil/`.
