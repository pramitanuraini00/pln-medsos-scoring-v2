# PLN Medsos Scoring

Aplikasi Streamlit untuk input, verifikasi, pemantauan skor, dan laporan konten media sosial.

## Menjalankan lokal
1. Buat virtual environment: `python -m venv .venv`
2. Aktifkan environment.
3. Install: `pip install -r requirements.txt`
4. Jalankan: `streamlit run app.py`

## Akun awal
- Username: `admin`
- Password: `admin123`
- Username: `operator`
- Password: `operator123`

Ganti password admin segera setelah login pertama. Database SQLite dibuat otomatis pada folder `data/`.

## Fitur
- Dashboard ringkasan skor dan capaian unit.
- Input konten dengan estimasi skor.
- Master data unit.
- Verifikasi konten oleh admin.
- Laporan CSV dan Excel.
- Pengaturan target, bobot platform, jenis akun, dan tier.
- Manajemen pengguna.
