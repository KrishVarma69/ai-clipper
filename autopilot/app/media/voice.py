"""Voiceover and word timings.

Order: your own file (--voice) > ElevenLabs (if configured) > placeholder tones.
Real audio is timed with faster-whisper; the script's spelling is always kept.
"""
import difflib
import math
import re
import shutil
import struct
import wave

import httpx

from .. import config
from . import ffmpeg

RATE = 48000


def tokens(text):
    return re.findall(r"\S+", text)


def norm(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


def mock_timings(sentences):
    words, t = [], 0.05
    for s_index, sentence in enumerate(sentences):
        for token in tokens(sentence):
            length = 0.15 + 0.036 * max(1, len(norm(token)))
            words.append({"word": token, "start": round(t, 3), "end": round(t + length, 3), "sentence": s_index})
            t += length + (0.22 if token[-1] in ".!?" else 0.12 if token[-1] in ",;:" else 0.02)
    return words


def placeholder_wav(words, path, pitch):
    """A soft tone per word, so timing and ducking can be checked by ear."""
    total = words[-1]["end"] + 0.15
    samples = [0.0] * int(total * RATE)
    for i, w in enumerate(words):
        first, last = int(w["start"] * RATE), int(w["end"] * RATE)
        freq = pitch * (1 + 0.12 * math.sin(i * 1.7))
        for n in range(first, min(last, len(samples))):
            k = (n - first) / max(1, last - first)
            env = math.sin(math.pi * k) ** 0.6
            phase = math.tau * freq * n / RATE
            samples[n] = 0.22 * env * (math.sin(phase) + 0.5 * math.sin(2 * phase) + 0.25 * math.sin(3 * phase))
    with wave.open(str(path), "wb") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(RATE)
        fh.writeframes(struct.pack(f"<{len(samples)}h", *(int(s * 32767 * 0.9) for s in samples)))


def elevenlabs(channel, text, path):
    key = config.env("ELEVENLABS_API_KEY")
    voice = config.env(f"ELEVENLABS_VOICE_ID_{channel.upper()}")
    if not (key and voice):
        return False
    response = httpx.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}", headers={"xi-api-key": key},
                          json={"text": text, "model_id": "eleven_multilingual_v2"}, timeout=180)
    if response.status_code != 200:
        raise RuntimeError(f"ElevenLabs returned {response.status_code}: {response.text[:300]}")
    path.write_bytes(response.content)
    return True


def whisper_words(path):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    model = WhisperModel(config.env("WHISPER_MODEL", "small"), compute_type="int8")
    segments, _ = model.transcribe(str(path), word_timestamps=True)
    return [{"word": w.word.strip(), "start": w.start, "end": w.end} for s in segments for w in (s.words or [])]


def align(sentences, heard, duration):
    """Give every script word a time from what Whisper heard. Returns (words, match ratio)."""
    words = [{"word": t, "sentence": i} for i, s in enumerate(sentences) for t in tokens(s)]
    matcher = difflib.SequenceMatcher(None, [norm(w["word"]) for w in words], [norm(w["word"]) for w in heard], autojunk=False)
    matched = 0
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            words[block.a + k].update(start=heard[block.b + k]["start"], end=heard[block.b + k]["end"])
            matched += 1
    i = 0
    while i < len(words):  # interpolate the words Whisper spelled differently
        if "start" in words[i]:
            i += 1
            continue
        j = i
        while j < len(words) and "start" not in words[j]:
            j += 1
        left = words[i - 1]["end"] if i else 0.0
        right = words[j]["start"] if j < len(words) else duration
        step = max(0.0, right - left) / (j - i)
        for k in range(i, j):
            words[k].update(start=left + step * (k - i), end=left + step * (k - i + 1))
        i = j
    return words, matched / max(1, len(words))


def proportional(sentences, duration):
    words = mock_timings(sentences)
    scale = duration / (words[-1]["end"] + 0.1)
    for w in words:
        w["start"], w["end"] = w["start"] * scale, w["end"] * scale
    return words


def produce(channel, sentences, work, voice_file=None, pitch=150):
    """Write work/voice.wav and return {words, source, timing, match}."""
    target = work / "voice.wav"
    source, raw = "placeholder", None
    if voice_file:
        raw = work / ("voice_input" + voice_file.suffix.lower())
        if voice_file.resolve() != raw.resolve():
            for old in work.glob("voice_input.*"):
                old.unlink()
            shutil.copyfile(voice_file, raw)
        source = "file"
    elif elevenlabs(channel, " ".join(sentences), work / "voice_tts.mp3"):
        raw, source = work / "voice_tts.mp3", "elevenlabs"
    if raw is None:
        words = mock_timings(sentences)
        placeholder_wav(words, target, pitch)
        return {"words": words, "source": source, "timing": "mock", "match": 1.0}
    ffmpeg.run(["-i", raw.resolve(), "-ac", "1", "-ar", RATE, target.resolve()])
    length = ffmpeg.duration(target)
    heard = whisper_words(target)
    if heard is None:
        return {"words": proportional(sentences, length), "source": source, "timing": "estimated", "match": None}
    words, match = align(sentences, heard, length)
    return {"words": words, "source": source, "timing": "whisper", "match": round(match, 3)}
