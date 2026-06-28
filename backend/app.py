import os
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from routes.download import download_bp
from routes.info import info_bp
from utils.downloader import start_cleanup_worker


def create_app():
    load_dotenv()
    app = Flask(__name__)

    downloads_dir = Path(os.getenv("DOWNLOAD_DIR", "downloads")).resolve()
    downloads_dir.mkdir(parents=True, exist_ok=True)

    app.config["DOWNLOAD_DIR"] = downloads_dir
    app.config["MAX_DOWNLOAD_BYTES"] = int(os.getenv("MAX_DOWNLOAD_BYTES", str(750 * 1024 * 1024)))
    app.config["FILE_TTL_SECONDS"] = int(os.getenv("FILE_TTL_SECONDS", "3600"))

    origins = os.getenv("CORS_ORIGINS", "*")
    CORS(app, resources={r"/api/*": {"origins": origins.split(",") if origins != "*" else "*"}})

    app.register_blueprint(info_bp, url_prefix="/api")
    app.register_blueprint(download_bp, url_prefix="/api")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({"error": "Unexpected server error", "details": str(error)}), 500

    start_cleanup_worker(downloads_dir, app.config["FILE_TTL_SECONDS"])
    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug, threaded=True)
