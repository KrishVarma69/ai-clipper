import json

import pytest
from fastapi.testclient import TestClient

from app import brain, config, db, rules
from app.media import blender_runner, captions, voice
from app.server import app
from app.stages import chief, kestrel, pilot, quill, snip

HISTORY, GAMING = config.CHANNELS
POST = {"X-Autopilot": "1"}


def script_for(channel):
    topic = kestrel.seeds(channel)[0]
    script = quill.seed_script(channel, topic["title"])
    script["sources"] = topic["sources"]
    return script


def reviewable(channel=HISTORY):
    """A card that looks rendered, without spending a minute on FFmpeg."""
    video_id = db.insert("videos", channel=channel, title="Test video", status="needs_you")
    quill.save_script(video_id, script_for(channel))
    work = config.video_dir(video_id)
    (work / "final.mp4").write_bytes(b"not really a video")
    db.update("videos", video_id, render={"file": "final.mp4", "seconds": 30, "shots": [], "audio": {"source": "placeholder"}})
    return video_id


@pytest.mark.parametrize("channel", config.CHANNELS)
def test_seed_scripts_pass_the_sop(channel):
    assert rules.script_problems(script_for(channel), brain.load(channel)) == []


@pytest.mark.parametrize("first", [
    "In 1919, a tank in Boston held molasses.",
    "January 15 was a warm day for you.",
    "1919 was the year you would not forget.",
    "Welcome back, today you will learn something.",
    "A tank in Boston is about to burst.",
])
def test_bad_hooks_are_blocked(first):
    assert rules.opener_problems(first, brain.load(HISTORY))


@pytest.mark.parametrize("last", [
    "What would you do?",
    "Comment below with your answer.",
    "Follow for more history.",
    "Subscribe before the next one.",
])
def test_engagement_bait_endings_are_blocked(last):
    assert rules.outro_problems([last], "caption", "title", brain.load(HISTORY))


def test_missing_brain_file_stops_every_stage(sandbox):
    (brain.brain_dir(HISTORY) / "hooks.md").unlink()
    for stage in (lambda: kestrel.run(HISTORY, "A flood"), lambda: quill.run(HISTORY), lambda: pilot.run(HISTORY)):
        with pytest.raises(brain.BrainError):
            stage()


def test_lane_gate():
    ok = kestrel.run(HISTORY, "The London Beer Flood")[0]
    off = kestrel.run(HISTORY, "Top 10 disasters ranking")[0]
    assert (ok["status"], off["status"]) == ("queued", "rejected_off_lane")
    with pytest.raises(ValueError):
        quill.run(HISTORY, off["id"])


def test_unknown_topic_without_llm_needs_a_script():
    topic = kestrel.run(HISTORY, "The London Beer Flood", ["https://example.org"])[0]
    assert db.get_video(quill.run(HISTORY, topic["id"]))["status"] == "needs_script"


def test_approve_schedules_and_exports(sandbox):
    video = pilot.approve(reviewable())
    folder = next((sandbox / "exports" / HISTORY).iterdir())
    assert sorted(p.name for p in folder.iterdir()) == ["caption.txt", "final.mp4", "metadata.json", "shot_sheet.md"]
    assert video["status"] == "scheduled"
    assert json.loads((folder / "metadata.json").read_text())["autopost"] is False
    assert "APPROVED" in (brain.brain_dir(HISTORY) / "feedback_log.md").read_text()
    assert pilot.approve(reviewable())["scheduled_at"] != video["scheduled_at"]


def test_reject_needs_reason_and_logs_it():
    video_id = reviewable(GAMING)
    with pytest.raises(ValueError):
        pilot.reject(video_id, "   ")
    pilot.reject(video_id, "hook is too slow")
    assert "reason: hook is too slow" in (brain.brain_dir(GAMING) / "feedback_log.md").read_text()
    with pytest.raises(ValueError):
        pilot.approve(video_id)
    with pytest.raises(ValueError):
        snip.run(GAMING, video_id)


def test_metrics_only_on_posted():
    video_id = reviewable()
    with pytest.raises(ValueError):
        pilot.set_metrics(video_id, 80, 90)
    pilot.approve(video_id)
    pilot.mark_posted(video_id)
    pilot.set_metrics(video_id, 80, 112)
    assert db.get_video(video_id)["apv_pct"] == 112


