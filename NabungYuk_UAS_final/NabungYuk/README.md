# NabungYuk

Aplikasi desktop (Python + CustomTkinter) untuk mencatat target tabungan, setoran harian,
dan memantau progres: sisa uang, sisa hari, saran tabungan per hari, dan streak menabung.

Proyek UAS/UAP Pemrograman Terstruktur (SIF625204), S1 Sistem Informasi, Universitas Lampung.

## Fitur
- Tambah target (nama, nominal, tenggat) dan catat setoran beserta catatan.
- Daftar target dengan progress bar, sisa uang, sisa hari, dan saran tabungan per hari.
- Cari target berdasarkan nama, filter status (semua / belum tercapai / tercapai),
  dan urutkan berdasarkan tenggat, nama, nominal, atau progres (naik/turun).
- Tabel riwayat setoran per target: cari tanggal/catatan dan urutkan dengan klik judul kolom.
- Data tersimpan permanen di `data.txt`.

## Struktur
```
main.py                 titik masuk program
nabungyuk/              package utama
    model.py            kelas Target dan Setoran
    validasi.py         validasi dan konversi input
    algoritma.py        pencarian biner, pencarian teks, bubble sort, penjumlahan rekursif
    hitung.py           perhitungan tabungan, filter (**kwargs), total (*args)
    penyimpanan.py      baca/tulis data.txt (with open, try/except)
    tampilan.py         GUI: Dialog, Riwayat, App
test_nabungyuk.py       unit test (unittest)
data.txt                data tabular yang dipakai aplikasi
data_contoh.txt         contoh data
```

## Format data
```
TARGET|id|nama|nominal|tenggat
SETOR|target_id|tanggal|nominal|catatan
```

## Menjalankan
```
pip install -r requirements.txt
python main.py
python -m unittest test_nabungyuk -v
```
