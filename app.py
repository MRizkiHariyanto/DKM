from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bootstrap import Bootstrap
import datetime
import os
import requests
import json
# from werkzeug.security import generate_password_hash, check_password_hash # Dihapus
# from functools import wraps # Dihapus
# import click # Dihapus
# from flask.cli import with_appcontext, AppGroup # Dihapus

app = Flask(__name__)
Bootstrap(app)

# Konfigurasi Database SQLite
db_file_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'instance', 'masjid.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_file_path
print(f"Database akan dibuat/diakses di: {db_file_path}")

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'ganti_ini_dengan_kunci_rahasia_yang_sangat_kuat_dan_unik_milikmu_untuk_sesi'

db = SQLAlchemy(app)

# --- Model Database ---

# Model User dihapus

class Kegiatan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_kegiatan = db.Column(db.String(100), nullable=False)
    tanggal = db.Column(db.Date, nullable=False, default=datetime.date.today)
    waktu = db.Column(db.String(50), nullable=False)
    deskripsi = db.Column(db.Text, nullable=True)
    jenis_kegiatan = db.Column(db.String(50), nullable=True)

    def __repr__(self):
        return f'<Kegiatan {self.nama_kegiatan} - {self.tanggal}>'

class Inventaris(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_barang = db.Column(db.String(100), nullable=False)
    jumlah = db.Column(db.Integer, nullable=False)
    kondisi = db.Column(db.String(50), nullable=False)
    lokasi = db.Column(db.String(100), nullable=True)
    keterangan = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<Inventaris {self.nama_barang} ({self.jumlah})>'

class Keuangan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tanggal = db.Column(db.Date, nullable=False, default=datetime.date.today)
    jenis = db.Column(db.String(20), nullable=False)
    keterangan = db.Column(db.String(200), nullable=False)
    jumlah = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<Keuangan {self.jenis} {self.jumlah} pada {self.tanggal}>'

class DonasiYasinan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tanggal_yasinan = db.Column(db.Date, nullable=False, unique=True)
    status = db.Column(db.String(50), nullable=False, default='Tersedia')
    nama_donatur = db.Column(db.String(100), nullable=True)
    no_hp_donatur = db.Column(db.String(50), nullable=True)
    keterangan_donatur = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<DonasiYasinan {self.tanggal_yasinan} - {self.status}>'

# --- Simple in-memory cache for prayer times ---
prayer_times_cache = {
    'data': None,
    'timestamp': None,
    'date_fetched': None
}
CACHE_DURATION_HOURS = 24

@app.route('/api/prayer_times')
def get_prayer_times():
    current_time = datetime.datetime.now()
    today_date_str_for_api = current_time.strftime('%d-%m-%Y')
    
    if prayer_times_cache['data'] and prayer_times_cache['timestamp'] and \
       (current_time - prayer_times_cache['timestamp']).total_seconds() < (CACHE_DURATION_HOURS * 3600) and \
       prayer_times_cache['date_fetched'] == today_date_str_for_api:
        return jsonify(prayer_times_cache['data'])
    
    latitude = -6.3578
    longitude = 106.7441
    method = 8

    api_url = f"http://api.aladhan.com/v1/timings/{today_date_str_for_api}?latitude={latitude}&longitude={longitude}&method={method}"

    try:
        response = requests.get(api_url)
        response.raise_for_status()
        data = response.json()

        if data and data.get('code') == 200 and data.get('status') == 'OK' and data.get('data') and data['data'].get('timings'):
            timings = data['data']['timings']
            prayer_times = {
                'Fajr': timings.get('Fajr'),
                'Dhuhr': timings.get('Dhuhr'),
                'Asr': timings.get('Asr'),
                'Maghrib': timings.get('Maghrib'),
                'Isha': timings.get('Isha'),
                'date': today_date_str_for_api
            }
            
            prayer_times_cache['data'] = prayer_times
            prayer_times_cache['timestamp'] = current_time
            prayer_times_cache['date_fetched'] = today_date_str_for_api
            
            return jsonify(prayer_times)
        else:
            app.logger.warning(f"Aladhan API returned invalid data: {data}")
            return jsonify({'error': 'Gagal memuat jadwal salat: Data dari Aladhan API tidak valid.'}), 500
    except requests.exceptions.RequestException as e:
        app.logger.error(f"Network or API error fetching prayer times from Aladhan: {e}")
        return jsonify({'error': f'Gagal memuat jadwal salat: Kesalahan jaringan atau API Aladhan. ({e})'}), 500
    except Exception as e:
        app.logger.error(f"An unexpected error occurred fetching prayer times: {e}")
        return jsonify({'error': f'Terjadi kesalahan tak terduga saat memuat jadwal salat. ({e})'}), 500

# --- Public Routes ---

@app.route('/')
def index():
    today = datetime.date.today()
    seven_days_from_now = today + datetime.timedelta(days=7)
    kegiatans = Kegiatan.query.filter(
        Kegiatan.tanggal >= today,
        Kegiatan.tanggal <= seven_days_from_now
    ).order_by(Kegiatan.tanggal.asc()).all()
    inventaris_terbaru = Inventaris.query.order_by(Inventaris.id.desc()).limit(5).all()
    return render_template('index.html',
                           kegiatans=kegiatans,
                           inventaris_terbaru=inventaris_terbaru)

@app.route('/profil')
def profil():
    struktur_pengurus = [
        {'nama': 'Arip', 'jabatan': 'Ketua DKM'},
        {'nama': 'Barjo', 'jabatan': 'Sekretaris'},
        {'nama': 'Cipto', 'jabatan': 'Bendahara'},
    ]
    return render_template('profil.html', struktur_pengurus=struktur_pengurus)

@app.route('/jadwal')
def jadwal():
    semua_kegiatans = Kegiatan.query.order_by(Kegiatan.tanggal.asc(), Kegiatan.waktu.asc()).all()
    return render_template('jadwal.html', semua_kegiatans=semua_kegiatans)

@app.route('/kontak')
def kontak():
    return render_template('kontak.html')

@app.route('/donasi_yasinan', methods=['GET', 'POST'])
def donasi_yasinan():
    if request.method == 'POST':
        slot_id = request.form.get('slot_id')
        nama_donatur = request.form.get('nama_donatur')
        no_hp_donatur = request.form.get('no_hp_donatur')
        keterangan_donatur = request.form.get('keterangan_donatur')

        slot = DonasiYasinan.query.get(slot_id)
        if slot and slot.status == 'Tersedia':
            slot.nama_donatur = nama_donatur
            slot.no_hp_donatur = no_hp_donatur
            slot.keterangan_donatur = keterangan_donatur
            slot.status = 'Sudah Diambil'
            db.session.commit()
            flash('Terima kasih! Slot donasi Anda telah berhasil diklaim.', 'success')
        else:
            flash('Maaf, slot donasi ini sudah tidak tersedia atau terjadi kesalahan.', 'danger')
        
        return redirect(url_for('donasi_yasinan'))

    today = datetime.date.today()
    upcoming_slots = DonasiYasinan.query.filter(DonasiYasinan.tanggal_yasinan >= today).order_by(DonasiYasinan.tanggal_yasinan.asc()).all()
    
    return render_template('donasi_yasinan.html', upcoming_slots=upcoming_slots)

# --- Admin Routes (Public) ---
@app.route('/admin/tambah_kegiatan', methods=['GET', 'POST'])
def admin_tambah_kegiatan():
    if request.method == 'POST':
        nama = request.form['nama_kegiatan']
        tgl_str = request.form['tanggal']
        wkt = request.form['waktu']
        desc = request.form['deskripsi']
        jenis = request.form['jenis_kegiatan']

        try:
            tgl_obj = datetime.datetime.strptime(tgl_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Format tanggal tidak valid (gunakan YYYY-MM-DD).', 'danger')
            return render_template('tambah_kegiatan.html')
        
        new_kegiatan = Kegiatan(nama_kegiatan=nama, tanggal=tgl_obj, waktu=wkt, deskripsi=desc, jenis_kegiatan=jenis)
        db.session.add(new_kegiatan)
        db.session.commit()
        flash('Kegiatan berhasil ditambahkan!', 'success')
        return redirect(url_for('admin_tambah_kegiatan'))

    return render_template('tambah_kegiatan.html')

@app.route('/admin/kelola_inventaris', methods=['GET', 'POST'])
def kelola_inventaris():
    if request.method == 'POST':
        nama_barang = request.form['nama_barang']
        jumlah = request.form['jumlah']
        kondisi = request.form['kondisi']
        lokasi = request.form['lokasi']
        keterangan = request.form['keterangan']

        try:
            jumlah = int(jumlah)
            if jumlah <= 0:
                flash('Jumlah barang harus lebih dari 0.', 'danger')
                return redirect(url_for('kelola_inventaris'))
        except ValueError:
            flash('Jumlah harus berupa angka.', 'danger')
            return redirect(url_for('kelola_inventaris'))

        new_item = Inventaris(nama_barang=nama_barang, jumlah=jumlah, kondisi=kondisi, lokasi=lokasi, keterangan=keterangan)
        db.session.add(new_item)
        db.session.commit()
        flash('Item inventaris berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_inventaris'))
    
    inventaris_list = Inventaris.query.order_by(Inventaris.id.desc()).all()
    return render_template('kelola_inventaris.html', inventaris_list=inventaris_list)

@app.route('/admin/kelola_keuangan', methods=['GET', 'POST'])
def kelola_keuangan():
    if request.method == 'POST':
        tanggal_str = request.form['tanggal']
        jenis = request.form['jenis']
        keterangan = request.form['keterangan']
        jumlah = request.form['jumlah']

        try:
            tanggal_obj = datetime.datetime.strptime(tanggal_str, '%Y-%m-%d').date()
            jumlah = float(jumlah)
            if jumlah <= 0:
                flash('Jumlah harus lebih dari 0.', 'danger')
                return redirect(url_for('kelola_keuangan'))
        except ValueError:
            flash('Format tanggal/jumlah tidak valid.', 'danger')
            return redirect(url_for('kelola_keuangan'))
        
        new_transaksi = Keuangan(tanggal=tanggal_obj, jenis=jenis, keterangan=keterangan, jumlah=jumlah)
        db.session.add(new_transaksi)
        db.session.commit()
        flash('Transaksi keuangan berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_keuangan'))
    
    keuangan_list = Keuangan.query.order_by(Keuangan.tanggal.desc()).all()
    pemasukan_total = db.session.query(db.func.sum(Keuangan.jumlah)).filter_by(jenis='Pemasukan').scalar() or 0
    pengeluaran_total = db.session.query(db.func.sum(Keuangan.jumlah)).filter_by(jenis='Pengeluaran').scalar() or 0
    saldo = pemasukan_total - pengeluaran_total

    return render_template('kelola_keuangan.html', 
                           keuangan_list=keuangan_list,
                           pemasukan_total=pemasukan_total,
                           pengeluaran_total=pengeluaran_total,
                           saldo=saldo)

