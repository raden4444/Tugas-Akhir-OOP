import os
from datetime import date, datetime, time
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import and_, or_

db = SQLAlchemy()
#run: python -m flask --app app run --debug
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # mahasiswa, dosen, admin
    nim = db.Column(db.String(30), unique=True)
    nip = db.Column(db.String(30), unique=True)

class Room(db.Model):
    __tablename__ = "rooms"
    id = db.Column(db.Integer, primary_key=True)
    kode_ruangan = db.Column(db.String(30), unique=True, nullable=False)
    nama_ruangan = db.Column(db.String(100), nullable=False)
    kapasitas = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Kosong")

class Schedule(db.Model):
    __tablename__ = "schedules"
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    dosen_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    mata_kuliah = db.Column(db.String(100), nullable=False)
    kelas = db.Column(db.String(50), nullable=False)
    tanggal = db.Column(db.Date, nullable=False)
    waktu_mulai = db.Column(db.Time, nullable=False)
    waktu_selesai = db.Column(db.Time, nullable=False)
    room = db.relationship("Room")
    dosen = db.relationship("User")

class Booking(db.Model):
    __tablename__ = "bookings"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    tanggal = db.Column(db.Date, nullable=False)
    waktu_mulai = db.Column(db.Time, nullable=False)
    waktu_selesai = db.Column(db.Time, nullable=False)
    keperluan = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Menunggu")
    alasan_penolakan = db.Column(db.Text)
    pemohon = db.relationship("User")
    room = db.relationship("Room")

class RoomUsage(db.Model):
    __tablename__ = "room_usages"
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"))
    schedule_id = db.Column(db.Integer, db.ForeignKey("schedules.id"))
    check_in = db.Column(db.DateTime, nullable=False, default=datetime.now)
    check_out = db.Column(db.DateTime)
    room = db.relationship("Room", backref="usages")
    user = db.relationship("User")
    booking = db.relationship("Booking")
    schedule = db.relationship("Schedule")

class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    pesan = db.Column(db.String(255), nullable=False)
    dibuat_pada = db.Column(db.DateTime, nullable=False, default=datetime.now)
    sudah_dibaca = db.Column(db.Boolean, nullable=False, default=False)
    user = db.relationship("User")

