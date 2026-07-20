# Webportofolio Flask

Web Portofolio Dinamis yang dibangun menggunakan framework Python Flask, SQLite, dan Tailwind CSS. Aplikasi ini memiliki dua tampilan utama: halaman publik yang elegan dan minimalis untuk memamerkan profil, skill, pengalaman, dan portofolio, serta dashboard admin untuk mengelola semua konten secara dinamis.

## Fitur Utama
- **Halaman Publik Dinamis**: Menampilkan profil, riwayat pendidikan, pengalaman kerja, skill, dan daftar proyek portofolio yang diambil langsung dari database.
- **Form Kontak**: Pengunjung dapat mengirim pesan yang akan masuk ke kotak masuk (inbox) di dashboard admin.
- **Dashboard Admin**:
  - Mengelola Profil (foto, biografi, headline, link sosial).
  - Mengelola Portofolio (menambah, mengedit, menghapus proyek dan thumbnail).
  - Mengelola Riwayat Pendidikan dan Pengalaman.
  - Mengelola Skill secara interaktif.
  - Manajemen Inbox (membaca dan menghapus pesan masuk).

## Struktur Folder Singkat
```text
Webportofolio/
├── app.py              # File utama aplikasi Flask (routing, controller)
├── config.py           # Konfigurasi aplikasi
├── models/
│   └── models.py       # Definisi skema database (SQLAlchemy)
├── static/
│   ├── css/            # File CSS (custom & tailwind)
│   ├── js/             # File JavaScript (interaktivitas)
│   └── uploads/        # Direktori penyimpanan gambar yang diunggah
├── templates/
│   ├── dashboard/      # Template halaman dashboard admin
│   └── ...             # Template halaman publik (index, about, portfolio, contact, base)
├── portfolio.db        # File database SQLite
├── requirements.txt    # Daftar dependensi Python
└── README.md           # Dokumentasi proyek
```

## Cara Instalasi & Menjalankan Lokal

1. **Clone repository ini:**
   ```bash
   git clone <URL_REPO_ANDA>
   cd Webportofolio
   ```

2. **Buat Virtual Environment (opsional namun disarankan):**
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   
   # Mac/Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan Aplikasi:**
   ```bash
   flask run
   ```
   Aplikasi akan berjalan di `http://127.0.0.1:5000/`.

## Live Demo & Akses Admin
- **Live App**: [Link ke Live App (Placeholder)]
- **Admin Login**: `/dashboard/login`
- **Demo Akun Admin**:
  - Username: `admin@monochrome.com`
  - Password: `admin` (Dapat diubah melalui konfigurasi).
