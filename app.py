import os
from datetime import date
from functools import wraps
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ganti-kunci-rahasia-ini")
DB = dict(host=os.environ.get("DB_HOST", "localhost"), user=os.environ.get("DB_USER", "root"),
          password=os.environ.get("DB_PASS", ""), database="carwash_db")

def connect():
    return mysql.connector.connect(**DB)

def q(sql, args=(), one=False, commit=False):
    """Jalankan query. SELECT -> list of dict; commit=True untuk INSERT/UPDATE/DELETE."""
    con = connect(); cur = con.cursor(dictionary=True)
    try:
        cur.execute(sql, args)
        if commit:
            con.commit(); return None
        rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows
    finally:
        cur.close(); con.close()

def new_id(prefix, table, pk):
    """Buat ID otomatis, mis. P0001 (total 5 karakter)."""
    last = q(f"SELECT MAX({pk}) m FROM {table}", one=True)["m"]
    n = int(last[len(prefix):]) + 1 if last else 1
    return prefix + str(n).zfill(5 - len(prefix))

AKTIF = ["aktif", "nonaktif"]
# Konfigurasi CRUD: tiap tabel cukup didaftarkan di sini.
# Tipe field: "text" | "number" | "date" | list (pilihan tetap) | ("fk", tabel, kolom_id, kolom_label)
T = {
    "pelanggan": dict(table="Pelanggan", pk="p_id", pre="P", title="Pelanggan", fields=[
        ("p_nama", "Nama", "text"), ("p_nomor_hp", "Nomor HP", "text"), ("p_tanggal_daftar", "Tanggal Daftar", "date")]),
    "kendaraan": dict(table="Kendaraan", pk="kd_id", pre="V", title="Kendaraan", fields=[
        ("kd_plat_nomor", "Plat Nomor", "text"), ("kd_jenis_kendaraan", "Jenis", "text"),
        ("kd_volume", "Volume", "number"), ("kd_pelanggan", "Pemilik", ("fk", "Pelanggan", "p_id", "p_nama"))]),
    "karyawan": dict(table="Karyawan", pk="k_id", pre="K", title="Karyawan", fields=[
        ("k_nama", "Nama", "text"), ("k_nomor_hp", "Nomor HP", "text"), ("k_tanggal_masuk", "Tanggal Masuk", "date"),
        ("k_jabatan", "Jabatan", "text"), ("k_status_kerja", "Status", AKTIF)]),
    "layanan": dict(table="Layanan", pk="l_id", pre="L", title="Layanan", fields=[
        ("l_nama_layanan", "Nama Layanan", "text"), ("l_deskripsi", "Deskripsi", "text"),
        ("l_tarif_layanan", "Tarif (Rp)", "number"), ("l_status_layanan", "Status", AKTIF)]),
    "paket": dict(table="Paket_Membership", pk="pm_id", pre="PK", title="Paket Membership", fields=[
        ("pm_nama", "Nama Paket", "text"), ("pm_harga", "Harga (Rp)", "number"),
        ("pm_durasi", "Durasi (hari)", "number"), ("pm_persen_diskon", "Diskon (%)", "number")]),
    "membership": dict(table="Membership", pk="m_id", pre="M", title="Membership", fields=[
        ("m_pelanggan", "Pelanggan", ("fk", "Pelanggan", "p_id", "p_nama")),
        ("m_paket_membership", "Paket", ("fk", "Paket_Membership", "pm_id", "pm_nama")),
        ("m_tanggal_mulai", "Mulai", "date"), ("m_tanggal_berakhir", "Berakhir", "date"),
        ("m_status", "Status", ["aktif", "nonaktif", "kedaluwarsa"])]),
    "pembayaran": dict(table="Pembayaran", pk="pb_id", pre="B", title="Pembayaran", nullable=["pb_cuci_kendaraan", "pb_membership", "pb_tanggal_bayar"], fields=[
        ("pb_cuci_kendaraan", "Pesanan Cuci", ("fk", "Cuci_Kendaraan", "c_id", "c_id")),
        ("pb_membership", "Membership", ("fk", "Membership", "m_id", "m_id")),
        ("pb_metode_pembayaran", "Metode", ["Tunai", "Transfer", "QRIS"]),
        ("pb_tanggal_bayar", "Tanggal Bayar", "date"),
        ("pb_status_pembayaran", "Status", ["belum_bayar", "lunas", "dibatalkan"])]),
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
    """Buat akun admin/admin123 otomatis kalau tabel Pengguna masih kosong."""
    if not hasattr(app, "_admin_ok"):
        if not q("SELECT 1 FROM Pengguna LIMIT 1"):
            q("INSERT INTO Pengguna(u_username,u_password,u_peran) VALUES('admin',%s,'admin')",
              (generate_password_hash("admin123"),), commit=True)
        app._admin_ok = True

@app.context_processor
def inject():
    return dict(T=T)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = q("SELECT * FROM Pengguna WHERE u_username=%s", (request.form["username"],), one=True)
        if u and check_password_hash(u["u_password"], request.form["password"]):
            session["user"] = u["u_username"]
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
        pelanggan=q("SELECT COUNT(*) n FROM Pelanggan", one=True)["n"],
        hari_ini=q("SELECT COUNT(*) n FROM Cuci_Kendaraan WHERE c_tanggal_pesan=CURDATE()", one=True)["n"],
        belum_bayar=q("SELECT COUNT(*) n FROM Pembayaran WHERE pb_status_pembayaran='belum_bayar'", one=True)["n"],
        omzet=q("""SELECT COALESCE(SUM(c.c_total_harga),0) n FROM Cuci_Kendaraan c
                   JOIN Pembayaran b ON b.pb_cuci_kendaraan=c.c_id
                   WHERE b.pb_status_pembayaran='lunas'""", one=True)["n"])
    return render_template("index.html", s=s)

