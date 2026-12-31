"""Approve / reject, schedule, export and track performance."""
import json
import re
import shutil
from datetime import datetime, timedelta

from .. import brain as brain_mod
from .. import config, db
from ..adapters import meta, youtube
from . import quill

GOOD = 79.0


def next_slot(channel, after=None):
    times = sorted(config.channel_config(channel).get("post_times") or ["12:00"])
    taken = {v["scheduled_at"] for v in db.videos(channel, ["scheduled", "posted"])}
    now = after or datetime.now().astimezone()
    for day in range(0, 366):
        for text in times:
            hour, minute = map(int, str(text).split(":"))
            slot = (now + timedelta(days=day)).replace(hour=hour, minute=minute, second=0, microsecond=0, tzinfo=None)
            slot = slot.astimezone()  # local offset for that date, DST included
            stamp = slot.isoformat(timespec="minutes")
            if slot > now and stamp not in taken:
                return stamp
    raise RuntimeError("no free posting slot in the next year")


def export(channel, video_id):
    video = db.get_video(video_id, channel)
    script = quill.load_script(video_id)
    work = config.video_dir(video_id)
    slug = re.sub(r"[^a-z0-9]+", "-", video["title"].lower()).strip("-")[:50] or "video"
    folder = config.EXPORTS_DIR / channel / f"{video_id:04d}-{slug}"
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(work / video["render"]["file"], folder / "final.mp4")
    shutil.copyfile(work / "shot_sheet.md", folder / "shot_sheet.md")
    (folder / "caption.txt").write_text(f"{script['title']}\n\n{script['caption']}\n\n{' '.join(script['hashtags'])}\n",
                                        encoding="utf-8")
    metadata = {"video_id": video_id, "channel": channel, "handle": config.channel_config(channel)["handle"],
                "title": script["title"], "caption": script["caption"], "hashtags": script["hashtags"],
                "source_notes": script["source_notes"], "scheduled_at": video["scheduled_at"],
                "duration_sec": video["render"]["seconds"],
                "placeholder_audio": video["render"]["audio"]["source"] == "placeholder",
                "autopost": config.autopost_enabled(), "qa": video["qa"]}
    (folder / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    db.log("pilot", channel, f"exported to {folder}", "ok", video_id)
    return folder


def approve(video_id):
    video = db.get_video(video_id)
    channel = video["channel"]
    brain_mod.load(channel, "pilot", video_id)
    if video["status"] != "needs_you":
        raise ValueError(f"only a video in 'Needs you' can be approved (this one is {video['status']})")
    work = config.video_dir(video_id)
    if quill.script_path(video_id).stat().st_mtime > (work / video["render"]["file"]).stat().st_mtime:
        raise ValueError("script.json changed after this render; re-render before approving")
    db.update("videos", video_id, status="scheduled", scheduled_at=next_slot(channel), step="scheduled")
    try:
        export(channel, video_id)
    except Exception:
        db.update("videos", video_id, status="needs_you", scheduled_at=None, step="export failed")
        raise
    brain_mod.append_feedback(channel, "approved", video["title"])
    return db.get_video(video_id)


def reject(video_id, reason):
    video = db.get_video(video_id)
    if not reason.strip():
        raise ValueError("a rejection needs a reason")
    if video["status"] in ("posted", "rejected", "producing"):
        raise ValueError(f"cannot reject a video that is {video['status']}")
    brain_mod.load(video["channel"], "pilot", video_id)
    db.update("videos", video_id, status="rejected", reject_reason=reason.strip(), scheduled_at=None, step="rejected")
    brain_mod.append_feedback(video["channel"], "rejected", video["title"], reason)
    db.log("pilot", video["channel"], f"rejected: {reason}", "ok", video_id)


def unschedule(video_id):
    """Back to 'Needs you', e.g. to re-voice it. Removes its export so the old file can't be uploaded by mistake."""
    video = db.get_video(video_id)
    if video["status"] != "scheduled":
        raise ValueError("only a scheduled video can be unscheduled")
    brain_mod.load(video["channel"], "pilot", video_id)
    for folder in (config.EXPORTS_DIR / video["channel"]).glob(f"{video_id:04d}-*"):
        shutil.rmtree(folder)
    db.update("videos", video_id, status="needs_you", scheduled_at=None, step="unscheduled")
    brain_mod.append_feedback(video["channel"], "unscheduled", video["title"])
    db.log("pilot", video["channel"], "unscheduled", "ok", video_id)


def mark_posted(video_id):
    """You posted it by hand (or an adapter did). Dry runs never mark anything posted by themselves."""
    video = db.get_video(video_id)
    if video["status"] != "scheduled":
        raise ValueError("only a scheduled video can be marked posted")
    db.update("videos", video_id, status="posted", posted_at=db.now(), step="posted")
    db.log("pilot", video["channel"], "marked posted", "ok", video_id)


def set_metrics(video_id, stayed_pct=None, apv_pct=None):
    """stayed = 'Viewed (vs. swiped away)' %; APV can exceed 100 when people rewatch."""
    if db.get_video(video_id)["status"] != "posted":
        raise ValueError("metrics can only be logged on posted videos")
    for label, value, top in (("viewed %", stayed_pct, 100), ("APV %", apv_pct, 1000)):
        if value is not None and not 0 <= value <= top:
            raise ValueError(f"{label} must be between 0 and {top}")
    db.update("videos", video_id, stayed_pct=stayed_pct, apv_pct=apv_pct)


def run(channel):
    """Export anything due; upload only if autopost is on and the video is publishable."""
    brain_mod.load(channel, "pilot")
    now = datetime.now().astimezone()
    results = []
    for video in db.videos(channel, ["scheduled"]):
        folder = export(channel, video["id"])
        due = datetime.fromisoformat(video["scheduled_at"]) <= now
        note = "exported (autopost off: upload by hand, then mark posted)"
        if due and config.autopost_enabled():
            metadata = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
            if metadata["placeholder_audio"]:
                note = "not uploaded: placeholder audio"
            else:
                try:
                    youtube.upload_short(folder / "final.mp4", metadata)
                    meta.publish_reel(folder / "final.mp4", metadata)
                except NotImplementedError as exc:
                    note = str(exc)
        db.log("pilot", channel, note, video_id=video["id"])
        results.append((video["id"], video["scheduled_at"], note))
    return results
