from werkzeug.security import check_password_hash
import os
import ssl
from pathlib import Path
from datetime import date, datetime, time, timedelta
from functools import wraps

import click
from dotenv import load_dotenv

from flask import (
    Flask, abort, flash, redirect, render_template,
    request, session, url_for, send_from_directory
)

from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect, CSRFError

from sqlalchemy import or_, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)


ROOT = Path(__file__).resolve().parent

db = SQLAlchemy()
csrf = CSRFProtect()


# ==========================================
# MODEL PENGGUNA
# ==========================================

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    nim = db.Column(db.String(30), unique=True, nullable=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)


# ==========================================
# MODEL RUANGAN
# ==========================================

class Room(db.Model):
    __tablename__ = "rooms"

    id = db.Column(db.Integer, primary_key=True)
    kode_ruangan = db.Column(db.String(30), unique=True, nullable=False)
    nama_ruangan = db.Column(db.String(100), nullable=False)
    kapasitas = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="kosong", nullable=False)


# ==========================================
# MODEL JADWAL
# ==========================================

class Schedule(db.Model):
    __tablename__ = "schedules"

    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    dosen_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    mata_kuliah = db.Column(db.String(100), nullable=False)
    kelas = db.Column(db.String(50), nullable=False)

    tanggal = db.Column(db.Date, nullable=False)
    waktu_mulai = db.Column(db.Time, nullable=False)
    waktu_selesai = db.Column(db.Time, nullable=False)

    ruangan = db.relationship("Room", backref="jadwal")
    dosen = db.relationship("User", backref="jadwal_mengajar")


# ==========================================
# MODEL PEMINJAMAN
# ==========================================

class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)

    tanggal = db.Column(db.Date, nullable=False)
    waktu_mulai = db.Column(db.Time, nullable=False)
    waktu_selesai = db.Column(db.Time, nullable=False)

    keperluan = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default="menunggu", nullable=False)
    alasan_penolakan = db.Column(db.Text, nullable=True)

    mahasiswa = db.relationship("User", backref="bookings")
    ruangan = db.relationship("Room", backref="bookings")


# ==========================================
# MODEL PENGGUNAAN RUANGAN
# ==========================================

class RoomUsage(db.Model):
    __tablename__ = "room_usages"

    id = db.Column(db.Integer, primary_key=True)

    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    check_in = db.Column(db.DateTime, nullable=False, default=datetime.now)
    check_out = db.Column(db.DateTime, nullable=True)

    ruangan = db.relationship("Room", backref="penggunaan")
    pengguna = db.relationship("User", backref="penggunaan")


# ==========================================
# MODEL NOTIFIKASI
# ==========================================

class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    pesan = db.Column(db.String(255), nullable=False)
    dibuat_pada = db.Column(db.DateTime, default=datetime.now)

    pengguna = db.relationship("User", backref="notifications")


# ==========================================
# PEMERIKSAAN LOGIN
# ==========================================

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped


# ==========================================
# PEMERIKSAAN HAK AKSES
# ==========================================

def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("login"))

            if session.get("role") != role:
                abort(403)

            return view(*args, **kwargs)

        return wrapped

    return decorator


# ==========================================
# APPLICATION FACTORY
# ==========================================

