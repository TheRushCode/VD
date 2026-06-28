import json
import time
from pathlib import Path

from flask import Blueprint, Response, current_app, jsonify, request, send_file

from utils.downloader import start_download
from utils.progress import get_progress, progress_events
from utils.validators import ValidationError, validate_download_id, validate_url

download_bp = Blueprint("download", __name__)


@download_bp.post("/download")
def download():
    payload = request.get_json(silent=True) or {}
    url = payload.get("url", "").strip()
    format_id = payload.get("format_id", "best")

    try:
        validate_url(url)
        download_id = start_download(
            url=url,
            format_id=format_id,
            downloads_dir=current_app.config["DOWNLOAD_DIR"],
            max_bytes=current_app.config["MAX_DOWNLOAD_BYTES"],
        )
        return jsonify({"download_id": download_id})
    except ValidationError as error:
        return jsonify({"error": str(error), "code": "invalid_request"}), 400
    except Exception as error:
        return jsonify({"error": str(error), "code": "download_start_failed"}), 500


@download_bp.get("/progress/<download_id>")
def progress(download_id):
    try:
        validate_download_id(download_id)
    except ValidationError as error:
        return jsonify({"error": str(error), "code": "invalid_download_id"}), 400

    wants_stream = request.args.get("stream") == "1" or "text/event-stream" in request.headers.get("Accept", "")
    if wants_stream:
        return Response(stream_progress(download_id), mimetype="text/event-stream")

    current = get_progress(download_id)
    if not current:
        return jsonify({"error": "Download not found", "code": "not_found"}), 404
    return jsonify(current)


def stream_progress(download_id):
    last_payload = None
    while True:
        current = get_progress(download_id)
        if not current:
            yield "event: error\ndata: {\"error\":\"Download not found\"}\n\n"
            return

        payload = json.dumps(current)
        if payload != last_payload:
            yield f"data: {payload}\n\n"
            last_payload = payload

        if current.get("status") in {"complete", "error", "cancelled"}:
            return

        progress_events[download_id].wait(timeout=1)
        progress_events[download_id].clear()
        time.sleep(0.05)


@download_bp.get("/file/<download_id>")
def file(download_id):
    try:
        validate_download_id(download_id)
    except ValidationError as error:
        return jsonify({"error": str(error), "code": "invalid_download_id"}), 400

    progress = get_progress(download_id)
    if not progress:
        return jsonify({"error": "Download not found", "code": "not_found"}), 404
    if progress.get("status") != "complete":
        return jsonify({"error": "File is not ready yet", "code": "not_ready"}), 409

    file_path = Path(progress.get("file_path", "")).resolve()
    downloads_dir = current_app.config["DOWNLOAD_DIR"]
    if downloads_dir not in file_path.parents:
        return jsonify({"error": "Invalid file path", "code": "invalid_file"}), 400
    if not file_path.exists():
        return jsonify({"error": "File expired or was removed", "code": "file_missing"}), 410

    return send_file(file_path, as_attachment=True, download_name=progress.get("filename") or file_path.name)