# ---------- CRUD umum ----------
def prep(cfg):
    out = []
    for col, label, typ in cfg["fields"]:
        f = dict(col=col, label=label, kind=typ if isinstance(typ, str) else "select", opts=[])
        if isinstance(typ, list):
            f["opts"] = [(o, o) for o in typ]
        elif isinstance(typ, tuple):
            _, tb, idc, lc = typ
            f["opts"] = [(r[idc], r[idc] if idc == lc else f"{r[idc]} - {r[lc]}") for r in q(f"SELECT {idc},{lc} FROM {tb}")]
        if col in cfg.get("nullable", []):
            f["opts"] = [("", "-")] + f["opts"] if f["kind"] == "select" else f["opts"]
        out.append(f)
    return out

@app.route("/t/<key>")
@login_required
def tlist(key):
    cfg = T[key]; fields = prep(cfg)
    rows = q(f"SELECT * FROM {cfg['table']} ORDER BY {cfg['pk']}")
    cells = [[dict(f["opts"]).get(r[f["col"]], r[f["col"]]) if f["kind"] == "select" else r[f["col"]]
              for f in fields] for r in rows]
    return render_template("list.html", key=key, cfg=cfg, fields=fields, rows=zip(rows, cells))

@app.route("/t/<key>/baru", methods=["GET", "POST"])
@app.route("/t/<key>/<rid>/ubah", methods=["GET", "POST"])
@login_required
def tform(key, rid=None):
    cfg = T[key]; fields = prep(cfg)
    row = q(f"SELECT * FROM {cfg['table']} WHERE {cfg['pk']}=%s", (rid,), one=True) if rid else {}
    if request.method == "POST":
        vals = [request.form.get(f["col"]) or None for f in fields]
        cols = [f["col"] for f in fields]
        try:
            if rid:
                q(f"UPDATE {cfg['table']} SET {','.join(c + '=%s' for c in cols)} WHERE {cfg['pk']}=%s", vals + [rid], commit=True)
            else:
                nid = new_id(cfg["pre"], cfg["table"], cfg["pk"])
                q(f"INSERT INTO {cfg['table']}({cfg['pk']},{','.join(cols)}) VALUES(%s,{','.join(['%s'] * len(cols))})", [nid] + vals, commit=True)
            return redirect(url_for("tlist", key=key))
        except mysql.connector.Error as e:
            flash(f"Gagal menyimpan: {e.msg}")
            row = dict(zip(cols, vals))
    return render_template("form.html", key=key, cfg=cfg, fields=fields, row=row, today=date.today())

@app.route("/t/<key>/<rid>/hapus", methods=["POST"])
@login_required
def tdelete(key, rid):
    cfg = T[key]
    try:
        q(f"DELETE FROM {cfg['table']} WHERE {cfg['pk']}=%s", (rid,), commit=True)
    except mysql.connector.Error:
        flash("Data tidak bisa dihapus karena masih dipakai tabel lain.")
    return redirect(url_for("tlist", key=key))

