import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yt_dlp

from utils.progress import all_progress_items, create_progress, delete_progress, update_progress

MAX_WORKERS = int(os.getenv("MAX_CONCURRENT_DOWNLOADS", "4"))
executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)
cleanup_started = False


def extract_video_info(url):
    ydl_opts = {
    "quiet": True,
    "no_warnings": True,
    "skip_download": True,
    "noplaylist": True,
    "extract_flat": False,
    "nocheckcertificate": True,
    "geo_bypass": True,
    "http_headers": {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/137.0.0.0 Safari/537.36"
        )
    }
}

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        raw = ydl.extract_info(url, download=False)

    formats = build_format_options(raw)
    return {
        "title": raw.get("title"),
        "thumbnail": raw.get("thumbnail"),
        "duration": raw.get("duration"),
        "uploader": raw.get("uploader") or raw.get("channel") or raw.get("creator"),
        "webpage_url": raw.get("webpage_url") or url,
        "formats": formats,
    }


def build_format_options(info):
    seen = set()
    options = [
        {"format_id": "best", "label": "Highest Quality", "resolution": "Best", "extension": "MP4", "filesize": None},
        {"format_id": "worst", "label": "Lowest Quality", "resolution": "Lowest", "extension": "MP4", "filesize": None},
        {"format_id": "audio_mp3", "label": "Audio Only MP3", "resolution": "Audio", "extension": "MP3", "filesize": None},
    ]

    for item in info.get("formats", []):
        height = item.get("height")
        ext = (item.get("ext") or "").upper()
        format_id = item.get("format_id")

        if not height or not format_id or ext in {"MHTML", "STORYBOARD"}:
            continue

        key = (height, ext)
        if key in seen:
            continue
        seen.add(key)

        filesize = item.get("filesize") or item.get("filesize_approx")
        resolution = f"{height}p"
        options.append(
            {
                "format_id": f"{format_id}+bestaudio/best",
                "label": f"{resolution} {ext}",
                "resolution": resolution,
                "extension": ext,
                "filesize": filesize,
                "filesize_label": format_bytes(filesize) if filesize else "Unknown size",
            }
        )

    defaults = []
    existing_heights = {option.get("resolution") for option in options}
    for height in [1080, 720, 480, 360]:
        resolution = f"{height}p"
        if resolution not in existing_heights:
            defaults.append(
                {
                    "format_id": f"bestvideo[height<={height}]+bestaudio/best[height<={height}]/best",
                    "label": f"{resolution} MP4",
                    "resolution": resolution,
                    "extension": "MP4",
                    "filesize": None,
                    "filesize_label": "Unknown size",
                }
            )

    return options[:3] + defaults + sorted(options[3:], key=lambda item: int(item["resolution"].replace("p", "")), reverse=True)


def start_download(url, format_id, downloads_dir, max_bytes):
    download_id = str(uuid.uuid4())
    create_progress(
        download_id,
        {
            "url": url,
            "format_id": format_id,
            "status": "queued",
            "max_bytes": max_bytes,
            "created_at": time.time(),
        },
    )
    executor.submit(download_video, download_id, url, format_id, Path(downloads_dir), max_bytes)
    return download_id


