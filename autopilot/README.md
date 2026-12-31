# Faceless Shorts & Reels autopilot

Two channels, one local app. Research → script → voice and shots → QA → your approval →
export. Nothing is posted for you: `ENABLE_AUTOPOST=false`, and the upload adapters are stubs.

## Setup

Needs Python 3.10+ and FFmpeg with libass (Windows: `winget install Gyan.FFmpeg`,
Mac: `brew install ffmpeg-full`, Linux: `sudo apt install ffmpeg`). Blender is optional.

```bash
cd autopilot
python -m venv .venv
.venv\Scripts\activate          # Windows.  Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
python autopilot.py doctor      # shows what was found on this computer
python autopilot.py serve       # http://127.0.0.1:8765
```

## Make videos

In the dashboard press **Run Next Batch**, or from the terminal:

```bash
python autopilot.py batch --channel powerthroughtimetv
```

**Use your own voice:** read the script, save it as `.wav` or `.mp3`, then run `snip` with
`--voice` and `chief` (below). Later re-renders keep that recording. A scheduled video must be
unscheduled first (button on the card, or `python autopilot.py unschedule --channel ... --video-id N`).

One stage at a time (each can be re-run):

```bash
python autopilot.py kestrel --channel firestartfiles --topic "The Minus World glitch" --source <url>
python autopilot.py quill   --channel firestartfiles
python autopilot.py snip    --channel firestartfiles --video-id 3 --voice my_take.wav
python autopilot.py chief   --channel firestartfiles --video-id 3
python autopilot.py pilot   --channel firestartfiles
```

## What needs a key, and what works without

| Feature | Without setup | To enable |
|---|---|---|
| Scripts | One fact-checked script per channel (`seeds.yaml`). Other topics become "needs script" cards you can edit | `pip install anthropic`, set `ANTHROPIC_API_KEY` and `LLM_MODEL` |
| Voice | Placeholder tones, flagged "not publishable" | `--voice file.wav`, or ElevenLabs keys |
| Word timings | Estimated | `pip install faster-whisper "av<17"` |
| Research | Built-in seed topics, or `--topic` | add Shorts URLs to `competitors` in `channel.yaml` |
| Posting | Export folder, you upload, then **Mark posted** | not implemented yet (`app/adapters/`) |

**Run Next Batch stops after the built-in script for each channel** until you add an LLM key
or more scripts to `seeds.yaml`.

## Where to change things

- `channels/<slug>/brain/*.md`: the rules. The ```yaml block in each file is enforced by code;
  the prose is what the LLM reads. Also editable in the dashboard (**Edit brain**).
- `channels/<slug>/channel.yaml`: handle, posting times, accent colour, competitors.
- `channels/<slug>/assets/`: your footage and stills. Point a shot at one with
  `"params": {"footage": "clip.mp4", "start": 12}` or `{"image": "map.png"}`.
  `music.mp3` here replaces the generated music bed. Only use material you have the rights to.
- `channels/<slug>/blender_templates/`: `manifest.json` lists the only parameters that get
  swapped. The `.blend` is generated on first use; you can restyle it in Blender as long as
  the object names stay the same.
- `assets/fonts/`: drop in `Montserrat-ExtraBold.ttf` (or your own) for captions.

## QA gate

A card reaches **Needs you** only if it passes: 1080x1920 / 30 fps / H.264 + AAC, 25–55 s,
about -14 LUFS without clipping, "you" spoken in the first 2 s with no date or intro,
no question or call to action at the end, captions measured inside the safe zone, spelling,
and no frozen picture. Warnings (placeholder voice, Blender fallback) don't block.

QA cannot tell whether a fact is true or a video is good. Watch it and check the sources.

## Blender speed

Eevee needs a graphics card to be quick. On a machine with none, one 4-second shot took
about 5 minutes. A shot that fails or exceeds `BLENDER_TIMEOUT_SEC` becomes an FFmpeg shot.
Unchanged shots are cached.

## Tests

```bash
pip install pytest && python -m pytest tests
```
