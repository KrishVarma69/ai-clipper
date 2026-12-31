"""Local dashboard API. Binds to 127.0.0.1 and refuses cross-site requests."""
import json

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import brain, config, db, jobs, pipeline
from .stages import pilot, quill

STATIC = config.ROOT / "app" / "static"
app = FastAPI(title="Shorts autopilot", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.middleware("http")
async def local_only(request: Request, call_next):
    """Another website open in your browser must not be able to drive this app."""
    host = (request.headers.get("host") or "").rsplit(":", 1)[0]
    if host not in ("127.0.0.1", "localhost", "testserver"):
        return JSONResponse({"detail": "local access only"}, status_code=403)
    if request.method not in ("GET", "HEAD") and request.headers.get("x-autopilot") != "1":
        return JSONResponse({"detail": "missing x-autopilot header"}, status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.exception_handler(ValueError)
@app.exception_handler(RuntimeError)
async def bad_request(_, exc):
    return JSONResponse({"detail": str(exc)}, status_code=400)


class Reason(BaseModel):
    reason: str


class Metrics(BaseModel):
    stayed_pct: float | None = None
    apv_pct: float | None = None


class Text(BaseModel):
    text: str


class Batch(BaseModel):
    count: int = 1


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/board")
def board():
    items = db.videos()
    for item in items:
        folder = config.DATA_DIR / "videos" / str(item["id"])
        item["has_video"] = (folder / "final.mp4").is_file()
        item["script"] = None
        if (folder / "script.json").is_file():
            try:
                item["script"] = json.loads((folder / "script.json").read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
    return {"channels": {c: config.channel_config(c)["handle"] for c in config.CHANNELS},
            "videos": items, "jobs": jobs.recent(), "autopost": config.autopost_enabled(), "good": pilot.GOOD,
            "blender": bool(config.blender_path())}


@app.get("/media/{video_id}")
def media(video_id: int):
    path = config.DATA_DIR / "videos" / str(video_id) / "final.mp4"
    if not path.is_file():
        raise HTTPException(404, "no video")
    return FileResponse(path, media_type="video/mp4")


@app.get("/media/test/{channel}")
def test_media(channel: str):
    config.channel_dir(channel)
    path = config.DATA_DIR / "test_shots" / f"{channel}.mp4"
    if not path.is_file():
        raise HTTPException(404, "no test shot yet")
    return FileResponse(path, media_type="video/mp4")


@app.post("/api/videos/{video_id}/approve")
def approve(video_id: int):
    return pilot.approve(video_id)


@app.post("/api/videos/{video_id}/reject")
def reject(video_id: int, body: Reason):
    pilot.reject(video_id, body.reason)
    return {"ok": True}


@app.post("/api/videos/{video_id}/unschedule")
def unschedule(video_id: int):
    pilot.unschedule(video_id)
    return {"ok": True}


@app.post("/api/videos/{video_id}/posted")
def posted(video_id: int):
    pilot.mark_posted(video_id)
    return {"ok": True}


@app.post("/api/videos/{video_id}/metrics")
def metrics(video_id: int, body: Metrics):
    pilot.set_metrics(video_id, body.stayed_pct, body.apv_pct)
    return {"ok": True}


@app.post("/api/videos/{video_id}/render")
def rerender(video_id: int):
    video = db.get_video(video_id)
    if video["status"] in ("scheduled", "posted", "rejected"):
        raise ValueError(f"video is {video['status']}")
    return jobs.submit("render", video["channel"], lambda: pipeline.produce(video["channel"], video_id), video_id)


@app.put("/api/videos/{video_id}/script")
def save_script(video_id: int, body: Text):
    """An edited script invalidates the render: the card leaves review until it is rebuilt."""
    video = db.get_video(video_id)
    if video["status"] in ("scheduled", "posted", "producing", "rejected"):
        raise ValueError(f"cannot edit the script of a {video['status']} video")
    try:
        script = json.loads(body.text)
        assert isinstance(script, dict) and isinstance(script.get("shots"), list)
        assert all(isinstance(s, dict) and isinstance(s.get("sentence"), str) for s in script["shots"])
    except (json.JSONDecodeError, AssertionError) as exc:
        raise ValueError(f"script.json must be valid JSON with a list of shots that have sentences ({exc})")
    quill.save_script(video_id, script)
    db.update("videos", video_id, status="scripted", qa=[], title=str(script.get("title") or video["title"]),
              step="script edited: re-render to review", error="")
    return {"ok": True}


def _brain_file(channel, name):
    if name not in brain.FILES:
        raise HTTPException(404, "not a brain file")
    return brain.brain_dir(channel) / name


@app.get("/api/brain/{channel}/{name}")
def read_brain(channel: str, name: str):
    return {"text": _brain_file(channel, name).read_text(encoding="utf-8")}


@app.put("/api/brain/{channel}/{name}")
def write_brain(channel: str, name: str, body: Text):
    path = _brain_file(channel, name)
    previous = path.read_text(encoding="utf-8")
    path.write_text(body.text.replace("\r\n", "\n"), encoding="utf-8")
    try:
        brain.load(channel)
    except brain.BrainError:
        path.write_text(previous, encoding="utf-8")
        raise
    return {"ok": True}


@app.post("/api/channels/{channel}/batch")
def batch(channel: str, body: Batch):
    config.channel_dir(channel)
    count = max(1, min(body.count, 5))
    return jobs.submit("batch", channel, lambda: pipeline.next_batch(channel, count))


@app.post("/api/channels/{channel}/test-shot")
def test_shot(channel: str):
    config.channel_dir(channel)
    return jobs.submit("test-shot", channel, lambda: pipeline.test_shot(channel))