def download_video(download_id, url, format_id, downloads_dir, max_bytes):
    outtmpl = str(downloads_dir / f"{download_id}.%(ext)s")

    def progress_hook(data):
        status = data.get("status")
        if status == "downloading":
            downloaded = data.get("downloaded_bytes") or 0
            total = data.get("total_bytes") or data.get("total_bytes_estimate")

            if total and total > max_bytes:
                raise yt_dlp.utils.DownloadError(
                    f"Download exceeds maximum allowed size of {format_bytes(max_bytes)}."
                )

            update_progress(
                download_id,
                {
                    "status": "downloading",
                    "message": "Downloading...",
                    "percentage": round((downloaded / total) * 100, 2) if total else 0,
                    "speed": format_speed(data.get("speed")),
                    "eta": format_eta(data.get("eta")),
                    "downloaded": format_bytes(downloaded),
                    "total": format_bytes(total) if total else "Unknown",
                    "downloaded_bytes": downloaded,
                    "total_bytes": total,
                },
            )
        elif status == "finished":
            update_progress(
                download_id,
                {
                    "status": "processing",
                    "message": "Processing media...",
                    "percentage": 99,
                    "file_path": data.get("filename"),
                },
            )

    ydl_opts = {
        "outtmpl": outtmpl,
        "format": resolve_format(format_id),
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [progress_hook],
        "restrictfilenames": True,
    }

    if format_id == "audio_mp3":
        ydl_opts.update(
            {
                "format": "bestaudio/best",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ],
            }
        )

    try:
        update_progress(download_id, {"status": "starting", "message": "Starting download..."})
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        file_path = find_completed_file(downloads_dir, download_id)
        if not file_path:
            raise FileNotFoundError("Download completed, but the output file could not be found.")
        if file_path.stat().st_size > max_bytes:
            file_path.unlink(missing_ok=True)
            raise yt_dlp.utils.DownloadError(
                f"Download exceeds maximum allowed size of {format_bytes(max_bytes)}."
            )

        update_progress(
            download_id,
            {
                "status": "complete",
                "message": "Download Complete",
                "percentage": 100,
                "speed": "0 MB/s",
                "eta": "0 sec",
                "file_path": str(file_path),
                "filename": file_path.name,
                "total": format_bytes(file_path.stat().st_size),
                "total_bytes": file_path.stat().st_size,
                "downloaded": format_bytes(file_path.stat().st_size),
                "downloaded_bytes": file_path.stat().st_size,
                "completed_at": time.time(),
            },
        )
    except Exception as error:
        update_progress(
            download_id,
            {
                "status": "error",
                "message": humanize_download_error(error),
                "error": str(error),
            },
        )


def resolve_format(format_id):
    if format_id in {"best", "worst"}:
        return format_id
    return format_id or "best"


def find_completed_file(downloads_dir, download_id):
    files = sorted(downloads_dir.glob(f"{download_id}.*"), key=lambda path: path.stat().st_mtime, reverse=True)
    return files[0] if files else None


def format_bytes(value):
    if value is None:
        return "Unknown"
    value = float(value)
    units = ["B", "KB", "MB", "GB", "TB"]
    unit = 0
    while value >= 1024 and unit < len(units) - 1:
        value /= 1024
        unit += 1
    return f"{value:.1f} {units[unit]}" if unit else f"{int(value)} {units[unit]}"


def format_speed(value):
    if not value:
        return "0 MB/s"
    return f"{format_bytes(value)}/s"


def format_eta(value):
    if value is None:
        return "Calculating"
    value = int(value)
    if value < 60:
        return f"{value} sec"
    minutes, seconds = divmod(value, 60)
    if minutes < 60:
        return f"{minutes} min {seconds} sec"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} hr {minutes} min"


def humanize_download_error(error):
    message = str(error)
    lowered = message.lower()

    if "maximum allowed size" in lowered:
        return message
    if "private" in lowered:
        return "This video is private and cannot be downloaded."
    if "age" in lowered and "restrict" in lowered:
        return "This video is age restricted."
    if "unsupported url" in lowered or "no suitable extractor" in lowered:
        return "This website is not supported by yt-dlp."
    if "ffmpeg" in lowered:
        return "FFmpeg is required for this format. Please install FFmpeg on the server."
    if "unavailable" in lowered or "not available" in lowered:
        return "This video is unavailable."
    if "network" in lowered or "timed out" in lowered:
        return "Network error while downloading the video."
    return "Download failed. Please try another quality or URL."


def start_cleanup_worker(downloads_dir, ttl_seconds):
    global cleanup_started
    if cleanup_started:
        return
    cleanup_started = True

    def cleanup_loop():
        while True:
            now = time.time()
            for file_path in Path(downloads_dir).glob("*"):
                if file_path.is_file() and now - file_path.stat().st_mtime > ttl_seconds:
                    try:
                        download_id = file_path.stem
                        file_path.unlink(missing_ok=True)
                        delete_progress(download_id)
                    except OSError:
                        pass

            expired = [
                download_id
                for download_id, item in all_progress_items().items()
                if now - item.get("created_at", now) > ttl_seconds and item.get("status") in {"complete", "error"}
            ]
            for download_id in expired:
                delete_progress(download_id)

            time.sleep(300)

    import threading

    thread = threading.Thread(target=cleanup_loop, daemon=True)
    thread.start()
