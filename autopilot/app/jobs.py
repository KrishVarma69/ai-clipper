"""One background worker, so renders queue up instead of fighting for the CPU."""
import itertools
import queue
import threading
import traceback

from . import db

_queue = queue.Queue()
_jobs = {}
_ids = itertools.count(1)
_lock = threading.Lock()
_worker = None


def _loop():
    while True:
        job_id, fn = _queue.get()
        _jobs[job_id]["state"] = "running"
        try:
            result = fn()
            _jobs[job_id].update(state="done", result=result)
        except Exception as exc:
            traceback.print_exc()
            _jobs[job_id].update(state="error", error=str(exc)[-500:])


def submit(kind, channel, fn, video_id=None):
    """Queue fn. The same kind/channel/video can't be queued twice."""
    global _worker
    with _lock:
        for job in _jobs.values():
            if (job["kind"], job["channel"], job["video_id"]) == (kind, channel, video_id) and job["state"] in ("queued", "running"):
                raise ValueError(f"{kind} is already {job['state']} for {channel}")
        job_id = next(_ids)
        _jobs[job_id] = {"id": job_id, "kind": kind, "channel": channel, "video_id": video_id,
                         "state": "queued", "created_at": db.now()}
        if _worker is None:
            _worker = threading.Thread(target=_loop, daemon=True)
            _worker.start()
    _queue.put((job_id, fn))
    return _jobs[job_id]


def recent():
    return [dict(j) for j in list(_jobs.values())[-12:]]