# ---------- Pesanan Cuci (khusus) ----------
@app.route("/cuci")
@login_required
def cuci():
    rows = q("""SELECT c.*, k.kd_plat_nomor, p.p_nama,
                (SELECT GROUP_CONCAT(l.l_nama_layanan SEPARATOR ', ') FROM Detail_Cuci d
                   JOIN Layanan l ON l.l_id=d.dc_layanan WHERE d.dc_cuci=c.c_id) layanan,
                (SELECT b.pb_status_pembayaran FROM Pembayaran b WHERE b.pb_cuci_kendaraan=c.c_id LIMIT 1) bayar
                FROM Cuci_Kendaraan c JOIN Kendaraan k ON k.kd_id=c.c_kendaraan
                JOIN Pelanggan p ON p.p_id=k.kd_pelanggan ORDER BY c.c_id DESC""")
    return render_template("cuci.html", rows=rows)

@app.route("/cuci/baru", methods=["GET", "POST"])
@login_required
def cuci_baru():
    if request.method == "POST":
        ids = request.form.getlist("layanan")
        if not ids:
            flash("Pilih minimal satu layanan.")
        else:
            con = connect(); cur = con.cursor(dictionary=True)
            try:
                cur.execute(f"SELECT l_id,l_tarif_layanan FROM Layanan WHERE l_id IN ({','.join(['%s'] * len(ids))})", ids)
                items = cur.fetchall()
                layanan = sum(i["l_tarif_layanan"] for i in items)
                dasar = int(request.form.get("harga_dasar") or 0)
                mid = request.form.get("membership") or None
                diskon = 0
                if mid:
                    cur.execute("""SELECT p.pm_persen_diskon d FROM Membership m JOIN Paket_Membership p
                                   ON p.pm_id=m.m_paket_membership WHERE m.m_id=%s AND m.m_status='aktif'""", (mid,))
                    r = cur.fetchone(); diskon = float(r["d"]) if r else 0
                total = round((dasar + layanan) * (1 - diskon / 100))
                cur.execute("SELECT MAX(c_id) m FROM Cuci_Kendaraan"); last = cur.fetchone()["m"]
                cid = "C" + str((int(last[1:]) if last else 0) + 1).zfill(4)
                cur.execute("SELECT MAX(pb_id) m FROM Pembayaran"); last = cur.fetchone()["m"]
                bid = "B" + str((int(last[1:]) if last else 0) + 1).zfill(4)
                cur.execute("""INSERT INTO Cuci_Kendaraan(c_id,c_tanggal_pesan,c_harga_dasar,c_harga_layanan,c_persen_diskon,
                               c_total_harga,c_kendaraan,c_membership,c_karyawan) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (cid, request.form["tanggal"], dasar, layanan, diskon, total,
                             request.form["kendaraan"], mid, request.form["karyawan"]))
                for i in items:
                    cur.execute("INSERT INTO Detail_Cuci(dc_cuci,dc_layanan,dc_harga) VALUES(%s,%s,%s)",
                                (cid, i["l_id"], i["l_tarif_layanan"]))
                cur.execute("INSERT INTO Pembayaran(pb_id,pb_metode_pembayaran,pb_cuci_kendaraan) VALUES(%s,'Tunai',%s)", (bid, cid))
                con.commit()
                return redirect(url_for("cuci"))
            except mysql.connector.Error as e:
                con.rollback(); flash(f"Gagal menyimpan: {e.msg}")
            finally:
                cur.close(); con.close()
    return render_template("cuci_baru.html", today=date.today(),
        kendaraan=q("SELECT k.kd_id,k.kd_plat_nomor,p.p_nama FROM Kendaraan k JOIN Pelanggan p ON p.p_id=k.kd_pelanggan"),
        karyawan=q("SELECT k_id,k_nama FROM Karyawan WHERE k_status_kerja='aktif'"),
        layanan=q("SELECT * FROM Layanan WHERE l_status_layanan='aktif'"),
        membership=q("SELECT m.m_id,p.p_nama,pk.pm_nama,pk.pm_persen_diskon FROM Membership m JOIN Pelanggan p ON p.p_id=m.m_pelanggan JOIN Paket_Membership pk ON pk.pm_id=m.m_paket_membership WHERE m.m_status='aktif'"))

@app.route("/cuci/<cid>/status", methods=["POST"])
@login_required
def cuci_status(cid):
    q("UPDATE Cuci_Kendaraan SET c_status_pemesanan=%s WHERE c_id=%s", (request.form["status"], cid), commit=True)
    return redirect(url_for("cuci"))

if __name__ == "__main__":
    app.run(debug=True)
