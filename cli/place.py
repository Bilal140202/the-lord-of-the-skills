#!/usr/bin/env python3
"""lotr place — put skill files where your agent actually reads them.

One destination per framework, taken from cli/frameworks.py. Nothing is ever
written twice: if a file is already there, lotr skips it and says so. Pass
force=True (or --force) when you want it overwritten.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

try:  # package mode
    from cli.frameworks import FRAMEWORKS, destinations
except ImportError:  # script mode
    from frameworks import FRAMEWORKS, destinations

# Kept for callers and tests that import it directly.
DESTINATIONS: dict = destinations()


class UnknownFramework(ValueError):
    """Raised when a framework name is not one lotr can install into."""

    def __init__(self, name: str):
        self.name = name
        known = ", ".join(sorted(DESTINATIONS))
        super().__init__(
            f"unknown framework {name!r}. lotr can install for: {known}. "
            f"Run `lotr frameworks` to see them with their destination folders."
        )


def destination(framework: str, project_root: Path | str = ".") -> Path:
    """Where a framework's skills go, without creating anything.

    Looking at a destination must never change the project: creating the
    folder would make the next `lotr detect` think the tool is in use.
    """
    if framework not in DESTINATIONS:
        raise UnknownFramework(framework)
    raw = DESTINATIONS[framework]["path"]
    dest = Path(raw).expanduser() if raw.startswith("~") else Path(project_root) / raw
    return dest.resolve()


def resolve_destination(framework: str, project_root: Path | str = ".") -> Path:
    """Absolute destination for a framework, created if it does not exist.

    For "dir" frameworks this is a directory. For "append" frameworks this is
    the file the skill text gets appended to.
    """
    if framework not in DESTINATIONS:
        raise UnknownFramework(framework)
    rule = DESTINATIONS[framework]
    raw = rule["path"]
    dest = Path(raw).expanduser() if raw.startswith("~") else Path(project_root) / raw
    dest = dest.resolve()
    if rule["mode"] == "dir":
        dest.mkdir(parents=True, exist_ok=True)
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
    return dest


def is_global(framework: str, project_root: Path | str = ".") -> bool:
    """True when the destination sits in your home directory, outside the project."""
    if framework not in DESTINATIONS:
        return False
    dest = destination(framework, project_root)
    home = Path.home().resolve()
    try:
        dest.relative_to(home)
        return True
    except ValueError:
        return False


def skill_filename(skill: dict) -> str:
    """A readable filename for a skill: its title, slugified.

    Falls back to the original filename with the canonical__ prefix stripped.
    """
    original = skill.get("filename") or Path(skill.get("path", "skill.md")).name
    ext = Path(original).suffix or ".md"
    title = (skill.get("title") or "").strip()
    if title and title != "(untitled)":
        slug = re.sub(r"[^A-Za-z0-9._-]+", "-", title.lower()).strip("-")
        slug = re.sub(r"-+", "-", slug)[:60].strip("-")
        if slug:
            return f"{slug}{ext}"
    if original.startswith("canonical__"):
        return original[len("canonical__"):]
    return original


def place_skill(framework: str, content: str, filename: str,
                project_root: Path | str = ".",
                force: bool = False) -> Optional[Path]:
    """Write one skill.

    Returns the path written, or None when nothing was written because the
    file (or the appended text) is already there. Never creates duplicates.
    """
    if framework not in DESTINATIONS:
        raise UnknownFramework(framework)
    rule = DESTINATIONS[framework]
    dest = resolve_destination(framework, project_root)

    if rule["mode"] == "dir":
        name = filename
        if name.startswith("canonical__"):
            name = name[len("canonical__"):]
        target = dest / name
        if target.exists() and not force:
            return None
        target.write_text(content, encoding="utf-8")
        return target

    if rule["mode"] == "append":
        if dest.exists() and dest.stat().st_size > 0:
            existing = dest.read_text(encoding="utf-8")
            if content.strip() in existing:
                return None
            content = existing.rstrip() + "\n\n---\n\n<!-- added by lotr -->\n\n" + content
        dest.write_text(content, encoding="utf-8")
        return dest

    raise ValueError(f"framework {framework!r} has unknown mode {rule['mode']!r}")


def list_installed(framework: str, project_root: Path | str = ".") -> list:
    """Skill files currently present in a framework's destination."""
    if framework not in DESTINATIONS:
        raise UnknownFramework(framework)
    rule = DESTINATIONS[framework]
    raw = rule["path"]
    dest = Path(raw).expanduser() if raw.startswith("~") else Path(project_root) / raw
    dest = dest.resolve()
    if rule["mode"] == "dir":
        if not dest.is_dir():
            return []
        results = []
        for ext in ("*.md", "*.mdc", "*.cursorrules", "*.yaml", "*.yml", "*.json"):
            results.extend(dest.glob(ext))
        return sorted(results)
    return [dest] if dest.is_file() else []


if __name__ == "__main__":
    import sys
    fw = sys.argv[1] if len(sys.argv) > 1 else "claude-code"
    root = sys.argv[2] if len(sys.argv) > 2 else "."
    print(f"Framework: {fw}")
    print(f"Mode:      {DESTINATIONS[fw]['mode']}")
    print(f"Path:      {resolve_destination(fw, root)}")
    print(f"Global:    {is_global(fw, root)}")
    for f in list_installed(fw, root)[:10]:
        print(f"  - {f.name}")
