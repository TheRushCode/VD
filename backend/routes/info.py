from flask import Blueprint, jsonify, request

from utils.downloader import extract_video_info
from utils.validators import ValidationError, validate_url

info_bp = Blueprint("info", __name__)


@info_bp.post("/info")
def get_info():
    payload = request.get_json(silent=True) or {}
    url = payload.get("url", "").strip()

    try:
        validate_url(url)
        info = extract_video_info(url)
        return jsonify(info)
    except ValidationError as error:
        return jsonify({"error": str(error), "code": "invalid_url"}), 400
    except Exception as error:
        return jsonify({"error": humanize_error(error), "code": "info_failed"}), 422


def humanize_error(error):
    message = str(error)
    lowered = message.lower()

    if "private" in lowered:
        return "This video appears to be private."
    if "age" in lowered and "restrict" in lowered:
        return "This video appears to be age restricted."
    if "unsupported url" in lowered or "no suitable extractor" in lowered:
        return "This website is not supported by yt-dlp."
    if "unavailable" in lowered or "not available" in lowered:
        return "This video is unavailable."
    if "network" in lowered or "timed out" in lowered:
        return "Network error while fetching video information."

    return "Unable to fetch video information. Please check the URL and try again."