def create_app(test_config=None):

    load_dotenv(ROOT / ".env", override=False)

    app = Flask(__name__, static_folder=None)

    hosted = os.getenv("VERCEL") == "1"
    production = os.getenv("APP_ENV") == "production"

    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY"),

        SQLALCHEMY_DATABASE_URI=os.getenv(
            "DATABASE_URL", "sqlite:///classroom_booking.db"
        ),

        SQLALCHEMY_TRACK_MODIFICATIONS=False,

        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=hosted or production,

        PERMANENT_SESSION_LIFETIME=timedelta(hours=2),

        MAX_CONTENT_LENGTH=64 * 1024,
    )

    if test_config:
        app.config.update(test_config)

    if len(app.config.get("SECRET_KEY") or "") < 32:
        raise RuntimeError(
            "Jalankan configure.py terlebih dahulu."
        )

    backend = make_url(
        app.config["SQLALCHEMY_DATABASE_URI"]
    ).get_backend_name()

    if (hosted or production) and backend != "mysql":
        raise RuntimeError(
            "Deployment memerlukan MySQL eksternal."
        )

    if backend == "sqlite":

        Path(app.instance_path).mkdir(
            parents=True,
            exist_ok=True
        )

    elif backend == "mysql":

        args = {
            "connect_timeout": 10,
            "read_timeout": 10
        }

        if os.getenv("MYSQL_SSL") == "1":

            args["ssl"] = ssl.create_default_context(
                cafile=os.getenv("MYSQL_SSL_CA") or None
            )

        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "poolclass": NullPool,
            "connect_args": args
        }

    else:
        raise RuntimeError(
            "Pilih SQLite atau MySQL."
        )

    db.init_app(app)
    csrf.init_app(app)

        # ==========================================
    # CSS
    # ==========================================

    @app.get("/style.css")
    def stylesheet():
        if hosted:
            abort(404)

        return send_from_directory(ROOT / "public", "style.css")


    # ==========================================
    # LOGIN
    # ==========================================

    @app.route("/login", methods=["GET", "POST"])
    def login():

        if session.get("user_id"):
            return redirect(url_for("index"))

        if request.method == "POST":

            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            user = db.session.execute(
                db.select(User).where(User.username == username)
            ).scalar_one_or_none()

            if user and check_password_hash(
                user.password_hash, password
            ):

                session.clear()
                session["user_id"] = user.id
                session["nama"] = user.nama
                session["role"] = user.role
                session.permanent = True

                flash("Login berhasil.", "success")

                return redirect(url_for("index"))

            flash("Username atau password tidak sesuai.", "error")

        return render_template("login.html")


    # ==========================================
    # LOGOUT
    # ==========================================

    @app.post("/logout")
    @login_required
    def logout():

        session.clear()

        flash("Kamu berhasil logout.", "success")

        return redirect(url_for("login"))


    # ==========================================
    # DASHBOARD
    # ==========================================

    @app.get("/")
    @login_required
    def index():

        role = session.get("role")

        total_ruangan = db.session.scalar(
            db.select(db.func.count(Room.id))
        )

        total_jadwal = db.session.scalar(
            db.select(db.func.count(Schedule.id))
        )

        total_peminjaman = db.session.scalar(
            db.select(db.func.count(Booking.id))
        )

        if role == "admin":

            peminjaman_menunggu = db.session.scalar(
                db.select(db.func.count(Booking.id)).where(
                    Booking.status == "menunggu"
                )
            )

            ruangan = db.session.execute(
                db.select(Room).order_by(Room.nama_ruangan)
            ).scalars().all()

            peminjaman = db.session.execute(
                db.select(Booking).order_by(Booking.id.desc())
            ).scalars().all()

        else:

            peminjaman_menunggu = 0

            ruangan = db.session.execute(
                db.select(Room).order_by(Room.nama_ruangan)
            ).scalars().all()

            peminjaman = db.session.execute(
                db.select(Booking)
                .where(Booking.user_id == session["user_id"])
                .order_by(Booking.id.desc())
            ).scalars().all()

        return render_template(
            "dashboard.html",
            total_ruangan=total_ruangan,
            total_jadwal=total_jadwal,
            total_peminjaman=total_peminjaman,
            peminjaman_menunggu=peminjaman_menunggu,
            ruangan=ruangan,
            peminjaman=peminjaman,
            role=role
        )

        # ==========================================
    # DAFTAR RUANGAN
    # ==========================================

    @app.get("/ruangan")
    @login_required
    def daftar_ruangan():

        q = request.args.get("q", "").strip()[:100]

        query = db.select(Room)

        if q:
            query = query.where(
                Room.nama_ruangan.contains(q, autoescape=True)
                | Room.kode_ruangan.contains(q, autoescape=True)
            )

        ruangan = db.session.execute(
            query.order_by(Room.nama_ruangan)
        ).scalars().all()

        return render_template(
            "ruangan.html",
            ruangan=ruangan,
            q=q
        )


    # ==========================================
    # PENGAJUAN PEMINJAMAN
    # ==========================================

    @app.route("/peminjaman/new", methods=["GET", "POST"])
    @login_required
    @role_required("mahasiswa")
    def peminjaman_baru():

        ruangan = db.session.execute(
            db.select(Room).order_by(Room.nama_ruangan)
        ).scalars().all()

        if request.method == "POST":

            room_id = request.form.get("room_id", type=int)
            tanggal = request.form.get("tanggal", "")
            waktu_mulai = request.form.get("waktu_mulai", "")
            waktu_selesai = request.form.get("waktu_selesai", "")
            keperluan = request.form.get("keperluan", "").strip()

            # Validasi kelengkapan
            if not all([
                room_id,
                tanggal,
                waktu_mulai,
                waktu_selesai,
                keperluan
            ]):
                flash("Semua data wajib diisi.", "error")

                return render_template(
                    "peminjaman_form.html",
                    ruangan=ruangan
                ), 400

            # Validasi format tanggal dan waktu
            try:
                tanggal = date.fromisoformat(tanggal)
                waktu_mulai = time.fromisoformat(waktu_mulai)
                waktu_selesai = time.fromisoformat(waktu_selesai)

            except ValueError:
                flash("Format tanggal atau waktu tidak valid.", "error")

                return render_template(
                    "peminjaman_form.html",
                    ruangan=ruangan
                ), 400

            # Validasi urutan waktu
            if waktu_selesai <= waktu_mulai:
                flash(
                    "Waktu selesai harus setelah waktu mulai.",
                    "error"
                )

                return render_template(
                    "peminjaman_form.html",
                    ruangan=ruangan
                ), 400

            if tanggal < date.today():
                flash("Tanggal peminjaman tidak boleh di masa lalu.", "error")

                return render_template(
                    "peminjaman_form.html",
                    ruangan=ruangan
                ), 400

            if len(keperluan) > 255:
                flash("Keperluan maksimal 255 karakter.", "error")

                return render_template(
                    "peminjaman_form.html",
                    ruangan=ruangan
                ), 400

            room = db.session.get(Room, room_id)

            if not room:
                abort(404)

            # Validasi bentrok dengan jadwal kuliah
            bentrok_kuliah = db.session.execute(
                db.select(Schedule).where(
                    Schedule.room_id == room_id,
                    Schedule.tanggal == tanggal,
                    Schedule.waktu_mulai < waktu_selesai,
                    Schedule.waktu_selesai > waktu_mulai
                )
            ).scalars().first()

            if bentrok_kuliah:
                flash(
                    f"Ruangan bentrok dengan jadwal "
                    f"{bentrok_kuliah.mata_kuliah}.",
                    "error"
                )

                return render_template(
                    "peminjaman_form.html",
                    ruangan=ruangan
                ), 400

            # Validasi bentrok dengan peminjaman yang disetujui
            bentrok_booking = db.session.execute(
                db.select(Booking).where(
                    Booking.room_id == room_id,
                    Booking.tanggal == tanggal,
                    Booking.status == "disetujui",
                    Booking.waktu_mulai < waktu_selesai,
                    Booking.waktu_selesai > waktu_mulai
                )
            ).scalars().first()

            if bentrok_booking:
                flash(
                    "Ruangan sudah memiliki peminjaman pada waktu tersebut.",
                    "error"
                )

                return render_template(
                    "peminjaman_form.html",
                    ruangan=ruangan
                ), 400

            # Simpan pengajuan
            booking = Booking(
                user_id=session["user_id"],
                room_id=room_id,
                tanggal=tanggal,
                waktu_mulai=waktu_mulai,
                waktu_selesai=waktu_selesai,
                keperluan=keperluan,
                status="menunggu"
            )

            db.session.add(booking)
            db.session.commit()

            flash(
                "Pengajuan peminjaman berhasil dikirim.",
                "success"
            )

            return redirect(url_for("status_peminjaman"))

        return render_template(
            "peminjaman_form.html",
            ruangan=ruangan
        )


    # ==========================================
    # STATUS PEMINJAMAN
    # ==========================================

    @app.get("/peminjaman")
    @login_required
    def status_peminjaman():

        if session.get("role") == "admin":
            peminjaman = db.session.execute(
                db.select(Booking).order_by(Booking.id.desc())
            ).scalars().all()

        else:
            peminjaman = db.session.execute(
                db.select(Booking)
                .where(Booking.user_id == session["user_id"])
                .order_by(Booking.id.desc())
            ).scalars().all()

        return render_template(
            "peminjaman.html",
            peminjaman=peminjaman
        )


    # ==========================================
    # PERSETUJUAN DAN PENOLAKAN ADMIN
    # ==========================================

    @app.post("/admin/peminjaman/<int:booking_id>/proses")
    @login_required
    @role_required("admin")
    def proses_peminjaman(booking_id):

        booking = db.get_or_404(Booking, booking_id)

        if booking.status != "menunggu":
            flash(
                "Pengajuan ini sudah diproses sebelumnya.",
                "error"
            )

            return redirect(url_for("status_peminjaman"))

        keputusan = request.form.get("keputusan", "")
        alasan = request.form.get("alasan", "").strip()

        if keputusan not in ["setujui", "tolak"]:
            abort(400)

        # Penolakan wajib memiliki alasan
        if keputusan == "tolak":

            if not alasan:
                flash(
                    "Alasan penolakan wajib diisi.",
                    "error"
                )

                return redirect(url_for("status_peminjaman"))

            booking.status = "ditolak"
            booking.alasan_penolakan = alasan

            db.session.commit()

            flash(
                "Pengajuan berhasil ditolak.",
                "success"
            )

            return redirect(url_for("status_peminjaman"))

        # Cek ulang bentrok ketika disetujui
        bentrok_kuliah = db.session.execute(
            db.select(Schedule).where(
                Schedule.room_id == booking.room_id,
                Schedule.tanggal == booking.tanggal,
                Schedule.waktu_mulai < booking.waktu_selesai,
                Schedule.waktu_selesai > booking.waktu_mulai
            )
        ).scalars().first()

        bentrok_booking = db.session.execute(
            db.select(Booking).where(
                Booking.id != booking.id,
                Booking.room_id == booking.room_id,
                Booking.tanggal == booking.tanggal,
                Booking.status == "disetujui",
                Booking.waktu_mulai < booking.waktu_selesai,
                Booking.waktu_selesai > booking.waktu_mulai
            )
        ).scalars().first()

        if bentrok_kuliah or bentrok_booking:

            flash(
                "Peminjaman tidak dapat disetujui karena jadwal bentrok.",
                "error"
            )

            return redirect(url_for("status_peminjaman"))

        booking.status = "disetujui"
        booking.alasan_penolakan = None

        db.session.commit()

        flash(
            "Pengajuan berhasil disetujui.",
            "success"
        )

        return redirect(url_for("status_peminjaman"))

    return app


app = create_app()
