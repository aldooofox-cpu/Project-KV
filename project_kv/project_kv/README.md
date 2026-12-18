# Deteksi Jumlah Jari Tangan Real-Time

Aplikasi website untuk mendeteksi dan menghitung jumlah jari tangan (0–5) secara real-time menggunakan **Python**, **Flask**, **OpenCV**, dan **MediaPipe** melalui kamera webcam.

## Struktur Project

- `app.py` — Server Flask, streaming webcam (`/video_feed`), deteksi landmark tangan MediaPipe, dan endpoint JSON (`/finger_count`).
- `templates/index.html` — Halaman utama website.
- `static/style.css` — Tampilan antarmuka modern (dark mode).
- `static/app.js` — Pembaruan angka 0–5 secara real-time di website.
- `requirements.txt` — Daftar dependensi Python.

## Cara Menjalankan

1. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```

2. Jalankan aplikasi:
   ```bash
   python app.py
   ```

3. Buka browser dan akses:
   `http://127.0.0.1:5000`
