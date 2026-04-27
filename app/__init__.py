from flask import Flask, send_from_directory
from flask_cors import CORS
from app.extensions import Base, engine
from app.routes.description_routes import description_bp


def create_app():
    app = Flask(__name__, static_folder="../static", static_url_path="")
    CORS(app)

    # Buat tabel jika belum ada
    Base.metadata.create_all(bind=engine)

    # Daftarkan blueprint
    app.register_blueprint(description_bp)

    @app.route("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    return app
