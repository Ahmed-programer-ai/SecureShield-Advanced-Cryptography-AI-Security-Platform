from flask import Flask, send_from_directory
from config import Config
from backend.database.db import init_db
from backend.routes.dashboard import dashboard_bp
from backend.routes.classical import classical_bp
from backend.routes.modern import modern_bp
from backend.routes.hashing import hashing_bp
from backend.routes.signatures import signatures_bp
from backend.routes.files import files_bp
from backend.routes.ai import ai_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    init_db(app.config["DATABASE"])

    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(classical_bp, url_prefix="/api/classical")
    app.register_blueprint(modern_bp, url_prefix="/api")
    app.register_blueprint(hashing_bp, url_prefix="/api/hashing")
    app.register_blueprint(signatures_bp, url_prefix="/api/signatures")
    app.register_blueprint(files_bp, url_prefix="/api/files")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")

    @app.route("/")
    def index():
        return send_from_directory(app.config["FRONTEND_DIR"], "index.html")

    @app.route("/<path:path>")
    def static_files(path):
        return send_from_directory(app.config["FRONTEND_DIR"], path)

    @app.errorhandler(404)
    def not_found(error):
        return {"success": False, "error": "Resource not found"}, 404

    @app.errorhandler(400)
    def bad_request(error):
        return {"success": False, "error": "Invalid request"}, 400

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
