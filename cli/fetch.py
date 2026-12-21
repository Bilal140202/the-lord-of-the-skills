#!/usr/bin/env python3
"""lotr fetch — read the catalogue index and skill files over HTTPS.

The index is one JSON file in the repo (skills/index.json). It is cached in
~/.lotr/cache/ for an hour, so `lotr search` is instant on the second call and
still works when your connection is down.

Everything here raises `IndexUnavailable` with a message worth reading when it
cannot get the index, instead of a bare traceback.
"""
from __future__ import annotations

import gzip
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

try:  # package mode (pip install lotr-skills)
    from cli.version import RAW_BASE
except ImportError:  # script mode (python3 cli/lotr.py)
    from version import RAW_BASE

INDEX_URL = f"{RAW_BASE}/skills/index.json"

CACHE_DIR = Path.home() / ".lotr" / "cache"
CACHE_INDEX = CACHE_DIR / "index.json"
CACHE_TTL_SECONDS = 3600
USER_AGENT = "lotr-cli (+https://github.com/Bilal140202/the-lord-of-the-skills)"

# Module-level so tests can monkeypatch, and so `--cache-dir` could exist later.
_CACHE_DIR = CACHE_DIR
_CACHE_INDEX = CACHE_INDEX


class IndexUnavailable(RuntimeError):
    """The catalogue index could not be read, from the network or the cache."""


def _cache_paths():
    return Path(_CACHE_INDEX), Path(_CACHE_DIR)


def _http_get(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*",
                                               "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        data = response.read()
        if response.headers.get("Content-Encoding") == "gzip":
            data = gzip.decompress(data)
        return data


def _read_cache():
    path, _ = _cache_paths()
    if not path.is_file():
        return None, 0
    try:
        return json.loads(path.read_text(encoding="utf-8")), path.stat().st_mtime
    except Exception:
        return None, 0


def _write_cache(manifest: dict):
    path, cache_dir = _cache_paths()
    cache_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, separators=(",", ":")), encoding="utf-8")


def _local_index() -> Optional[Path]:
    """A copy inside the repo, for working on the catalogue itself."""
    candidate = Path(__file__).resolve().parent.parent / "skills" / "index.json"
    return candidate if candidate.is_file() else None


def load_index(refresh: bool = False, offline: bool = False, timeout: int = 180):
    """Return (index, source) where source is network | cache | stale-cache | local.

    Raises IndexUnavailable when nothing usable is available.
    """
    cached, mtime = _read_cache()
    if not refresh and cached and (time.time() - mtime) < CACHE_TTL_SECONDS:
        return cached, "cache"

    if offline:
        if cached:
            return cached, "cache"
        local = _local_index()
        if local:
            return json.loads(local.read_text(encoding="utf-8")), "local"
        raise IndexUnavailable(
            "no cached catalogue to use offline. Run `lotr search` once with a "
            f"connection, or point at a copy: the cache lives at {_cache_paths()[0]}."
        )

    try:
        manifest = json.loads(_http_get(INDEX_URL, timeout=timeout))
        _write_cache(manifest)
        return manifest, "network"
    except Exception as err:
        if cached:
            return cached, "stale-cache"
        local = _local_index()
        if local:
            return json.loads(local.read_text(encoding="utf-8")), "local"
        raise IndexUnavailable(
            f"could not download the catalogue index from {INDEX_URL} ({err}).\n"
            "  This needs a network connection the first time.\n"
            f"  Nothing is cached yet at {_cache_paths()[0]}.\n"
            "  Check your connection or proxy, then run the command again."
        ) from err


def fetch_index(force_refresh: bool = False, offline: bool = False) -> Dict:
    """The index dict. Kept as a simple name for callers that do not need the source."""
    return load_index(refresh=force_refresh, offline=offline)[0]


def fetch_skill(kingdom: str, framework: str, skill_path: str, timeout: int = 30) -> str:
    """One skill file's text, from raw GitHub. Falls back to a local repo copy."""
    url = f"{RAW_BASE}/skills/{kingdom}/{framework}/{skill_path}"
    try:
        return _http_get(url, timeout=timeout).decode("utf-8")
    except Exception as err:
        local = Path(__file__).resolve().parent.parent / "skills" / kingdom / framework / skill_path
        if local.is_file():
            return local.read_text(encoding="utf-8")
        raise RuntimeError(
            f"could not read skill {kingdom}/{framework}/{skill_path} ({err})."
        ) from err


def fetch_skill_by_id(skill_id: str, timeout: int = 30) -> str:
    """Fetch a skill by its index id, e.g. 'rohan/cursor/anthropics__skills/SKILL.md'."""
    url = f"{RAW_BASE}/skills/{skill_id.lstrip('/')}"
    try:
        return _http_get(url, timeout=timeout).decode("utf-8")
    except Exception as err:
        local = Path(__file__).resolve().parent.parent / "skills" / skill_id
        if local.is_file():
            return local.read_text(encoding="utf-8")
        raise RuntimeError(f"could not read {skill_id} from the catalogue ({err}).") from err


def fetch_skills_by_index(index: Dict, kingdom: Optional[str] = None,
                          framework: Optional[str] = None,
                          canonical_only: bool = True,
                          tags: Optional[List[str]] = None,
                          limit: Optional[int] = None) -> List[Dict]:
    """Filter the index down to candidate skills.

    canonical_only=False keeps everything. When a framework is given, skills
    tagged for it come first, then framework-agnostic ("general") ones, so a
    caller can fall back for content without losing its own destination.
    """
    skills = index.get("skills", [])
    matched = []
    for skill in skills:
        if kingdom and skill.get("kingdom") != kingdom:
            continue
        if framework:
            frameworks = skill.get("frameworks") or []
            if framework not in frameworks and "general" not in frameworks:
                continue
        if canonical_only and not skill.get("canonical", False):
            continue
        if tags:
            if not set(skill.get("tags") or []).intersection(tags):
                continue
        matched.append(skill)
    if framework:
        matched.sort(key=lambda s: 0 if framework in (s.get("frameworks") or []) else 1)
    if limit:
        matched = matched[:limit]
    return matched


def index_stats(index: Dict) -> Dict:
    """Counts straight out of the index, so nothing has to hardcode them."""
    skills = index.get("skills") or []
    kingdoms = {}
    frameworks = {}
    canonical = 0
    for skill in skills:
        kingdoms[skill.get("kingdom", "?")] = kingdoms.get(skill.get("kingdom", "?"), 0) + 1
        for fw in skill.get("frameworks") or []:
            frameworks[fw] = frameworks.get(fw, 0) + 1
        if skill.get("canonical"):
            canonical += 1
    return {
        "total": len(skills),
        "canonical": canonical,
        "kingdoms": kingdoms,
        "frameworks": frameworks,
        "generated_at": index.get("generated_at", ""),
    }


if __name__ == "__main__":
    idx, source = load_index()
    stats = index_stats(idx)
    print(f"index source: {source}")
    print(f"generated at: {stats['generated_at']}")
    print(f"skills:       {stats['total']}")
    print(f"canonical:    {stats['canonical']}")
