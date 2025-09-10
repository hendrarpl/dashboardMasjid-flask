import sqlite3

def create_tabel():
    # Koneksi ke database (jika tidak ada, akan dibuat otomatis)
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Perintah untuk membuat tabel
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            jenis_transaksi TEXT CHECK(jenis_transaksi IN ('MASUK', 'KELUAR')) NOT NULL DEFAULT 'MASUK',
            nilai INTEGER NOT NULL DEFAULT 0,
            keterangan TEXT
        )
    ''')

    # Simpan perubahan dan tutup koneksi
    conn.commit()
    conn.close()

    print("Tabel transaksi berhasil dibuat!")

def create_tabel_user():
    # Koneksi ke database
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Perintah untuk membuat tabel
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Tambah user admin jika belum ada
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", ("admin",))
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "admin"))

    # Simpan dan tutup
    conn.commit()
    conn.close()

    print("Tabel users berhasil dibuat!")

# Panggil fungsi
create_tabel_user()
create_tabel()