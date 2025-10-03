import os
from datetime import datetime
from flask import Flask, request, render_template_string, send_from_directory
from flask_sqlalchemy import SQLAlchemy

# Konfigurasi Flask
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///data.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Model Database
class Photo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    filepath = db.Column(db.String(300), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

# Buat folder upload kalau belum ada
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# Route untuk akses file di uploads/
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# Halaman Upload
@app.route("/", methods=["GET", "POST"])
def upload_file():
    if request.method == "POST":
        file = request.files["file"]
        if file:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)

            # Simpan info ke database
            photo = Photo(filename=file.filename, filepath=filepath)
            db.session.add(photo)
            db.session.commit()

            return "Upload sukses! <a href='/'>Kembali</a>"

    # Ambil semua foto
    photos = Photo.query.order_by(Photo.uploaded_at.desc()).all()

    # Template HTML
    return render_template_string("""
    <html>
    <head>
        <title>Upload Foto</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f4f6f8; }
            h1 { color: #333; }
            form { margin-bottom: 30px; padding: 20px; background: white; border-radius: 8px; box-shadow: 0px 2px 5px rgba(0,0,0,0.1);}
            input[type=file] { margin: 10px 0; }
            .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 15px; margin-top: 20px; }
            .card { background: white; border-radius: 8px; padding: 10px; box-shadow: 0px 2px 5px rgba(0,0,0,0.1); text-align: center; }
            .card img { max-width: 100%; height: auto; border-radius: 5px; }
            .card p { font-size: 14px; color: #555; margin-top: 8px; }
        </style>
    </head>
    <body>
        <h1>📸 Upload Foto</h1>
        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="file" required>
            <input type="submit" value="Upload">
        </form>

        <h2>Galeri Foto</h2>
        <div class="gallery">
            {% for p in photos %}
            <div class="card">
                <img src="{{ url_for('uploaded_file', filename=p.filename) }}" alt="{{p.filename}}">
                <p>{{p.filename}}<br><small>{{p.uploaded_at.strftime('%Y-%m-%d %H:%M')}}</small></p>
            </div>
            {% endfor %}
        </div>
    </body>
    </html>
    """, photos=photos)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