def test_blender_parameters_are_whitelisted():
    values = blender_runner.clean_params(HISTORY, "prop_reveal", {
        "text": "x" * 200, "camera_move": "teleport", "accent_color": "red; import os", "duration_sec": 999, "evil": 1})
    assert len(values["text"]) == 40 and values["camera_move"] == "push_in"
    assert values["accent_color"] == "#FFD400" and values["duration_sec"] == 10 and "evil" not in values
    with pytest.raises(ValueError):
        blender_runner.clean_params(HISTORY, "prop_reveal", {"texture_path": "../../../.env"})


def test_blender_missing_falls_back(monkeypatch, tmp_path):
    monkeypatch.setenv("BLENDER_PATH", str(tmp_path / "nope"))
    ok, reason = blender_runner.render(HISTORY, {}, 1, tmp_path / "x.mp4")
    assert not ok and "not installed" in reason


def test_dashboard_rejects_cross_site_requests():
    client = TestClient(app)
    video_id = reviewable()
    assert client.post(f"/api/videos/{video_id}/approve").status_code == 403
    assert client.get("/api/board", headers={"host": "evil.example"}).status_code == 403
    assert client.get(f"/api/brain/{HISTORY}/..%2F..%2F.env").status_code == 404
    assert client.post(f"/api/videos/{video_id}/approve", headers=POST).status_code == 200


def test_editing_a_script_pulls_it_out_of_review():
    client = TestClient(app)
    video_id = reviewable()
    bad = client.put(f"/api/videos/{video_id}/script", headers=POST, json={"text": "{not json"})
    good = client.put(f"/api/videos/{video_id}/script", headers=POST, json={"text": json.dumps(script_for(HISTORY))})
    assert (bad.status_code, good.status_code) == (400, 200)
    assert db.get_video(video_id)["status"] == "scripted"


def test_broken_brain_edit_is_rolled_back():
    client = TestClient(app)
    before = (brain.brain_dir(HISTORY) / "style.md").read_text()
    res = client.put(f"/api/brain/{HISTORY}/style.md", headers=POST, json={"text": "```yaml\n: [\n```\n"})
    assert res.status_code == 400 and (brain.brain_dir(HISTORY) / "style.md").read_text() == before


def test_whisper_alignment_keeps_script_spelling():
    heard = [{"word": w, "start": i * 0.5, "end": i * 0.5 + 0.4} for i, w in enumerate("you here rivets pop".split())]
    words, match = voice.align(["You hear rivets pop."], heard, 2.0)
    assert [w["word"] for w in words] == ["You", "hear", "rivets", "pop."]
    assert match == 0.75 and words[1]["start"] == pytest.approx(0.4)


def test_end_to_end_without_blender(monkeypatch, tmp_path):
    """Real FFmpeg render: fallback is used, and QA passes."""
    monkeypatch.setenv("BLENDER_PATH", str(tmp_path / "nope"))
    kestrel.run(GAMING)
    video_id = quill.run(GAMING)
    snip.run(GAMING, video_id)
    checks = chief.run(GAMING, video_id)
    assert [c for c in checks if c["status"] == "fail"] == []
    video = db.get_video(video_id)
    assert video["status"] == "needs_you"
    assert any(s["fallback_reason"] for s in video["render"]["shots"])
    assert captions.safe_zone({})["bottom"] == 420


def test_unschedule_returns_to_review_and_removes_the_export(sandbox):
    video_id = reviewable()
    pilot.approve(video_id)
    pilot.unschedule(video_id)
    video = db.get_video(video_id)
    assert (video["status"], video["scheduled_at"]) == ("needs_you", None)
    assert list((sandbox / "exports" / HISTORY).iterdir()) == []
    with pytest.raises(ValueError):
        pilot.unschedule(video_id)


def test_wrong_voice_path_leaves_the_card_alone():
    video_id = reviewable()
    with pytest.raises(ValueError, match="voice file not found"):
        snip.run(HISTORY, video_id, "no/such/file.wav")
    assert db.get_video(video_id)["status"] == "needs_you"
