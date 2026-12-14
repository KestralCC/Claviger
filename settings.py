"""Preferenze non sensibili (lingua, tempi di blocco): %USERPROFILE%\\.claviger\\config.json."""
import json, os
from pathlib import Path

PATH = Path.home() / ".claviger" / "config.json"
DEFAULTS = {"language": None, "lock_min": 5, "clip_s": 30}
LOCK_CHOICES, CLIP_CHOICES = (1, 5, 15, 30), (15, 30, 60)

def load(path=None):
    try:
        data = json.loads(Path(path or PATH).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    cfg = dict(DEFAULTS)
    if isinstance(data, dict):
        cfg.update({k: data[k] for k in DEFAULTS if k in data})
    if cfg["lock_min"] not in LOCK_CHOICES:
        cfg["lock_min"] = DEFAULTS["lock_min"]
    if cfg["clip_s"] not in CLIP_CHOICES:
        cfg["clip_s"] = DEFAULTS["clip_s"]
    if not isinstance(cfg["language"], str):
        cfg["language"] = None
    return cfg

def save(cfg, path=None):
    path = Path(path or PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    os.replace(tmp, path)
