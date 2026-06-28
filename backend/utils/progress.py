from collections import defaultdict
from copy import deepcopy
from threading import Event, Lock

progress_store = {}
progress_events = defaultdict(Event)
_lock = Lock()


def create_progress(download_id, initial):
    with _lock:
        progress_store[download_id] = {
            "download_id": download_id,
            "percentage": 0,
            "speed": "0 MB/s",
            "eta": "Calculating",
            "downloaded": "0 MB",
            "total": "Unknown",
            "downloaded_bytes": 0,
            "total_bytes": None,
            "status": "queued",
            "message": "Queued",
            "file_path": None,
            "filename": None,
            **initial,
        }
    progress_events[download_id].set()


def update_progress(download_id, updates):
    with _lock:
        current = progress_store.setdefault(download_id, {"download_id": download_id})
        current.update(updates)
    progress_events[download_id].set()


def get_progress(download_id):
    with _lock:
        current = progress_store.get(download_id)
        return deepcopy(current) if current else None


def all_progress_items():
    with _lock:
        return deepcopy(progress_store)


def delete_progress(download_id):
    with _lock:
        progress_store.pop(download_id, None)
    progress_events.pop(download_id, None)
