from app import app, db, User, Room
from werkzeug.security import generate_password_hash

with app.app_context():
    db.create_all()

    # ADMIN
    admin = User.query.filter_by(username="admin").first()
    if not admin:
        admin = User(
            nama="Administrator",
            username="admin",
            role="admin"
        )
        db.session.add(admin)

    admin.password_hash = generate_password_hash("admin123")

    # MAHASISWA
    mahasiswa = User.query.filter_by(username="mahasiswa").first()
    if not mahasiswa:
        mahasiswa = User(
            nama="Faiz Ganteng",
            username="mahasiswa",
            role="mahasiswa",
            nim="MHS001"
        )
        db.session.add(mahasiswa)

    mahasiswa.nama = "Faiz Ganteng"
    mahasiswa.password_hash = generate_password_hash("mhs12345")

    # DOSEN
    dosen = User.query.filter_by(username="dosen").first()
    if not dosen:
        dosen = User(
            nama="Dosen Contoh",
            username="dosen",
            role="dosen",
            nip="DSN001"
        )
        db.session.add(dosen)

    dosen.password_hash = generate_password_hash("dsn12345")

    # RUANGAN
    if not Room.query.filter_by(kode_ruangan="R101").first():
        db.session.add(
            Room(
                kode_ruangan="R101",
                nama_ruangan="Ruang 101",
                kapasitas=30
            )
        )

    db.session.commit()

    print("Akun pengujian berhasil diperbarui.")
