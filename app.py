import os
from datetime import datetime
from flask import Flask, request, render_template_string, send_from_directory, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# Konfigurasi Flask
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///data.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Buat folder upload kalau belum ada
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

db = SQLAlchemy(app)

# Route untuk ambil file dari folder uploads
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# Model Database
class Photo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    filepath = db.Column(db.String(300), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

# Halaman Upload + Tabel Foto
@app.route("/", methods=["GET", "POST"])
def upload_file():
    if request.method == "POST":
        file = request.files.get("file")
        if file and file.filename != "":
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            try:
                file.save(filepath)

                # Simpan info ke database
                photo = Photo(filename=file.filename, filepath=filepath)
                db.session.add(photo)
                db.session.commit()

                return redirect(url_for("upload_file"))
            except Exception as e:
                return f"Terjadi error saat upload: {e}"

    # Ambil semua foto dari DB
    photos = Photo.query.order_by(Photo.uploaded_at.desc()).all()

    return render_template_string("""
        <html>
        <head>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    background: #f5f5f5;
                    margin: 0;
                    padding: 0;
                }
                .upload-form {
                    position: absolute;
                    top: 20px;
                    right: 20px;
                    background: white;
                    padding: 10px 20px;
                    border-radius: 8px;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.2);
                }
                h1 {
                    text-align: center;
                    margin-top: 80px;
                }
                .table-container {
                    display: flex;
                    justify-content: center;
                    margin-top: 20px;
                }
                table {
                    border-collapse: collapse;
                    background: white;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.2);
                    border-radius: 8px;
                    overflow: hidden;
                    width: 70%;
                    max-width: 800px;
                }
                th, td {
                    padding: 10px;
                    text-align: center;
                    border-bottom: 1px solid #ddd;
                }
                th {
                    background: #4CAF50;
                    color: white;
                }
                tr:hover {
                    background-color: #f1f1f1;
                }
                img {
                    border-radius: 5px;
                }
                .delete-btn {
                    background: #e74c3c;
                    color: white;
                    border: none;
                    padding: 6px 12px;
                    border-radius: 4px;
                    cursor: pointer;
                }
                .delete-btn:hover {
                    background: #c0392b;
                }
            </style>
        </head>
        <body>
            <div class="upload-form">
                <form method="POST" enctype="multipart/form-data">
                    <input type="file" name="file">
                    <input type="submit" value="Upload">
                </form>
            </div>

            <h1>Daftar Foto</h1>
            <div class="table-container">
                <table>
                    <tr>
                        <th>Preview</th>
                        <th>Nama File</th>
                        <th>Waktu Upload</th>
                        <th>Aksi</th>
                    </tr>
                    {% for p in photos %}
                    <tr>
                        <td><img src="{{ url_for('uploaded_file', filename=p.filename) }}" width="100"></td>
                        <td>{{p.filename}}</td>
                        <td>{{p.uploaded_at}}</td>
                        <td>
                            <form method="POST" action="{{ url_for('delete_photo', photo_id=p.id) }}">
                                <button type="submit" class="delete-btn">🗑️ Hapus</button>
                            </form>
                        </td>
                    </tr>
                    {% endfor %}
                </table>
            </div>
        </body>
        </html>
    """, photos=photos)

# Route untuk hapus foto
@app.route("/delete/<int:photo_id>", methods=["POST"])
def delete_photo(photo_id):
    photo = Photo.query.get_or_404(photo_id)

    # Hapus file dari folder uploads
    if os.path.exists(photo.filepath):
        os.remove(photo.filepath)

    # Hapus dari database
    db.session.delete(photo)
    db.session.commit()

    return redirect(url_for("upload_file"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # Buat tabel pertama kali
    app.run(debug=True)
