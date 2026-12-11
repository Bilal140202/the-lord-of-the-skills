"""Per-project state that lotr keeps inside the project itself.

Two small files, both under `.lotr/`:

  config.json     which agent tool this project uses, and whether that came
                  from you (`lotr framework set`) or from detection (`lotr init`)
  installed.json  exactly what lotr put on disk, so `lotr update` can tell
                  what it owns and what you have edited yourself

Nothing here is required for lotr to work. If the files are missing, lotr
falls back to detection and says so.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Optional

CONFIG_DIR = ".lotr"
CONFIG_FILE = "config.json"
MANIFEST_FILE = "installed.json"

# framework_source values in config.json
SOURCE_EXPLICIT = "explicit"   # you ran `lotr framework set`
SOURCE_AUTO = "auto"           # a snapshot from `lotr init`; detection still wins


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def config_path(project_root: Path | str = ".") -> Path:
    return Path(project_root) / CONFIG_DIR / CONFIG_FILE


def read_config(project_root: Path | str = ".") -> dict:
    """Read .lotr/config.json. Returns {} when missing or unreadable."""
    path = config_path(project_root)
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def write_config(project_root: Path | str = ".", **updates) -> Path:
    """Merge updates into .lotr/config.json and return the path written."""
    path = config_path(project_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = read_config(project_root)
    data.update(updates)
    data["updated_at"] = _now()
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def explicit_framework(project_root: Path | str = ".") -> Optional[str]:
    """The framework you pinned with `lotr framework set`, if any.

    Configs written before 1.5.0 have no framework_source. They only ever got
    there because you ran `framework set` (or init), and 1.4.x never read them,
    so honouring them now is the first time they take effect. Treat them as
    explicit and let `lotr framework reset` clear the pin.
    """
    cfg = read_config(project_root)
    if not cfg.get("framework"):
        return None
    if cfg.get("framework_source") in (None, SOURCE_EXPLICIT):
        return cfg["framework"]
    return None


def remembered_framework(project_root: Path | str = ".") -> Optional[str]:
    """A framework lotr recorded earlier, whatever its source."""
    return read_config(project_root).get("framework") or None


def manifest_path(project_root: Path | str = ".") -> Path:
    return Path(project_root) / CONFIG_DIR / MANIFEST_FILE


def read_manifest(project_root: Path | str = ".") -> Optional[dict]:
    path = manifest_path(project_root)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict) or not isinstance(data.get("skills"), dict):
        return None
    return data


def record_installs(project_root: Path | str, framework: str, entries: list,
                    lotr_version: str = "") -> Path:
    """Record installed skills.

    entries: list of dicts with id, dest, sha256, title, kingdom (dest and
    sha256 required). Existing entries for the same id are replaced.
    """
    path = manifest_path(project_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = read_manifest(project_root) or {"skills": {}}
    data["lotr_version"] = lotr_version
    data["framework"] = framework
    data["updated_at"] = _now()
    for entry in entries:
        if not entry.get("id") or not entry.get("dest"):
            continue
        data["skills"][entry["id"]] = {
            "dest": entry["dest"],
            "sha256": entry.get("sha256", ""),
            "title": entry.get("title", ""),
            "kingdom": entry.get("kingdom", ""),
            "installed_at": _now(),
        }
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path | str) -> str:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except Exception:
        return ""
