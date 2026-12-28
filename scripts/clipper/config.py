"""Load settings: config.default.yaml < ./clipper.yaml < ./campaigns/<name>.yaml < CLI flags."""
from __future__ import annotations

import copy
from pathlib import Path

import yaml

from .util import ClipperError, slugify

PLUGIN_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = PLUGIN_ROOT / "config.default.yaml"

# Campaign-file keys that override top-level settings.
CAMPAIGN_TOP_LEVEL = {"min_seconds", "max_seconds", "reframe", "clips_per_video", "niche",
                      "language", "split", "captions", "variation", "schedule"}
CAMPAIGN_FIELDS = {"name", "brief", "required_mentions", "required_hashtags", "extra_hashtags",
                   "banned_words", "notes"}


def deep_merge(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def _load_yaml(path: Path) -> dict:
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise ClipperError(f"{path} has a formatting error: {e}")
    if not isinstance(data, dict):
        raise ClipperError(f"{path} should contain settings like `key: value`.")
    return data


def find_campaign(name: str, cwd: Path | None = None) -> Path | None:
    cwd = Path(cwd or Path.cwd())
    p = Path(name)
    if p.suffix in (".yaml", ".yml") and p.exists():
        return p
    for cand in (cwd / "campaigns" / f"{name}.yaml", cwd / "campaigns" / f"{name}.yml",
                 cwd / "campaigns" / f"{slugify(name)}.yaml"):
        if cand.exists():
            return cand
    return None


def _box(value, name: str) -> list[float]:
    """'0.7,0.02,0.28,0.3' or [0.7, 0.02, 0.28, 0.3] -> list of floats."""
    try:
        left, top, w, h = [float(v) for v in (value.split(",") if isinstance(value, str) else value)]
        if 0 <= left < 1 and 0 <= top < 1 and 0 < w <= 1 and 0 < h <= 1:
            return [left, top, w, h]
    except (TypeError, ValueError):
        pass
    raise ClipperError(f"{name} needs 4 numbers from 0 to 1: left,top,width,height, "
                       f"e.g. 0.70,0.02,0.28,0.30 (got {value!r}).")


def _fit_lengths(cfg: dict, given: dict) -> dict:
    """Keep min_seconds <= max_seconds. The limit set in `given` (the newest settings) wins."""
    lo, hi = float(cfg["min_seconds"]), float(cfg["max_seconds"])
    if lo > hi:
        has_lo, has_hi = (given.get(k) not in (None, "") for k in ("min_seconds", "max_seconds"))
        if has_lo and has_hi:
            cfg["min_seconds"], cfg["max_seconds"] = hi, lo  # typed the wrong way round
        elif has_lo:
            cfg["max_seconds"] = lo * 1.5
        else:
            cfg["min_seconds"] = hi / 2
    return cfg


def _caption_style(*layers: dict) -> dict:
    """The preset for captions.style, taken from the first layer that names one."""
    from .captions import STYLES
    name = next((s for s in ((layer.get("captions") or {}).get("style") for layer in layers) if s), "classic")
    if name not in STYLES:
        raise ClipperError(f"captions.style must be one of: {', '.join(STYLES)} (got {name!r}).")
    return {**STYLES[name], "style": name}


def apply_campaign(cfg: dict, campaign: dict) -> dict:
    top = {k: v for k, v in campaign.items() if k in CAMPAIGN_TOP_LEVEL and v not in (None, "")}
    camp = {k: v for k, v in campaign.items() if k in CAMPAIGN_FIELDS}
    nested = campaign.get("campaign") if isinstance(campaign.get("campaign"), dict) else {}
    cfg = deep_merge(cfg, top)
    cfg["campaign"] = deep_merge(cfg.get("campaign") or {}, {**nested, **camp})
    for key in ("required_mentions", "required_hashtags", "extra_hashtags", "banned_words"):
        val = cfg["campaign"].get(key) or []
        if isinstance(val, str):
            val = [x.strip() for x in val.replace(",", " ").split() if x.strip()]
        cfg["campaign"][key] = list(val)
    return cfg


def load_config(cwd: Path | None = None, campaign: str | None = None,
                overrides: dict | None = None) -> dict:
    cwd = Path(cwd or Path.cwd())
    cfg = _load_yaml(DEFAULT_CONFIG)
    user = cwd / "clipper.yaml"
    user_cfg = _load_yaml(user) if user.exists() else {}
    # The performance profile sits between the defaults and the user's own settings,
    # so a value set in clipper.yaml, a campaign or a CLI flag always wins over it.
    from .perf import LITE_PRESET, resolve_profile
    requested = (overrides or {}).get("performance") or user_cfg.get("performance") or cfg.get("performance")
    profile = resolve_profile(requested)
    if profile["name"] == "lite":
        cfg = deep_merge(cfg, LITE_PRESET)
    camp_path, camp_cfg = None, {}
    if campaign:
        camp_path = find_campaign(campaign, cwd)
        camp_cfg = _load_yaml(camp_path) if camp_path else {}
    cfg = deep_merge(cfg, {"captions": _caption_style(overrides or {}, camp_cfg, user_cfg)})
    cfg = _fit_lengths(deep_merge(cfg, user_cfg), user_cfg)
    cfg["_profile"] = profile
    cfg = apply_campaign(cfg, {})
    if campaign:
        if not camp_path:
            raise ClipperError(f"Campaign '{campaign}' not found. Expected ./campaigns/{campaign}.yaml "
                               f"(create it with /ai-clipper:campaign {campaign}).")
        data = camp_cfg
        data.setdefault("name", campaign)
        cfg = _fit_lengths(apply_campaign(cfg, data), data)
    if overrides:
        cfg = _fit_lengths(deep_merge(cfg, {k: v for k, v in overrides.items() if v is not None}), overrides)
    split = cfg.get("split") or {}
    for name in ("facecam_box", "gameplay_box"):
        if split.get(name) is not None:
            split[name] = _box(split[name], name)
    if cfg.get("reframe") not in ("face", "blur", "split"):
        raise ClipperError(f"reframe must be face, blur or split (got {cfg.get('reframe')!r}).")
    return cfg
