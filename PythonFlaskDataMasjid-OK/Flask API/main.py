from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
import sqlite3
from datetime import datetime
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app.secret_key = 'RAHASIA'

# --- Middleware ---
@app.before_request
def check_login():
    allowed_routes = ['login', 'get_info', 'static']
    if 'username' not in session and request.endpoint not in allowed_routes:
        return redirect(url_for('login'))

# --- Helper function for DB ---
def query_db(query, args=(), one=False):
    with sqlite3.connect('database.db') as conn:
        cursor = conn.cursor()
        cursor.execute(query, args)
        rv = cursor.fetchall()
        conn.commit()
        return (rv[0] if rv else None) if one else rv

# --- Routes ---
@app.route('/')
def index():
    pemasukan = query_db("SELECT SUM(nilai) FROM transaksi WHERE jenis_transaksi = 'MASUK'", one=True)[0] or 0
    pengeluaran = query_db("SELECT SUM(nilai) FROM transaksi WHERE jenis_transaksi = 'KELUAR'", one=True)[0] or 0
    totalkas = pemasukan - pengeluaran
    items = query_db("SELECT * FROM transaksi order by waktu desc")
    return render_template('index.html', items=items, totalkas=totalkas)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = query_db("SELECT * FROM users WHERE username = ?", (username,), one=True)
        if user:
            if password == user[2]:  # Index 2 = password
                session['username'] = username
                return redirect(url_for('index'))
            else:
                flash("Password salah!", "danger")
        else:
            flash("Username tidak ditemukan!", "danger")
    return render_template('login.html')

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/add_transaction', methods=['GET', 'POST'])
def add_transaction():
    if request.method == 'POST':
        jenis_transaksi = request.form['jenis_transaksi']
        nilai = request.form['nilai']
        keterangan = request.form['keterangan']
        input_by = session['username']
        waktu_sekarang = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        query_db(
            "INSERT INTO transaksi (jenis_transaksi, nilai, input_by, keterangan, waktu) VALUES (?, ?, ?, ?, ?)",
            (jenis_transaksi, nilai, input_by, keterangan, waktu_sekarang)
        )
        return redirect(url_for('index'))
    return render_template('add_transaction.html')

@app.route('/edit_transaction/<int:id>', methods=['GET', 'POST'])
def edit_transaction(id):
    if request.method == 'POST':
        jenis_transaksi = request.form['jenis_transaksi']
        nilai = request.form['nilai']
        keterangan = request.form['keterangan']

        query_db(
            "UPDATE transaksi SET jenis_transaksi = ?, nilai = ?, keterangan = ? WHERE id = ?",
            (jenis_transaksi, nilai, keterangan, id)
        )
        return redirect(url_for('index'))

    item = query_db("SELECT * FROM transaksi WHERE id = ?", (id,), one=True)
    return render_template('edit_transaction.html', item=item)

@app.route('/delete_transaction/<int:id>')
def delete_transaction(id):
    query_db("DELETE FROM transaksi WHERE id = ?", (id,))
    return redirect(url_for('index'))

# --- API Endpoint ---
@app.route('/api/masjid', methods=['GET'])
def get_info():
    takmir = query_db("SELECT count(username) FROM users", one=True)[0] or 0
    pemasukan = query_db("SELECT SUM(nilai) FROM transaksi WHERE jenis_transaksi = 'MASUK'", one=True)[0] or 0
    pengeluaran = query_db("SELECT SUM(nilai) FROM transaksi WHERE jenis_transaksi = 'KELUAR'", one=True)[0] or 0
    totalkas = pemasukan - pengeluaran

    return jsonify({
        'takmir': takmir-1,
        'totalkas': totalkas,
        'pemasukan': pemasukan,
        'pengeluaran': pengeluaran
    })

# --- Entry Point ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True)
