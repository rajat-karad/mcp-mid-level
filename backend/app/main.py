from flask import Flask
from . import db
from .routes.upload import upload_bp
from .routes.search import search_bp

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///mcp.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    app.register_blueprint(upload_bp, url_prefix="/upload")
    app.register_blueprint(search_bp, url_prefix="/search")

    @app.route("/")
    def index():
        return {"status": "ok"}

    with app.app_context():
        db.create_all()

    return app
