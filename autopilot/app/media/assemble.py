"""Concatenate shot clips, mix and loudness-normalise audio, burn captions."""
import json
import re

from . import ffmpeg

TARGET_LUFS, TRUE_PEAK = -14.0, -1.5

MUSIC = {
    "drone": "0.30*sin(2*PI*55*t)+0.22*sin(2*PI*82.5*t)*(0.6+0.4*sin(2*PI*0.21*t))+0.12*sin(2*PI*110.4*t)",
    "pulse": "0.45*sin(2*PI*65*t)*exp(-7*mod(t,0.47))+0.18*sin(2*PI*196*t)*exp(-12*mod(t+0.235,0.47))+0.10*sin(2*PI*98*t)",
}


def make_music(mood, seconds, path):
    expr = MUSIC.get(mood, MUSIC["drone"])
    ffmpeg.run(["-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={seconds:.3f}", path.resolve()])


def mix_audio(work, seconds, music_path, level_db):
    """voice + ducked music -> two-pass loudnorm -> work/mix.wav"""
    voice = f"[0:a]apad,atrim=0:{seconds:.3f},aresample=48000,asplit=2[voice][key]"
    music = (f"[1:a]aresample=48000,aloop=loop=-1:size=2e9,atrim=0:{seconds:.3f},loudnorm=I=-20:TP=-2,"
             f"aresample=48000,volume={float(level_db)}dB[bed]")
    graph = (f"{voice};{music};[bed][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=250[ducked];"
             "[voice][ducked]amix=inputs=2:duration=first:normalize=0[mix]")
    ffmpeg.run(["-i", "voice.wav", "-i", str(music_path.resolve()), "-filter_complex", graph,
                "-map", "[mix]", "-ac", "2", "premix.wav"], cwd=work)
    base = f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA=11"
    report = ffmpeg.run(["-i", "premix.wav", "-af", base + ":print_format=json", "-f", "null", "-"], cwd=work)
    stats = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", report)[-1])
    second = (f"{base}:measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
              f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
              f"offset={stats['target_offset']}:linear=true,aresample=48000")
    ffmpeg.run(["-i", "premix.wav", "-af", second, "-ac", "2", "mix.wav"], cwd=work)


def final_video(work, clips, seconds, out_name="final.mp4"):
    listing = "".join(f"file '{c.relative_to(work).as_posix()}'\n" for c in clips)
    (work / "clips.txt").write_text(listing, encoding="utf-8")
    ffmpeg.run(["-f", "concat", "-safe", "0", "-i", "clips.txt", "-i", "mix.wav",
                "-vf", "ass=captions.ass:fontsdir=fonts,format=yuv420p",
                "-map", "0:v:0", "-map", "1:a:0", "-t", f"{seconds:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out_name], cwd=work)
    return work / out_name
