#!/usr/bin/env python3
"""Fast checks for bugs that once gave the wrong clip. No Whisper or internet needed.

    python3 tests/test_regressions.py     (after `clipper_cli.py setup`; it switches to that environment)
"""
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import tracemalloc
import unittest
import wave
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import setup_env  # noqa: E402

if __name__ == "__main__" and Path(sys.prefix).resolve() != setup_env.venv_dir().resolve() \
        and setup_env.venv_python().exists():
    sys.exit(subprocess.call([str(setup_env.venv_python()), *sys.argv]))

import numpy as np  # noqa: E402
import requests  # noqa: E402
from clipper import audio, cli, download, render, transcribe  # noqa: E402
from clipper.config import load_config  # noqa: E402
from clipper.download import default_out_dir  # noqa: E402
from clipper.outputs import schedule_times, write_outputs  # noqa: E402
from clipper.results import report  # noqa: E402
from clipper.select import _skip_filler, parse_llm_json, pick_moments, snap_moments  # noqa: E402
from clipper.util import ClipperError, banned_hits, media_info, write_json  # noqa: E402


def words(n):
    return [{"start": i * 0.5, "end": i * 0.5 + 0.4, "word": f"w{i}" + ("." if i % 6 == 5 else "")} for i in range(n)]


def meta(source="a", start=None, end=None, video="/x/source.mp4", window=(0.0, 20.0)):
    return {"request": {"source": source, "start": start, "end": end}, "video": video, "window": list(window)}


def ffmpeg(*args):
    subprocess.run([setup_env.ffmpeg_bin("ffmpeg"), "-loglevel", "error", "-y", *args], check=True)