@app.route('/admin/donasi')
def donasi_admin():
    return render_template('donasi_admin.html')

@app.route('/admin/kelola_donasi_yasinan', methods=['GET', 'POST'])
def kelola_donasi_yasinan():
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            tanggal_str = request.form.get('tanggal_yasinan')
            try:
                tanggal_obj = datetime.datetime.strptime(tanggal_str, '%Y-%m-%d').date()
                new_slot = DonasiYasinan(tanggal_yasinan=tanggal_obj, status='Tersedia')
                db.session.add(new_slot)
                db.session.commit()
                flash('Slot donasi Yasinan berhasil ditambahkan!', 'success')
            except ValueError:
                flash('Format tanggal tidak valid.', 'danger')
            except Exception as e:
                flash(f'Gagal menambahkan slot: {e}', 'danger')
            
        elif action == 'mark_taken':
            slot_id = request.form.get('slot_id')
            slot = DonasiYasinan.query.get(slot_id)
            if slot:
                slot.status = 'Sudah Diambil'
                slot.nama_donatur = request.form.get('nama_donatur_manual')
                slot.no_hp_donatur = request.form.get('no_hp_donatur_manual')
                slot.keterangan_donatur = request.form.get('keterangan_donatur_manual')
                db.session.commit()
                flash('Slot berhasil ditandai sebagai "Sudah Diambil".', 'success')
            else:
                flash('Slot tidak ditemukan.', 'danger')

        elif action == 'mark_available':
            slot_id = request.form.get('slot_id')
            slot = DonasiYasinan.query.get(slot_id)
            if slot:
                slot.status = 'Tersedia'
                slot.nama_donatur = None
                slot.no_hp_donatur = None
                slot.keterangan_donatur = None
                db.session.commit()
                flash('Slot berhasil ditandai sebagai "Tersedia".', 'success')
            else:
                flash('Slot tidak ditemukan.', 'danger')

        elif action == 'mark_done':
            slot_id = request.form.get('slot_id')
            slot = DonasiYasinan.query.get(slot_id)
            if slot:
                slot.status = 'Selesai'
                db.session.commit()
                flash('Slot berhasil ditandai sebagai "Selesai".', 'success')
            else:
                flash('Slot tidak ditemukan.', 'danger')
        
        elif action == 'delete':
            slot_id = request.form.get('slot_id')
            slot = DonasiYasinan.query.get(slot_id)
            if slot:
                db.session.delete(slot)
                db.session.commit()
                flash('Slot berhasil dihapus.', 'success')
            else:
                flash('Slot tidak ditemukan.', 'danger')

        return redirect(url_for('kelola_donasi_yasinan'))

    all_slots = DonasiYasinan.query.order_by(DonasiYasinan.tanggal_yasinan.asc()).all()
    return render_template('kelola_donasi_yasinan.html', all_slots=all_slots)


# --- Inisialisasi Aplikasi ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database dan tabel telah dibuat/diperbarui.")
    app.run(debug=True)
