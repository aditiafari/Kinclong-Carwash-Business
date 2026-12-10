import os
from datetime import date, timedelta
from functools import wraps
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ganti-kunci-rahasia-ini")
DB = dict(host=os.environ.get("DB_HOST", "localhost"), user=os.environ.get("DB_USER", "root"),
          password=os.environ.get("DB_PASS", ""), database="carwash_db")
app.jinja_env.filters["uang"] = lambda v: "Rp " + f"{int(v or 0):,}".replace(",", ".")

def connect():
    return mysql.connector.connect(**DB)

def q(sql, args=(), one=False, commit=False):
    """SELECT -> list of dict. commit=True (INSERT/UPDATE/DELETE) -> id baru atau jumlah baris."""
    con = connect(); cur = con.cursor(dictionary=True)
    try:
        cur.execute(sql, args)
        if commit:
            con.commit(); return cur.lastrowid or cur.rowcount
        rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows
    finally:
        cur.close(); con.close()

AKTIF = ["aktif", "nonaktif"]
FK = lambda tb, i, l: ("fk", tb, i, l)
# Konfigurasi CRUD umum: field = (kolom, label, tipe). Tipe: text|number|date|list pilihan|FK(...)
T = {
    "pelanggan": dict(table="pelanggan", pk="id_pelanggan", title="Pelanggan", nullable=["no_hp"], fields=[
        ("nama", "Nama", "text"), ("no_hp", "No HP", "text"), ("tanggal_daftar", "Tanggal Daftar", "date")]),
    "membership": dict(table="membership", pk="id_membership", title="Membership", fields=[
        ("nama_membership", "Nama Membership", "text"),
        ("id_paket", "Paket Layanan (gratis selama membership aktif)", FK("paket_layanan", "id_paket", "nama_paket")),
        ("harga", "Biaya Membership (Rp)", "number"), ("durasi_hari", "Durasi (hari, mis. 30)", "number")]),
    "ukuran": dict(table="ukuran_kendaraan", pk="id_ukuran", title="Ukuran Kendaraan", nullable=["keterangan", "volume_maks"], fields=[
        ("nama_ukuran", "Nama Ukuran", "text"), ("keterangan", "Keterangan", "text"),
        ("volume_min", "Volume Minimum (termasuk)", "number"), ("volume_maks", "Volume Maksimum (tidak termasuk, kosong = tanpa batas)", "number"),
        ("harga_dasar", "Harga Dasar (Rp)", "number")]),
    "kendaraan": dict(table="kendaraan", pk="id_kendaraan", title="Kendaraan", auto=["id_ukuran"], fields=[
        ("id_pelanggan", "Pemilik", FK("pelanggan", "id_pelanggan", "nama")),
        ("plat_nomor", "Plat Nomor", "text"), ("volume", "Volume", "number"),
        ("id_ukuran", "Ukuran (otomatis dari volume)", FK("ukuran_kendaraan", "id_ukuran", "nama_ukuran"))]),
    "anggota": dict(table="anggota_membership", pk="id_anggota", title="Anggota Membership", nullable=["tanggal_berakhir"], locked=["id_kendaraan"], fields=[
        ("id_membership", "Membership", FK("membership", "id_membership", "nama_membership")),
        ("id_kendaraan", "Kendaraan (tidak bisa diganti setelah didaftarkan)", FK("kendaraan", "id_kendaraan", "plat_nomor")),
        ("tanggal_mulai", "Tanggal Mulai", "date"),
        ("tanggal_berakhir", "Tanggal Berakhir (kosong = otomatis dari durasi)", "date"),
        ("status", "Status", ["aktif", "nonaktif", "berakhir"])]),
    "karyawan": dict(table="karyawan", pk="id_karyawan", title="Karyawan", nullable=["no_hp"], fields=[
        ("nama", "Nama", "text"), ("no_hp", "No HP", "text"), ("peran", "Peran", ["kasir", "pencuci", "manajer"]),
        ("tanggal_masuk", "Tanggal Masuk", "date"), ("status_kerja", "Status", AKTIF)]),
    "jenis": dict(table="jenis_layanan", pk="id_jenis", title="Jenis Layanan", fields=[
        ("nama_jenis", "Nama Jenis", "text"), ("waktu_bayar", "Waktu Bayar", ["di_awal", "di_akhir"]),
        ("syarat_kunjungan_gratis", "Syarat Kunjungan Gratis (0 = tanpa program)", "number")]),
    "paket": dict(table="paket_layanan", pk="id_paket", title="Paket Layanan", nullable=["deskripsi"], fields=[
        ("id_jenis", "Jenis", FK("jenis_layanan", "id_jenis", "nama_jenis")), ("nama_paket", "Nama Paket", "text"),
        ("deskripsi", "Deskripsi", "text"), ("status_paket", "Status", AKTIF)]),
    "bahan": dict(table="bahan", pk="id_bahan", title="Bahan", fields=[
        ("nama_bahan", "Nama Bahan", "text"), ("satuan", "Satuan", "text"), ("stok", "Stok", "number"),
        ("stok_minimum", "Stok Minimum", "number")]),
}