class Regressions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def test_transcript_reused_only_for_same_request(self):
        calls = []

        def fake(*_a, **_k):
            calls.append(1)
            return [{"start": 0, "end": 1, "text": "", "words": words(2)}], "en"

        base = {"whisper_model": "small", "whisper_device": "cpu"}
        with mock.patch.object(transcribe, "_transcribe_fw", fake), mock.patch.object(audio, "read_wav"):
            for m, cfg, expected in [
                (meta(), base, 1), (meta(), base, 1),
                (meta(end=900.0), base, 2),
                (meta(source="b", end=900.0), base, 3),
                (meta(source="b", end=900.0), {**base, "whisper_model": "tiny"}, 4),
                (meta(source="b", end=900.0), {**base, "whisper_model": "tiny", "language": "es"}, 5),
                (meta(source="b", end=900.0), {**base, "whisper_model": "tiny", "language": "es"}, 5),
            ]:
                transcribe.transcribe(self.dir / "a.wav", self.dir, cfg, m)
                self.assertEqual(len(calls), expected)

    def test_audio_and_loudness_follow_the_video_range(self):
        src = self.dir / "source.mp4"
        results = []
        for start, volume in ((0.0, "1"), (60.0, "0.01")):  # same file name and length, other range
            ffmpeg("-f", "lavfi", "-i", f"sine=duration=20,volume={volume}", "-c:a", "aac", str(src))
            m = meta(start=start, end=start + 20, video=str(src))
            results.append(audio.compute_loudness(audio.extract_wav(m, self.dir), self.dir, m)["mean_db"])
        self.assertGreater(results[0], results[1] + 20)

    def test_render_refuses_another_videos_transcript(self):
        write_json(self.dir / "meta.json", meta(source="b"))
        write_json(self.dir / "transcript.json", {"media": meta(source="a"), "segments": []})
        with self.assertRaises(ClipperError):
            cli._transcript(self.dir)

    def test_folder_names_do_not_clash(self):
        infos = [{"title": "मेरा पॉडकास्ट", "id": "a1", "source": "u1"}, {"title": "日本語の動画", "id": "b2", "source": "u2"},
                 {"title": "Weekly show", "id": "c3", "source": "u3"}, {"title": "Weekly show", "id": "d4", "source": "u4"},
                 {"title": "Weekly show", "id": None, "source": "/one/Weekly show.mp4"},
                 {"title": "Weekly show", "id": None, "source": "/two/Weekly show.mp4"}]
        dirs = [default_out_dir(i, self.dir) for i in infos]
        self.assertEqual(len(set(dirs)), len(infos))
        self.assertEqual(dirs[0], default_out_dir(infos[0], self.dir))

    def test_clip_is_rendered_again_when_it_changes(self):
        video = self.dir / "v.mp4"
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=12", "-f", "lavfi", "-i",
               "sine=duration=12", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(video))
        m = {**meta(video=str(video)), "title": "t", "width": 320, "height": 180}
        cfg = load_config(self.dir, overrides={"performance": "normal", "reframe": "blur",
                                               "video": {"preset": "ultrafast"}})
        out = self.dir / "clips" / "01_same.mp4"

        def go(start, end):
            render.render_clips(m, [{"start": start, "end": end, "title": "Same"}], words(24), self.dir, cfg)
            return media_info(out)["duration"], out.stat().st_mtime_ns

        first = go(0, 2)
        self.assertEqual(go(0, 2), first)  # nothing changed: reused
        second = go(4, 8)
        self.assertAlmostEqual(first[0], 2, delta=0.2)
        self.assertAlmostEqual(second[0], 4, delta=0.2)
        out.write_bytes(b"\0" * 5000)      # broken file: made again
        self.assertAlmostEqual(go(4, 8)[0], 4, delta=0.2)
        self.assertEqual([p.name for p in out.parent.iterdir()], [out.name])

    def test_quiet_sound_is_raised_and_no_sound_is_fine(self):
        def loudness(path):
            err = subprocess.run([setup_env.ffmpeg_bin("ffmpeg"), "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                                 capture_output=True, text=True).stderr
            return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
        cfg = load_config(self.dir, overrides={"performance": "normal", "reframe": "blur", "video": {"preset": "ultrafast"}})
        for name, sound in (("quiet", ["-f", "lavfi", "-i", "sine=duration=8,volume=-15dB", "-c:a", "aac"]), ("none", [])):
            video = self.dir / f"{name}.mp4"
            ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=8", *sound,
                   "-c:v", "libx264", "-preset", "ultrafast", str(video))
            m = {**meta(video=str(video)), "title": name, "width": 320, "height": 180}
            render.render_clips(m, [{"start": 0, "end": 6, "title": name}], words(24), self.dir, cfg)
            out = self.dir / "clips" / f"01_{name}.mp4"
            self.assertEqual(media_info(out)["has_audio"], bool(sound))
            if sound:
                self.assertLess(loudness(video), -30)
                self.assertAlmostEqual(loudness(out), -14, delta=2)

    def test_banned_words_drop_the_moment(self):
        ws = words(120)
        ws[10]["word"] = "Competitor"
        cfg = {"min_seconds": 5, "max_seconds": 20, "campaign": {"banned_words": ["competitor"]}}
        clean, warnings = snap_moments([{"start": 0, "end": 12, "title": "bad"},
                                        {"start": 30, "end": 42, "title": "good"}], ws, cfg)
        self.assertEqual([c["title"] for c in clean], ["good"])
        self.assertTrue(any("competitor" in w for w in warnings))

    def test_banned_words_match_whole_terms(self):
        def hits(text, *banned):
            return banned_hits(text, {"campaign": {"banned_words": list(banned)}})
        self.assertEqual(hits("This is an #ad today", "#ad"), ["#ad"])
        self.assertEqual(hits("I don\u2019t know", "don't"), ["don't"])
        self.assertEqual(hits("We won 100 times", 100), ["100"])
        self.assertEqual(hits("adding #adventure to classics", "ad", "#ad", "class"), [])

    def test_banned_word_in_a_written_caption_is_flagged(self):
        clips = [{"file": f"clips/{i}.mp4", "title": t, "score": 8, "start": 0, "end": 30, "duration": 30,
                  "captions": [c, "b", "c"]} for i, (t, c) in enumerate([("Bad", "Guaranteed results"), ("Good", "a")])]
        data = write_outputs(self.dir, {"title": "t"}, clips, {"campaign": {"banned_words": ["guaranteed"]}}, [])
        self.assertEqual([c["banned_hits"] for c in data["clips"]], [["guaranteed"], []])
        self.assertEqual(len(data["warnings"]), 1)
        self.assertIn("'Bad'", data["warnings"][0])

    def test_clip_keeps_the_line_it_was_picked_for(self):
        def timed(text, start):
            return [{"start": start + i * 0.4, "end": start + i * 0.4 + 0.35, "word": w} for i, w in enumerate(text.split())]
        ws = (timed("That is where we are right now.", 0.0)
              + timed("Well, you know, everybody wants to know how that works in space.", 3.0)
              + timed("And how will it work here?", 7.9) + timed("It has a working toilet on board now.", 10.5))
        cfg = {"min_seconds": 5, "max_seconds": 20}
        # Asked for the middle of the good line, 2 s before the next sentence: keep the good line.
        clean, _ = snap_moments([{"start": 5.9, "end": 13.6, "title": "x"}], ws, cfg)
        self.assertTrue(clean[0]["opening"].startswith("everybody wants to know"), clean[0]["opening"])
        self.assertTrue(clean[0]["closing"].endswith("on board now."))

    def test_opening_filler_is_skipped(self):
        def opening(text):
            ws = [{"word": w} for w in text.split()]
            return " ".join(w["word"] for w in ws[_skip_filler(ws, 0, len(ws) - 1):])
        self.assertEqual(opening("And you know, folks often talk"), "folks often talk")
        self.assertEqual(opening("So mine was Dr. Bob"), "mine was Dr. Bob")
        for keep in ("So far it works", "Well done to you", "You know what happened", "Nobody listened"):
            self.assertEqual(opening(keep), keep)

    def test_caption_styles(self):
        def caps(user="", **over):
            (self.dir / "clipper.yaml").write_text(user, encoding="utf-8")
            return load_config(self.dir, overrides=over)["captions"]
        self.assertEqual((caps()["style"], caps()["font_size"], caps()["karaoke"]), ("classic", 82, True))
        self.assertEqual(caps(captions={"style": "pop"})["words_per_line"], 1)
        mine = caps("captions: {style: box, font_size: 50}")
        self.assertEqual((mine["font_size"], mine["background"]), (50, True))  # own settings win
        with self.assertRaises(ClipperError):
            caps("captions: {style: fancy}")

    def test_results_report(self):
        f = self.dir / "q.csv"
        rows = ["title,platform,score,seconds,views", "A,tiktok,9,25,\"3,000\"", "B,tiktok,7,40,1k", "C,tiktok,5,50,500",
                "D,youtube,9,25,", "E,youtube,6,33,1.2M"]
        f.write_text("\n".join(rows), encoding="utf-8")
        text = report([f])
        self.assertIn("4 posts with views", text)
        self.assertIn("Too few", text)
        self.assertIn("3.0x  A (tiktok, 3,000 views)", text)
        for bad in (rows[:1], [rows[0], "A,tiktok,9,25,lots"], ["title,views", "A,5"]):
            f.write_text("\n".join(bad), encoding="utf-8")
            with self.assertRaises(ClipperError):
                report([f])

    def test_curly_quotes_in_captions(self):
        caption = "“I got fired before lunch” – that’s it"
        good = json.dumps([{"start": 1, "end": 30, "title": "A", "captions": [caption]}], ensure_ascii=False)
        for text in (good, good[:-1] + ",]", f"Here you go:\n```json\n{good}\n```"):
            self.assertEqual(parse_llm_json(text)[0]["captions"], [caption])
        self.assertEqual(parse_llm_json("[{“start”: 5, “end”: 30, “title”: “B”}]")[0]["title"], "B")

    def test_one_bad_link_does_not_stop_the_list(self):
        good = self.dir / "good.mp4"
        good.write_bytes(b"x")
        links = self.dir / "links.txt"
        links.write_text(f"{self.dir / 'missing.mp4'}\n{good}\n", encoding="utf-8")
        info = {"duration": 60.0, "has_video": True, "has_audio": True}
        for command in (["probe", str(links)], ["prepare", str(links), "--out", str(self.dir / "out")]):
            out = io.StringIO()
            with mock.patch.object(download, "media_info", return_value=info), \
                    mock.patch.object(cli, "prepare_one", lambda src, a, cfg, folder: folder), \
                    contextlib.redirect_stdout(out):
                self.assertEqual(cli.main(command), 0)
            self.assertIn("FAILED: ", out.getvalue())
            self.assertIn("good-", out.getvalue())

    def _get(self, end, content=b"", error=None, has_audio=True, ext="mp4"):
        """get_video() for a link, with the download itself faked."""
        def fake_download(_url, folder, *_a):
            (folder / f"source.{ext}").write_bytes(content)
            if error:
                raise ClipperError(error)
        with mock.patch.object(download, "probe", return_value={"title": "T", "is_live": False}), \
                mock.patch.object(download, "_download", fake_download), \
                mock.patch.object(download, "media_info", return_value={"duration": 9.0, "has_audio": has_audio}):
            return download.get_video("https://example.com/v", self.dir, {}, None, end)

    def test_failed_download_keeps_the_old_video(self):
        old = self._get(None, b"old")
        for bad in ({"error": "connection lost"}, {"has_audio": False}):
            with self.assertRaises(ClipperError):
                self._get(30.0, b"half", **bad)
            self.assertEqual(Path(old["video"]).read_bytes(), b"old")
            self.assertEqual(self._get(None, error="must not download"), old)  # still cached
        new = self._get(30.0, b"new", ext="webm")
        self.assertEqual(Path(new["video"]).read_bytes(), b"new")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["meta.json", "source.webm"])

    def test_download_leaves_the_users_own_files(self):
        mine = self.dir / "source.mp4"
        mine.write_bytes(b"mine")
        for end, content in ((None, b"one"), (30.0, b"two")):
            got = self._get(end, content)
            self.assertEqual((mine.read_bytes(), Path(got["video"]).read_bytes()), (b"mine", content))
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["meta.json", "source-2.mp4", "source.mp4"])

    def test_busy_ai_service_keeps_the_other_parts(self):
        transcript = {"segments": [{"words": words(20000)}]}  # long enough for several parts
        cfg = {"min_seconds": 20, "max_seconds": 60}

        def pick(*statuses):
            replies = iter(statuses)

            def post(*_a, **_k):
                status = next(replies, statuses[-1])
                if status == "offline":
                    raise requests.ConnectionError("offline")
                body = json.dumps([{"start": 1, "end": 30, "title": "from AI"}])
                return mock.Mock(status_code=status, text="", json=lambda: {"choices": [{"message": {"content": body}}]})
            with mock.patch.object(requests, "post", side_effect=post) as p, \
                    mock.patch.dict("os.environ", {"GROQ_API_KEY": "test"}):
                return {m["title"] for m in pick_moments(transcript, {}, cfg, 3, "groq")}, p.call_count

        titles, calls = pick(200, 429, "offline", 200)
        self.assertEqual(titles, {"from AI"})
        self.assertGreaterEqual(calls, 3)          # carried on after the errors
        titles, _ = pick(429)                      # nothing worked: no-AI fallback
        self.assertTrue(titles and "from AI" not in titles)
        with self.assertRaises(ClipperError):      # wrong key: say so, don't hide it
            pick(401)

    def test_typing_mistakes_get_a_friendly_error(self):
        write_json(self.dir / "meta.json", {**meta(), "title": "t"})
        write_json(self.dir / "transcript.json", {"segments": [{"words": words(40)}]})
        d = str(self.dir)
        for args, hint in [(["probe", "v.mp4", "--start", "1h"], "h:mm:ss"),
                           (["prepare", "v.mp4", "--end", "nan"], "h:mm:ss"),
                           (["frame", d, "--at", "1:xx"], "h:mm:ss"),
                           (["transcript", d, "--chunk", "abc"], "number from 1 to 1"),
                           (["render", d, "--facecam-box", "0.7,0.02,0.28"], "4 numbers"),
                           (["render", d, "--facecam-box", "1400,20,500,300"], "4 numbers"),
                           (["render", d, "--gameplay-box", "a,b,c,d"], "4 numbers")]:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(cli.main(args), 2, args)
            self.assertIn("ERROR: ", err.getvalue())
            self.assertIn(hint, err.getvalue())
        self.assertEqual([cli._time(t) for t in ("1:00:00", "2:05", "90", "90s", "0:00")], [3600, 125, 90, 90, 0])

    def test_long_audio_does_not_fill_the_memory(self):
        seconds = 600
        wav = self.dir / "a.wav"
        tone = (np.sin(np.arange(audio.SR) * 0.17) * 16000).astype(np.int16)
        with wave.open(str(wav), "wb") as w:
            w.setparams((1, 2, audio.SR, 0, "NONE", ""))
            for i in range(seconds):
                w.writeframes((tone if i == 300 else tone // 50).tobytes())
            w.writeframes(tone[:100].tobytes())  # a last, partly filled second
        size = seconds * audio.SR * 4            # the whole file as float samples

        def peak(fn):
            tracemalloc.start()
            try:
                return fn(), tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()

        loud, used = peak(lambda: audio.compute_loudness(wav, self.dir, meta(window=(10.0, 610.0))))
        self.assertLess(used, size * 0.1)
        self.assertEqual(len(loud["db"]), seconds + 1)
        self.assertIn(310.0, loud["peaks"])
        samples, used = peak(lambda: audio.read_wav(wav))
        self.assertLess(used, size * 1.2)
        self.assertEqual(len(samples), seconds * audio.SR + 100)
        np.testing.assert_array_equal(samples[300 * audio.SR:301 * audio.SR], tone.astype(np.float32) / 32768)

    def test_post_times_stay_in_the_day_and_never_clash(self):
        times = schedule_times(20, {"schedule": {"posts_per_day": 8, "first_post_hour": 10, "hours_between_posts": 4}})
        self.assertEqual(times, sorted(set(times)))
        self.assertEqual({t[-5:] for t in times}, {"10:00", "14:00", "18:00", "22:00"})
        usual = schedule_times(4, {"schedule": {}})
        self.assertEqual([t[-5:] for t in usual], ["10:00", "14:00", "18:00", "10:00"])

    def test_numbers_and_hyphens_stay_in_one_word(self):
        def join(*parts):
            return [w["word"] for w in transcribe._words([(i, i + 1, t, 0.9) for i, t in enumerate(parts)], 0.0)]
        self.assertEqual(join(" than", " $12", ",000", " in", " 2", ".5", " long", "-term", " 75", "%"),
                         ["than", "$12,000", "in", "2.5", "long-term", "75%"])
        self.assertEqual(join("今日", "は", "いい"), ["今日", "は", "いい"])
        self.assertEqual(transcribe._words([(1, 2, " $12", 1), (2, 3, ",000", 1)], 10.0)[0]["end"], 13.0)

    def test_length_limits(self):
        def limits(user="", **over):
            (self.dir / "clipper.yaml").write_text(user, encoding="utf-8")
            c = load_config(self.dir, overrides={"performance": "normal", **over})
            return c["min_seconds"], c["max_seconds"]
        self.assertEqual(limits(), (20, 60))
        self.assertEqual(limits(max_seconds=15.0), (7.5, 15.0))
        self.assertEqual(limits("max_seconds: 15"), (7.5, 15))
        self.assertEqual(limits(min_seconds=90.0), (90.0, 135.0))
        self.assertEqual(limits(min_seconds=50.0, max_seconds=30.0), (30.0, 50.0))


if __name__ == "__main__":
    unittest.main()