def current_user():
    return db.session.get(User, session.get("user_id"))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def roles_required(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return deco

def overlaps(model, room_id, tanggal, mulai, selesai, exclude_id=None):
    q = db.select(model).where(
        model.room_id == room_id, model.tanggal == tanggal,
        model.waktu_mulai < selesai, model.waktu_selesai > mulai
    )
    if exclude_id is not None:
        q = q.where(model.id != exclude_id)
    return db.session.execute(q).scalars().first()

def room_conflict(room_id, tanggal, mulai, selesai, booking_id=None):
    if overlaps(Schedule, room_id, tanggal, mulai, selesai):
        return "Ruangan bentrok dengan jadwal perkuliahan."
    if overlaps(Booking, room_id, tanggal, mulai, selesai, booking_id):
        # Hanya peminjaman yang sudah disetujui yang mengunci ruangan.
        q = db.select(Booking).where(
            Booking.room_id == room_id, Booking.tanggal == tanggal,
            Booking.status == "Disetujui",
            Booking.waktu_mulai < selesai, Booking.waktu_selesai > mulai
        )
        if booking_id:
            q = q.where(Booking.id != booking_id)
        if db.session.execute(q).scalars().first():
            return "Ruangan sudah memiliki peminjaman yang disetujui pada waktu tersebut."
    return None

def notify(user_id, message):
    db.session.add(Notification(user_id=user_id, pesan=message))

def create_app(test_config=None):
    app = Flask(__name__, static_folder="public", static_url_path="/static")
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-key-change-this-before-deployment-123"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///classroom_booking.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    @app.context_processor
    def inject_globals():
        return {"current_user": current_user, "unread_count": (
            Notification.query.filter_by(user_id=session.get("user_id"), sudah_dibaca=False).count()
            if session.get("user_id") else 0
        )}

    @app.get("/")
    @login_required
    def index():
        role = session["role"]
        bookings_q = Booking.query.order_by(Booking.id.desc())
        if role != "admin":
            bookings_q = bookings_q.filter_by(user_id=session["user_id"])
        return render_template("dashboard.html",
            rooms=Room.query.order_by(Room.kode_ruangan).all(),
            bookings=bookings_q.limit(8).all(),
            total_rooms=Room.query.count(), total_schedules=Schedule.query.count(),
            total_bookings=Booking.query.count(),
            waiting=Booking.query.filter_by(status="Menunggu").count())

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            u = User.query.filter_by(username=request.form.get("username","").strip()).first()
            if u and check_password_hash(u.password_hash, request.form.get("password","")):
                session.clear()
                session["user_id"], session["role"] = u.id, u.role
                flash("Login berhasil.", "success")
                return redirect(url_for("index"))
            flash("Username atau password salah.", "error")
        return render_template("login.html")

    @app.post("/logout")
    @login_required
    def logout():
        session.clear()
        flash("Berhasil logout.", "success")
        return redirect(url_for("login"))

    @app.get("/ruangan")
    @login_required
    def rooms():
        q = request.args.get("q","").strip()
        query = Room.query
        if q:
            query = query.filter(or_(Room.kode_ruangan.contains(q), Room.nama_ruangan.contains(q)))
        return render_template("rooms.html", rooms=query.order_by(Room.kode_ruangan).all())

    @app.route("/admin/ruangan/tambah", methods=["GET","POST"])
    @roles_required("admin")
    def room_add():
        if request.method == "POST":
            try:
                capacity = int(request.form["kapasitas"])
                if capacity < 1: raise ValueError()
                room = Room(kode_ruangan=request.form["kode"].strip(), nama_ruangan=request.form["nama"].strip(), kapasitas=capacity)
                if not room.kode_ruangan or not room.nama_ruangan: raise ValueError()
                db.session.add(room); db.session.commit()
                flash("Ruangan berhasil ditambahkan.", "success")
                return redirect(url_for("rooms"))
            except (ValueError, KeyError):
                db.session.rollback(); flash("Data ruangan tidak valid atau kode sudah digunakan.", "error")
        return render_template("room_form.html", room=None)

    @app.route("/admin/ruangan/<int:room_id>/edit", methods=["GET","POST"])
    @roles_required("admin")
    def room_edit(room_id):
        room = db.get_or_404(Room, room_id)
        if request.method == "POST":
            try:
                room.kode_ruangan=request.form["kode"].strip()
                room.nama_ruangan=request.form["nama"].strip()
                room.kapasitas=int(request.form["kapasitas"])
                if not room.kode_ruangan or not room.nama_ruangan or room.kapasitas < 1: raise ValueError()
                db.session.commit(); flash("Ruangan diperbarui.", "success")
                return redirect(url_for("rooms"))
            except (ValueError, KeyError):
                db.session.rollback(); flash("Data tidak valid atau kode sudah digunakan.", "error")
        return render_template("room_form.html", room=room)

    @app.post("/admin/ruangan/<int:room_id>/hapus")
    @roles_required("admin")
    def room_delete(room_id):
        room = db.get_or_404(Room, room_id)
        if Booking.query.filter_by(room_id=room.id).first() or Schedule.query.filter_by(room_id=room.id).first():
            flash("Ruangan tidak dapat dihapus karena sudah memiliki riwayat/jadwal.", "error")
        else:
            db.session.delete(room); db.session.commit(); flash("Ruangan dihapus.", "success")
        return redirect(url_for("rooms"))

    @app.route("/admin/jadwal/tambah", methods=["GET","POST"])
    @roles_required("admin")
    def schedule_add():
        if request.method == "POST":
            try:
                room_id=int(request.form["room_id"]); dosen_id=int(request.form["dosen_id"])
                tanggal=date.fromisoformat(request.form["tanggal"])
                mulai=time.fromisoformat(request.form["mulai"]); selesai=time.fromisoformat(request.form["selesai"])
                if selesai <= mulai: raise ValueError()
                if not db.session.get(Room, room_id) or not db.session.get(User, dosen_id) or db.session.get(User,dosen_id).role != "dosen": raise ValueError()
                if room_conflict(room_id,tanggal,mulai,selesai):
                    flash(room_conflict(room_id,tanggal,mulai,selesai), "error")
                else:
                    db.session.add(Schedule(room_id=room_id,dosen_id=dosen_id,tanggal=tanggal,waktu_mulai=mulai,waktu_selesai=selesai,mata_kuliah=request.form["mata_kuliah"].strip(),kelas=request.form["kelas"].strip()))
                    db.session.commit(); notify(dosen_id,"Jadwal mengajar baru telah ditambahkan."); db.session.commit()
                    flash("Jadwal berhasil ditambahkan.", "success"); return redirect(url_for("schedules"))
            except (ValueError, KeyError):
                db.session.rollback(); flash("Data jadwal tidak valid.", "error")
        return render_template("schedule_form.html", rooms=Room.query.all(), lecturers=User.query.filter_by(role="dosen").all())

    @app.get("/jadwal")
    @login_required
    def schedules():
        q=Schedule.query
        if session["role"]=="dosen": q=q.filter_by(dosen_id=session["user_id"])
        return render_template("schedules.html", schedules=q.order_by(Schedule.tanggal,Schedule.waktu_mulai).all())

    @app.route("/peminjaman/baru", methods=["GET","POST"])
    @roles_required("mahasiswa")
    def booking_new():
        rooms=Room.query.order_by(Room.kode_ruangan).all()
        if request.method=="POST":
            try:
                room_id=int(request.form["room_id"]); tanggal=date.fromisoformat(request.form["tanggal"])
                mulai=time.fromisoformat(request.form["mulai"]); selesai=time.fromisoformat(request.form["selesai"])
                keperluan=request.form["keperluan"].strip()
                if selesai<=mulai or tanggal<date.today() or not keperluan or len(keperluan)>255: raise ValueError()
                room=db.session.get(Room,room_id)
                if not room: raise ValueError()
                conflict=room_conflict(room_id,tanggal,mulai,selesai)
                if conflict: flash(conflict,"error")
                else:
                    b=Booking(user_id=session["user_id"],room_id=room_id,tanggal=tanggal,waktu_mulai=mulai,waktu_selesai=selesai,keperluan=keperluan)
                    db.session.add(b); db.session.flush()
                    for admin in User.query.filter_by(role="admin").all(): notify(admin.id,f"Ada pengajuan peminjaman baru #{b.id}.")
                    db.session.commit(); flash("Pengajuan berhasil dikirim.","success"); return redirect(url_for("my_bookings"))
            except (ValueError,KeyError):
                db.session.rollback(); flash("Periksa kembali data tanggal, waktu, dan ruangan.","error")
        return render_template("booking_form.html", rooms=rooms)

    @app.get("/peminjaman")
    @login_required
    def my_bookings():
        q=Booking.query.order_by(Booking.id.desc())
        if session["role"]!="admin": q=q.filter_by(user_id=session["user_id"])
        return render_template("bookings.html", bookings=q.all())

    @app.post("/admin/peminjaman/<int:booking_id>/proses")
    @roles_required("admin")
    def booking_process(booking_id):
        b=db.get_or_404(Booking,booking_id)
        if b.status!="Menunggu":
            flash("Pengajuan sudah diproses.","error")
        elif request.form.get("keputusan")=="tolak":
            reason=request.form.get("alasan","").strip()
            if not reason: flash("Alasan penolakan wajib diisi.","error")
            else:
                b.status="Ditolak"; b.alasan_penolakan=reason
                notify(b.user_id,f"Peminjaman #{b.id} ditolak: {reason}")
                db.session.commit(); flash("Pengajuan ditolak.","success")
        elif request.form.get("keputusan")=="setujui":
            conflict=room_conflict(b.room_id,b.tanggal,b.waktu_mulai,b.waktu_selesai,b.id)
            if conflict: flash(conflict,"error")
            else:
                b.status="Disetujui"; notify(b.user_id,f"Peminjaman #{b.id} disetujui.")
                db.session.commit(); flash("Pengajuan disetujui.","success")
        else: abort(400)
        return redirect(url_for("my_bookings"))

    @app.post("/peminjaman/<int:booking_id>/batalkan")
    @roles_required("mahasiswa")
    def booking_cancel(booking_id):
        b=db.get_or_404(Booking,booking_id)
        if b.user_id!=session["user_id"]: abort(403)
        if b.status!="Menunggu": flash("Hanya pengajuan menunggu yang dapat dibatalkan.","error")
        else:
            b.status="Dibatalkan"; db.session.commit(); flash("Pengajuan dibatalkan.","success")
        return redirect(url_for("my_bookings"))

    @app.post("/penggunaan/booking/<int:booking_id>/check-in")
    @roles_required("mahasiswa")
    def booking_checkin(booking_id):
        b=db.get_or_404(Booking,booking_id)
        if b.user_id!=session["user_id"] or b.status!="Disetujui": abort(403)
        if RoomUsage.query.filter_by(booking_id=b.id,check_out=None).first():
            flash("Peminjaman ini sudah check-in.","error")
        else:
            active=RoomUsage.query.filter_by(room_id=b.room_id,check_out=None).first()
            if active: flash("Ruangan sedang digunakan.","error")
            else:
                db.session.add(RoomUsage(room_id=b.room_id,user_id=session["user_id"],booking_id=b.id))
                b.room.status="Dipakai"; db.session.commit(); flash("Check-in berhasil.","success")
        return redirect(url_for("my_bookings"))

    @app.post("/penggunaan/<int:usage_id>/check-out")
    @login_required
    def usage_checkout(usage_id):
        u=db.get_or_404(RoomUsage,usage_id)
        if session["role"]!="admin" and u.user_id!=session["user_id"]: abort(403)
        if u.check_out: flash("Penggunaan sudah check-out.","error")
        else:
            u.check_out=datetime.now(); u.room.status="Kosong"; db.session.commit(); flash("Check-out berhasil.","success")
        return redirect(url_for("my_bookings"))

    @app.post("/jadwal/<int:schedule_id>/check-in")
    @roles_required("dosen")
    def lecturer_checkin(schedule_id):
        s=db.get_or_404(Schedule,schedule_id)
        if s.dosen_id!=session["user_id"]: abort(403)
        if RoomUsage.query.filter_by(schedule_id=s.id,check_out=None).first():
            flash("Jadwal sudah check-in.","error")
        elif RoomUsage.query.filter_by(room_id=s.room_id,check_out=None).first():
            flash("Ruangan sedang digunakan.","error")
        else:
            db.session.add(RoomUsage(room_id=s.room_id,user_id=session["user_id"],schedule_id=s.id))
            s.room.status="Dipakai"; db.session.commit(); flash("Check-in jadwal berhasil.","success")
        return redirect(url_for("schedules"))

    @app.get("/notifikasi")
    @login_required
    def notifications():
        items=Notification.query.filter_by(user_id=session["user_id"]).order_by(Notification.dibuat_pada.desc()).all()
        for item in items: item.sudah_dibaca=True
        db.session.commit()
        return render_template("notifications.html", items=items)

    @app.get("/admin/rekap")
    @roles_required("admin")
    def report():
        start=request.args.get("mulai"); end=request.args.get("selesai")
        q=RoomUsage.query
        try:
            if start: q=q.filter(RoomUsage.check_in>=datetime.combine(date.fromisoformat(start),time.min))
            if end: q=q.filter(RoomUsage.check_in<=datetime.combine(date.fromisoformat(end),time.max))
        except ValueError:
            flash("Format tanggal rekap tidak valid.","error")
        usages=q.order_by(RoomUsage.check_in.desc()).all()
        summary={}
        for u in usages:
            key=u.room.kode_ruangan
            if key not in summary: summary[key]={"nama":u.room.nama_ruangan,"jumlah":0,"durasi":0}
            summary[key]["jumlah"]+=1
            if u.check_out: summary[key]["durasi"]+=(u.check_out-u.check_in).total_seconds()/3600
        return render_template("report.html", usages=usages, summary=summary, start=start or "", end=end or "")

    @app.errorhandler(403)
    def forbidden(e): return render_template("error.html", code=403, message="Akses tidak diizinkan."),403
    @app.errorhandler(404)
    def not_found(e): return render_template("error.html", code=404, message="Data atau halaman tidak ditemukan."),404

    return app

app=create_app()
