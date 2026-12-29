"""Optional LLM script writer (official Anthropic SDK). Off unless configured."""
import json

from . import config

SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["title", "caption", "hashtags", "source_notes", "shots"],
    "properties": {
        "title": {"type": "string"}, "caption": {"type": "string"},
        "hashtags": {"type": "array", "items": {"type": "string"}},
        "source_notes": {"type": "array", "items": {"type": "string"}},
        "shots": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["sentence", "highlight", "renderer", "shot", "camera", "params"],
            "properties": {
                "sentence": {"type": "string"},
                "highlight": {"type": "array", "items": {"type": "string"}},
                "renderer": {"type": "string", "enum": ["ffmpeg", "blender", "ai_clip"]},
                "shot": {"type": "string"},
                "camera": {"type": "string"},
                "params": {"type": "object", "additionalProperties": False, "required": ["scene"], "properties": {
                    "scene": {"type": "string"}, "text": {"type": "string"}, "number": {"type": "string"},
                    "label": {"type": "string"}, "tone": {"type": "string"}}},
            }}},
    },
}


def available():
    if not (config.env("ANTHROPIC_API_KEY") and config.env("LLM_MODEL")):
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return True


def write_script(brain, topic, scenes, cameras, problems=()):
    import anthropic

    system = ("You are quill, a YouTube Shorts script writer. Follow every rule in these channel files.\n\n"
              + brain.prompt_text())
    task = (f"Topic: {topic['title']}\nSources provided: {json.dumps(topic['source_links'])}\n"
            "Write 10-14 shots, 85-120 words in total. One sentence per shot, each with its own visible action. "
            "The first sentence is a crisis already in progress and says 'you'. Stop on the last fact: no outro. "
            "State only facts the sources support; put them in source_notes. "
            f"params.scene must be one of {scenes}; camera one of {list(cameras)}. "
            "Use renderer 'blender' for at most one prop reveal (scene 'prop'), otherwise 'ffmpeg'.")
    if problems:
        task += "\nYour previous draft failed these checks, fix all of them: " + "; ".join(problems)
    with anthropic.Anthropic().messages.stream(
            model=config.env("LLM_MODEL"), max_tokens=16000, system=system,
            messages=[{"role": "user", "content": task}],
            output_config={"format": {"type": "json_schema", "schema": SCHEMA}}) as stream:
        response = stream.get_final_message()
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"the model stopped early ({response.stop_reason}); no script written")
    return json.loads(next(b.text for b in response.content if b.type == "text"))