def login_required(f):
    @wraps(f)
    def w(*a, **k):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*a, **k)
    return w

@app.before_request
def ensure_admin():
    """Buat akun admin/admin123 otomatis kalau tabel pengguna kosong."""
    if not hasattr(app, "_admin_ok"):
        if not q("SELECT 1 FROM pengguna LIMIT 1"):
            q("INSERT INTO pengguna(u_username,u_password,u_peran) VALUES('admin',%s,'admin')",
              (generate_password_hash("admin123"),), commit=True)
        app._admin_ok = True

@app.context_processor
def inject():
    return dict(T=T)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = q("SELECT * FROM pengguna WHERE u_username=%s", (request.form["username"],), one=True)
        if u and check_password_hash(u["u_password"], request.form["password"]):
            session["user"] = u["u_username"]; session["peran"] = u["u_peran"]
            return redirect(url_for("index"))
        flash("Username atau password salah.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@login_required
def index():
    s = dict(
        pelanggan=q("SELECT COUNT(*) n FROM pelanggan", one=True)["n"],
        hari_ini=q("SELECT COUNT(*) n FROM transaksi WHERE DATE(tanggal_pesan)=CURDATE()", one=True)["n"],
        belum_bayar=q("""SELECT COUNT(*) n FROM transaksi t WHERE t.status<>'batal'
                         AND NOT EXISTS (SELECT 1 FROM pembayaran p WHERE p.id_transaksi=t.id_transaksi)""", one=True)["n"],
        omzet=q("SELECT COALESCE(SUM(jumlah_bayar),0) n FROM pembayaran", one=True)["n"])
    menipis = q("SELECT nama_bahan,stok,stok_minimum,satuan FROM bahan WHERE stok<=stok_minimum")
    return render_template("index.html", s=s, menipis=menipis)

# ---------- CRUD umum ----------
def prep(cfg):
    out = []
    for col, label, typ in cfg["fields"]:
        f = dict(col=col, label=label, kind=typ if isinstance(typ, str) else "select", opts=[])
        if isinstance(typ, list):
            f["opts"] = [(o, o) for o in typ]
        elif isinstance(typ, tuple):
            _, tb, idc, lc = typ
            f["opts"] = [(r[idc], f"{r[idc]} - {r[lc]}") for r in q(f"SELECT {idc},{lc} FROM {tb}")]
        out.append(f)
    return out

@app.route("/t/<key>")
@login_required
def tlist(key):
    cfg = T[key]; fields = prep(cfg)
    if key == "anggota":  # tandai keanggotaan yang sudah lewat masa berlaku
        q("UPDATE anggota_membership SET status='berakhir' WHERE status='aktif' AND tanggal_berakhir<CURDATE()", commit=True)
    cari = request.args.get("cari", "").strip()
    cols = [cfg["pk"]] + [f["col"] for f in fields]
    where, args = "", []
    if cari:
        where = " WHERE CONCAT_WS(' ',%s) LIKE %%s" % ",".join(cols)
        args = [f"%{cari}%"]
    rows = q(f"SELECT * FROM {cfg['table']}{where} ORDER BY {cfg['pk']}", args)
    cells = [[dict(f["opts"]).get(r[f["col"]], r[f["col"]]) if f["kind"] == "select" else r[f["col"]]
              for f in fields] for r in rows]
    return render_template("list.html", key=key, cfg=cfg, fields=fields, rows=zip(rows, cells), cari=cari)

@app.route("/t/<key>/baru", methods=["GET", "POST"])
@app.route("/t/<key>/<int:rid>/ubah", methods=["GET", "POST"])
@login_required
def tform(key, rid=None):
    cfg = T[key]; fields = prep(cfg)
    row = q(f"SELECT * FROM {cfg['table']} WHERE {cfg['pk']}=%s", (rid,), one=True) if rid else {}
    if request.method == "POST":
        cols = [f["col"] for f in fields]
        vals = [request.form.get(c) or None for c in cols]
        if key == "anggota":
            if rid:   # kendaraan yang sudah didaftarkan tidak bisa diganti
                vals[cols.index("id_kendaraan")] = row["id_kendaraan"]
            if not request.form.get("tanggal_berakhir"):
                m = q("SELECT durasi_hari d FROM membership WHERE id_membership=%s", (request.form["id_membership"],), one=True)
                vals[cols.index("tanggal_berakhir")] = date.fromisoformat(request.form["tanggal_mulai"]) + timedelta(days=m["d"])
        if key == "kendaraan":   # ukuran ditentukan otomatis dari volume
            vol = vals[cols.index("volume")]
            u = q("""SELECT id_ukuran FROM ukuran_kendaraan WHERE %s>=volume_min AND (volume_maks IS NULL OR %s<volume_maks)
                     ORDER BY volume_min DESC LIMIT 1""", (vol, vol), one=True) if vol else None
            if u:
                vals[cols.index("id_ukuran")] = u["id_ukuran"]
            else:
                flash("Volume tidak cocok dengan kategori ukuran manapun (atur batasnya di menu Ukuran Kendaraan).")
                return render_template("form.html", key=key, cfg=cfg, fields=fields, row=dict(zip(cols, vals)), today=date.today(), edit=bool(rid))
        try:
            if rid:
                q(f"UPDATE {cfg['table']} SET {','.join(c + '=%s' for c in cols)} WHERE {cfg['pk']}=%s", vals + [rid], commit=True)
            else:
                q(f"INSERT INTO {cfg['table']}({','.join(cols)}) VALUES({','.join(['%s'] * len(cols))})", vals, commit=True)
            return redirect(url_for("tlist", key=key))
        except mysql.connector.Error as e:
            flash(f"Gagal menyimpan: {e.msg}")
            row = dict(zip(cols, vals))
    return render_template("form.html", key=key, cfg=cfg, fields=fields, row=row, today=date.today(), edit=bool(rid))

@app.route("/t/<key>/<int:rid>/hapus", methods=["POST"])
@login_required
def tdelete(key, rid):
    cfg = T[key]
    try:
        q(f"DELETE FROM {cfg['table']} WHERE {cfg['pk']}=%s", (rid,), commit=True)
    except mysql.connector.Error:
        flash("Data tidak bisa dihapus karena masih dipakai tabel lain.")
    return redirect(url_for("tlist", key=key))

# ---------- Transaksi ----------
@app.route("/transaksi")
@login_required
def transaksi():
    cari = request.args.get("cari", "").strip(); st = request.args.get("status", "")
    rows = q("""SELECT t.*, p.nama, k.plat_nomor, pk.nama_paket,
                (SELECT jumlah_bayar FROM pembayaran b WHERE b.id_transaksi=t.id_transaksi) bayar
                FROM transaksi t JOIN kendaraan k ON k.id_kendaraan=t.id_kendaraan
                JOIN pelanggan p ON p.id_pelanggan=k.id_pelanggan JOIN paket_layanan pk ON pk.id_paket=t.id_paket
                WHERE CONCAT_WS(' ',t.id_transaksi,p.nama,k.plat_nomor) LIKE %s
                AND (%s='' OR t.status=%s) ORDER BY t.id_transaksi DESC""", (f"%{cari}%", st, st))
    return render_template("transaksi.html", rows=rows, cari=cari, st=st)

@app.route("/transaksi/baru", methods=["GET", "POST"])
@login_required
def transaksi_baru():
    if request.method == "POST":
        f = request.form
        kd = q("""SELECT k.id_ukuran,k.id_pelanggan,u.harga_dasar FROM kendaraan k
                 JOIN ukuran_kendaraan u ON u.id_ukuran=k.id_ukuran WHERE k.id_kendaraan=%s""", (f["kendaraan"],), one=True)
        tr = q("SELECT harga FROM tarif WHERE id_paket=%s AND id_ukuran=%s", (f["paket"], kd["id_ukuran"]), one=True)
        if not tr:
            flash("Tarif untuk paket dan ukuran kendaraan ini belum diisi (menu Tarif).")
        elif not q("SELECT 1 FROM karyawan WHERE id_karyawan=%s AND peran='kasir'", (f["kasir"],), one=True):
            flash("Kasir harus karyawan berperan kasir.")
        else:
            aktif = """FROM anggota_membership a JOIN membership m ON m.id_membership=a.id_membership
                       JOIN kendaraan k ON k.id_kendaraan=a.id_kendaraan
                       WHERE a.status='aktif' AND a.tanggal_berakhir>=CURDATE()"""
            # benefit hanya berlaku untuk kendaraan yang didaftarkan di membership itu
            benefit = q("SELECT 1 " + aktif + " AND a.id_kendaraan=%s AND m.id_paket=%s", (f["kendaraan"], f["paket"]), one=True)
            mb = q("SELECT 1 " + aktif + " AND k.id_pelanggan=%s", (kd["id_pelanggan"],), one=True)
            j = q("""SELECT j.id_jenis, j.syarat_kunjungan_gratis s FROM paket_layanan p
                     JOIN jenis_layanan j ON j.id_jenis=p.id_jenis WHERE p.id_paket=%s""", (f["paket"],), one=True)
            gratis = bool(benefit)   # benefit membership: paket ini gratis selama membership aktif
            if j["s"] > 0 and mb:
                n = q("""SELECT COUNT(*) n FROM transaksi t JOIN kendaraan k ON k.id_kendaraan=t.id_kendaraan
                         JOIN paket_layanan p ON p.id_paket=t.id_paket
                         WHERE k.id_pelanggan=%s AND p.id_jenis=%s AND t.status='selesai'""",
                      (kd["id_pelanggan"], j["id_jenis"]), one=True)["n"]
                gratis = gratis or (n + 1) % (j["s"] + 1) == 0   # syarat 5 -> kunjungan ke-6 gratis
            tid = q("INSERT INTO transaksi(id_kendaraan,id_paket,id_kasir,tanggal_pesan,harga_dasar,harga_paket,harga,is_gratis) VALUES(%s,%s,%s,NOW(),%s,%s,%s,%s)",
                    (f["kendaraan"], f["paket"], f["kasir"], 0 if gratis else kd["harga_dasar"], 0 if gratis else tr["harga"],
                     0 if gratis else kd["harga_dasar"] + tr["harga"], gratis), commit=True)
            if gratis:
                flash("Gratis untuk member! (layanan tambahan tetap dikenakan biaya)", "ok")
            return redirect(url_for("tdetail", tid=tid))
    return render_template("transaksi_baru.html",
        kendaraan=q("SELECT k.id_kendaraan,k.plat_nomor,p.nama FROM kendaraan k JOIN pelanggan p ON p.id_pelanggan=k.id_pelanggan"),
        paket=q("SELECT p.id_paket,p.nama_paket,j.nama_jenis FROM paket_layanan p JOIN jenis_layanan j ON j.id_jenis=p.id_jenis WHERE p.status_paket='aktif'"),
        kasir=q("SELECT id_karyawan,nama FROM karyawan WHERE peran='kasir' AND status_kerja='aktif'"))

def hitung_total(tid):
    """Total = harga dasar + harga paket + semua layanan tambahan."""
    q("""UPDATE transaksi SET harga=harga_dasar+harga_paket+
         COALESCE((SELECT SUM(harga) FROM layanan_tambahan WHERE id_transaksi=%s),0) WHERE id_transaksi=%s""", (tid, tid), commit=True)

def ambil_transaksi(tid):
    return q("""SELECT t.*, p.nama, k.plat_nomor, k.volume, u.nama_ukuran, pk.nama_paket, kr.nama kasir FROM transaksi t
                JOIN kendaraan k ON k.id_kendaraan=t.id_kendaraan JOIN pelanggan p ON p.id_pelanggan=k.id_pelanggan
                JOIN ukuran_kendaraan u ON u.id_ukuran=k.id_ukuran JOIN paket_layanan pk ON pk.id_paket=t.id_paket JOIN karyawan kr ON kr.id_karyawan=t.id_kasir
                WHERE t.id_transaksi=%s""", (tid,), one=True)

@app.route("/transaksi/<int:tid>")
@login_required
def tdetail(tid):
    t = ambil_transaksi(tid)
    if not t:
        return redirect(url_for("transaksi"))
    return render_template("transaksi_detail.html", t=t,
        tugas=q("SELECT pn.*, kr.nama FROM penugasan pn JOIN karyawan kr ON kr.id_karyawan=pn.id_karyawan WHERE pn.id_transaksi=%s", (tid,)),
        pakai=q("SELECT pb.*, b.nama_bahan, b.satuan FROM pemakaian_bahan pb JOIN bahan b ON b.id_bahan=pb.id_bahan WHERE pb.id_transaksi=%s", (tid,)),
        bayar=q("SELECT * FROM pembayaran WHERE id_transaksi=%s", (tid,), one=True),
        tambahan=q("""SELECT lt.*, pk.nama_paket, j.nama_jenis FROM layanan_tambahan lt JOIN paket_layanan pk ON pk.id_paket=lt.id_paket
                      JOIN jenis_layanan j ON j.id_jenis=pk.id_jenis WHERE lt.id_transaksi=%s""", (tid,)),
        paket_tambahan=q("""SELECT p.id_paket,p.nama_paket,j.nama_jenis FROM paket_layanan p JOIN jenis_layanan j ON j.id_jenis=p.id_jenis
                            WHERE p.status_paket='aktif' AND p.id_paket<>%s""", (t["id_paket"],)),
        karyawan=q("SELECT id_karyawan,nama,peran FROM karyawan WHERE status_kerja='aktif'"),
        bahan=q("SELECT id_bahan,nama_bahan,satuan,stok FROM bahan"))

@app.route("/transaksi/<int:tid>/<aksi>", methods=["POST"])
@app.route("/transaksi/<int:tid>/<aksi>/<int:ref>", methods=["POST"])
@login_required
def taksi(tid, aksi, ref=None):
    f = request.form
    try:
        if aksi == "status":
            s = f["status"]
            extra = {"diproses": ", waktu_mulai=COALESCE(waktu_mulai,NOW())",
                     "selesai": ", waktu_mulai=COALESCE(waktu_mulai,NOW()), waktu_selesai=NOW()"}.get(s, "")
            q(f"UPDATE transaksi SET status=%s{extra} WHERE id_transaksi=%s", (s, tid), commit=True)
        elif aksi == "tugas":
            q("INSERT INTO penugasan(id_transaksi,id_karyawan,tugas) VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE tugas=VALUES(tugas)",
              (tid, f["karyawan"], f["tugas"]), commit=True)
        elif aksi == "hapus-tugas":
            q("DELETE FROM penugasan WHERE id_transaksi=%s AND id_karyawan=%s", (tid, ref), commit=True)
        elif aksi == "bahan":
            jml = float(f["jumlah"])
            if jml <= 0 or q("UPDATE bahan SET stok=stok-%s WHERE id_bahan=%s AND stok>=%s", (jml, f["bahan"], jml), commit=True) == 0:
                flash("Stok tidak cukup atau jumlah tidak valid.")
            else:
                q("INSERT INTO pemakaian_bahan(id_transaksi,id_bahan,jumlah) VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE jumlah=jumlah+VALUES(jumlah)",
                  (tid, f["bahan"], jml), commit=True)
        elif aksi == "hapus-bahan":
            r = q("SELECT jumlah FROM pemakaian_bahan WHERE id_transaksi=%s AND id_bahan=%s", (tid, ref), one=True)
            if r:
                q("UPDATE bahan SET stok=stok+%s WHERE id_bahan=%s", (r["jumlah"], ref), commit=True)
                q("DELETE FROM pemakaian_bahan WHERE id_transaksi=%s AND id_bahan=%s", (tid, ref), commit=True)
        elif aksi in ("tambahan", "hapus-tambahan"):
            if q("SELECT 1 FROM pembayaran WHERE id_transaksi=%s", (tid,), one=True):
                flash("Transaksi sudah dibayar, layanan tambahan tidak bisa diubah.")
            elif aksi == "hapus-tambahan":
                q("DELETE FROM layanan_tambahan WHERE id_transaksi=%s AND id_paket=%s", (tid, ref), commit=True)
                hitung_total(tid)
            else:
                h = q("""SELECT tf.harga FROM tarif tf JOIN kendaraan k ON k.id_ukuran=tf.id_ukuran
                         JOIN transaksi t ON t.id_kendaraan=k.id_kendaraan
                         WHERE t.id_transaksi=%s AND tf.id_paket=%s""", (tid, f["paket"]), one=True)
                if not h:
                    flash("Tarif layanan ini untuk ukuran kendaraan belum diisi (menu Tarif).")
                else:
                    q("INSERT INTO layanan_tambahan(id_transaksi,id_paket,harga) VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE harga=VALUES(harga)",
                      (tid, f["paket"], h["harga"]), commit=True)
                    hitung_total(tid)
        elif aksi == "bayar":
            q("INSERT INTO pembayaran(id_transaksi,metode,jumlah_bayar,tanggal_bayar) VALUES(%s,%s,%s,NOW())",
              (tid, f["metode"], f["jumlah"]), commit=True)
            flash("Pembayaran dicatat.", "ok")
    except mysql.connector.Error as e:
        flash(f"Gagal: {e.msg}")
    return redirect(url_for("tdetail", tid=tid))

@app.route("/transaksi/<int:tid>/struk")
@login_required
def struk(tid):
    t = ambil_transaksi(tid)
    if not t:
        return redirect(url_for("transaksi"))
    tambahan = q("""SELECT lt.harga, pk.nama_paket, j.nama_jenis FROM layanan_tambahan lt JOIN paket_layanan pk ON pk.id_paket=lt.id_paket
                    JOIN jenis_layanan j ON j.id_jenis=pk.id_jenis WHERE lt.id_transaksi=%s""", (tid,))
    return render_template("struk.html", t=t, tambahan=tambahan)

# ---------- Tarif, bahan masuk, pembayaran ----------
@app.route("/tarif", methods=["GET", "POST"])
@login_required
def tarif():
    if request.method == "POST":
        f = request.form
        q("INSERT INTO tarif(id_paket,id_ukuran,harga) VALUES(%s,%s,%s) ON DUPLICATE KEY UPDATE harga=VALUES(harga)",
          (f["paket"], f["ukuran"], f["harga"]), commit=True)
        flash("Tarif disimpan.", "ok")
    return render_template("tarif.html",
        rows=q("""SELECT t.*, p.nama_paket, u.nama_ukuran FROM tarif t JOIN paket_layanan p ON p.id_paket=t.id_paket
                  JOIN ukuran_kendaraan u ON u.id_ukuran=t.id_ukuran ORDER BY p.nama_paket, u.id_ukuran"""),
        paket=q("SELECT id_paket,nama_paket FROM paket_layanan"), ukuran=q("SELECT id_ukuran,nama_ukuran FROM ukuran_kendaraan"))

@app.route("/tarif/<int:pid>/<int:uid>/hapus", methods=["POST"])
@login_required
def tarif_hapus(pid, uid):
    q("DELETE FROM tarif WHERE id_paket=%s AND id_ukuran=%s", (pid, uid), commit=True)
    return redirect(url_for("tarif"))

@app.route("/bahan-masuk", methods=["GET", "POST"])
@login_required
def bahan_masuk():
    if request.method == "POST":
        f = request.form
        if not q("SELECT 1 FROM karyawan WHERE id_karyawan=%s AND peran='manajer'", (f["manajer"],), one=True):
            flash("Penerima bahan harus karyawan berperan manajer.")
        else:
            try:
                q("INSERT INTO bahan_masuk(id_bahan,id_manajer,tanggal_masuk,jumlah,keterangan) VALUES(%s,%s,%s,%s,%s)",
                  (f["bahan"], f["manajer"], f["tanggal"], f["jumlah"], f.get("keterangan") or None), commit=True)
                q("UPDATE bahan SET stok=stok+%s WHERE id_bahan=%s", (f["jumlah"], f["bahan"]), commit=True)
                flash("Bahan masuk dicatat, stok bertambah.", "ok")
            except mysql.connector.Error as e:
                flash(f"Gagal: {e.msg}")
    return render_template("bahan_masuk.html", today=date.today(),
        rows=q("""SELECT m.*, b.nama_bahan, b.satuan, k.nama FROM bahan_masuk m JOIN bahan b ON b.id_bahan=m.id_bahan
                  JOIN karyawan k ON k.id_karyawan=m.id_manajer ORDER BY m.id_bahan_masuk DESC"""),
        bahan=q("SELECT id_bahan,nama_bahan,satuan FROM bahan"),
        manajer=q("SELECT id_karyawan,nama FROM karyawan WHERE peran='manajer' AND status_kerja='aktif'"))

@app.route("/pembayaran", methods=["GET", "POST"])
@login_required
def pembayaran():
    if request.method == "POST":   # pembayaran pembelian membership
        f = request.form
        try:
            q("INSERT INTO pembayaran(id_anggota,metode,jumlah_bayar,tanggal_bayar) VALUES(%s,%s,%s,NOW())",
              (f["membership"], f["metode"], f["jumlah"]), commit=True)
            flash("Pembayaran membership dicatat.", "ok")
        except mysql.connector.Error as e:
            flash(f"Gagal: {e.msg}")
    rows = q("""SELECT b.*, COALESCE(p1.nama,p2.nama) nama, m.nama_membership nm FROM pembayaran b
                LEFT JOIN transaksi t ON t.id_transaksi=b.id_transaksi
                LEFT JOIN kendaraan k ON k.id_kendaraan=t.id_kendaraan
                LEFT JOIN pelanggan p1 ON p1.id_pelanggan=k.id_pelanggan
                LEFT JOIN anggota_membership a ON a.id_anggota=b.id_anggota
                LEFT JOIN membership m ON m.id_membership=a.id_membership
                LEFT JOIN kendaraan k2 ON k2.id_kendaraan=a.id_kendaraan
                LEFT JOIN pelanggan p2 ON p2.id_pelanggan=k2.id_pelanggan ORDER BY b.id_pembayaran DESC""")
    members = q("""SELECT a.id_anggota, m.nama_membership, p.nama, k.plat_nomor, m.harga FROM anggota_membership a
                   JOIN membership m ON m.id_membership=a.id_membership JOIN kendaraan k ON k.id_kendaraan=a.id_kendaraan
                   JOIN pelanggan p ON p.id_pelanggan=k.id_pelanggan""")
    return render_template("pembayaran.html", rows=rows, members=members)

@app.route("/anggota/<int:aid>/perpanjang", methods=["POST"])
@login_required
def perpanjang(aid):
    """Perpanjang dari tanggal berakhir (kalau masih aktif) atau dari hari ini (kalau sudah lewat), lalu catat pembayaran."""
    m = q("""SELECT m.harga, m.durasi_hari FROM anggota_membership a
             JOIN membership m ON m.id_membership=a.id_membership WHERE a.id_anggota=%s""", (aid,), one=True)
    if m:
        q("""UPDATE anggota_membership SET tanggal_berakhir=DATE_ADD(GREATEST(tanggal_berakhir,CURDATE()),INTERVAL %s DAY),
             status='aktif' WHERE id_anggota=%s""", (m["durasi_hari"], aid), commit=True)
        q("INSERT INTO pembayaran(id_anggota,metode,jumlah_bayar,tanggal_bayar) VALUES(%s,%s,%s,NOW())",
          (aid, request.form.get("metode", "tunai"), m["harga"]), commit=True)
        flash("Keanggotaan diperpanjang dan pembayaran dicatat.", "ok")
    return redirect(url_for("tlist", key="anggota"))

# ---------- Akun & pengguna ----------
@app.route("/akun", methods=["GET", "POST"])
@login_required
def akun():
    if request.method == "POST":
        u = q("SELECT * FROM pengguna WHERE u_username=%s", (session["user"],), one=True)
        f = request.form
        if not check_password_hash(u["u_password"], f["lama"]):
            flash("Password lama salah.")
        elif len(f["baru"]) < 6 or f["baru"] != f["ulang"]:
            flash("Password baru minimal 6 karakter dan konfirmasi harus sama.")
        else:
            q("UPDATE pengguna SET u_password=%s WHERE u_id=%s", (generate_password_hash(f["baru"]), u["u_id"]), commit=True)
            flash("Password berhasil diganti.", "ok")
    return render_template("akun.html")

@app.route("/pengguna", methods=["GET", "POST"])
@login_required
def pengguna():
    if session.get("peran") != "admin":
        flash("Halaman ini hanya untuk admin.")
        return redirect(url_for("index"))
    if request.method == "POST":
        f = request.form
        try:
            q("INSERT INTO pengguna(u_username,u_password,u_peran) VALUES(%s,%s,%s)",
              (f["username"], generate_password_hash(f["password"]), f["peran"]), commit=True)
            flash("Pengguna ditambahkan.", "ok")
        except mysql.connector.Error:
            flash("Username sudah dipakai.")
    return render_template("pengguna.html", rows=q("SELECT u_id,u_username,u_peran FROM pengguna ORDER BY u_id"))

@app.route("/pengguna/<int:uid>/<aksi>", methods=["POST"])
@login_required
def pengguna_aksi(uid, aksi):
    if session.get("peran") != "admin":
        return redirect(url_for("index"))
    u = q("SELECT u_username FROM pengguna WHERE u_id=%s", (uid,), one=True)
    if aksi == "hapus" and u and u["u_username"] != session["user"]:
        q("DELETE FROM pengguna WHERE u_id=%s", (uid,), commit=True)
    elif aksi == "reset" and len(request.form["password"]) >= 6:
        q("UPDATE pengguna SET u_password=%s WHERE u_id=%s", (generate_password_hash(request.form["password"]), uid), commit=True)
        flash("Password direset.", "ok")
    else:
        flash("Tidak bisa diproses (akun sendiri tidak bisa dihapus, password minimal 6 karakter).")
    return redirect(url_for("pengguna"))

if __name__ == "__main__":
    app.run(debug=True)
