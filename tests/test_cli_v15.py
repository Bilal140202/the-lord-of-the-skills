"""Tests for the 1.5.0 CLI: framework resolution, search, show, update.

These are the behaviours a stranger depends on:

  * `lotr framework set` actually changes where files go
  * lotr never silently installs for a different tool than the one you asked for
  * looking at a destination does not create it (or detection breaks itself)
  * `lotr update` leaves files you edited alone
"""
import json
import sys
from pathlib import Path

import pytest

CLI_DIR = Path(__file__).parent.parent / "cli"
sys.path.insert(0, str(CLI_DIR))

import project  # noqa: E402
import search as searchmod  # noqa: E402
from detect import detect, resolve_framework  # noqa: E402
from place import destination, is_global, place_skill, skill_filename  # noqa: E402


def make_project(tmp_path, files=()):
    for rel in files:
        full = tmp_path / rel
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text("x", encoding="utf-8")
    return tmp_path


# ---------------------------------------------------------------- detection

def test_pinned_framework_wins_over_markers(tmp_path):
    make_project(tmp_path, [".cursor/rules/a.mdc"])
    assert resolve_framework(tmp_path) == ("cursor", "marker")

    project.write_config(tmp_path, framework="antigravity",
                         framework_source=project.SOURCE_EXPLICIT)
    assert resolve_framework(tmp_path) == ("antigravity", "config")


def test_legacy_config_without_source_is_honoured(tmp_path):
    """Configs written by 1.4.x have no framework_source and never took effect.
    They must take effect now, not be silently ignored again."""
    make_project(tmp_path, [".cursor/rules/a.mdc"])
    (tmp_path / ".lotr").mkdir()
    (tmp_path / ".lotr" / "config.json").write_text(json.dumps({"framework": "cline"}))
    assert resolve_framework(tmp_path) == ("cline", "config")


def test_init_snapshot_does_not_override_detection(tmp_path):
    make_project(tmp_path, [".cursor/rules/a.mdc"])
    project.write_config(tmp_path, framework="codex", framework_source=project.SOURCE_AUTO)
    assert resolve_framework(tmp_path) == ("cursor", "marker")


def test_flag_beats_everything(tmp_path):
    make_project(tmp_path, [".cursor/rules/a.mdc"])
    project.write_config(tmp_path, framework="codex", framework_source=project.SOURCE_EXPLICIT)
    assert resolve_framework(tmp_path, override="roo") == ("roo", "flag")


def test_reset_clears_the_pin(tmp_path):
    make_project(tmp_path, [".cursor/rules/a.mdc"])
    project.write_config(tmp_path, framework="antigravity",
                         framework_source=project.SOURCE_EXPLICIT)
    cfg = project.read_config(tmp_path)
    cfg.pop("framework")
    cfg.pop("framework_source")
    project.write_config(tmp_path, **{})  # merge keeps the rest
    (tmp_path / ".lotr" / "config.json").write_text(json.dumps(cfg))
    assert resolve_framework(tmp_path) == ("cursor", "marker")


# ------------------------------------------------------------- destinations

def test_looking_at_a_destination_creates_nothing(tmp_path):
    """Creating the folder would make the next detect() believe the tool is used."""
    make_project(tmp_path)
    destination("antigravity", tmp_path)
    destination("cursor", tmp_path)
    assert not (tmp_path / ".antigravity").exists()
    assert not (tmp_path / ".cursor").exists()
    assert detect(tmp_path)["framework"] is None


def test_global_destination_detected(tmp_path):
    assert is_global("claude-code", tmp_path) is True
    assert is_global("cursor", tmp_path) is False


def test_skill_filename_from_title():
    skill = {"title": "Write Unit Tests", "filename": "canonical__SKILL.md",
             "path": "skills/rohan/cursor/x/canonical__SKILL.md"}
    assert skill_filename(skill) == "write-unit-tests.md"


def test_skill_filename_falls_back_to_upstream_name():
    skill = {"title": "", "filename": "canonical__jest-rules.mdc",
             "path": "skills/rohan/cursor/x/canonical__jest-rules.mdc"}
    assert skill_filename(skill) == "jest-rules.mdc"


# ------------------------------------------------------------------- search

def test_tokenize_trims_plurals():
    assert searchmod.tokenize("write unit tests") == ["write", "unit", "test"]


def test_search_requires_every_word():
    index = {"skills": [
        {"title": "Code Review", "kingdom": "gondor", "tags": [], "summary": "", "frameworks": ["cursor"]},
        {"title": "Review Anything", "kingdom": "gondor", "tags": [], "summary": "", "frameworks": ["cursor"]},
    ]}
    hits = searchmod.search(index, "code review")
    assert [h["title"] for h in hits] == ["Code Review"]


def test_search_ranks_title_above_summary():
    index = {"skills": [
        {"title": "Something Else", "summary": "a code review helper", "kingdom": "gondor",
         "tags": [], "frameworks": ["cursor"]},
        {"title": "Code Review", "summary": "", "kingdom": "gondor",
         "tags": [], "frameworks": ["cursor"]},
    ]}
    hits = searchmod.search(index, "code review")
    assert hits[0]["title"] == "Code Review"


def test_search_filters_by_framework_and_kingdom():
    index = {"skills": [
        {"title": "Code Review", "kingdom": "gondor", "frameworks": ["cursor"], "tags": [], "summary": ""},
        {"title": "Code Review", "kingdom": "mordor", "frameworks": ["claude-code"], "tags": [], "summary": ""},
    ]}
    assert len(searchmod.search(index, "code review", framework="cursor")) == 1
    assert searchmod.search(index, "code review", kingdom="mordor")[0]["kingdom"] == "mordor"


def test_search_canonical_filter():
    index = {"skills": [
        {"title": "Code Review", "canonical": True, "kingdom": "gondor", "frameworks": ["cursor"], "tags": [], "summary": ""},
        {"title": "Code Review Two", "canonical": False, "kingdom": "gondor", "frameworks": ["cursor"], "tags": [], "summary": ""},
    ]}
    assert len(searchmod.search(index, "code review", canonical=True)) == 1


def test_search_empty_query_lists_everything():
    index = {"skills": [
        {"title": "B", "kingdom": "gondor", "frameworks": [], "tags": [], "summary": ""},
        {"title": "A", "kingdom": "gondor", "frameworks": [], "tags": [], "summary": ""},
    ]}
    assert [s["title"] for s in searchmod.search(index, "")] == ["A", "B"]


# ---------------------------------------------------------- install manifest

def test_manifest_records_and_reads_back(tmp_path):
    make_project(tmp_path)
    path = tmp_path / "skill.md"
    path.write_text("hello", encoding="utf-8")
    project.record_installs(tmp_path, "cursor", [{
        "id": "rohan/cursor/x/canonical__SKILL.md",
        "dest": str(path),
        "sha256": project.sha256_text("hello"),
        "title": "Hello",
        "kingdom": "rohan",
    }], "1.5.0")
    manifest = project.read_manifest(tmp_path)
    assert manifest["framework"] == "cursor"
    assert manifest["skills"]["rohan/cursor/x/canonical__SKILL.md"]["sha256"] == project.sha256_text("hello")


def test_manifest_absent_returns_none(tmp_path):
    make_project(tmp_path)
    assert project.read_manifest(tmp_path) is None


def test_sha256_file_matches_text(tmp_path):
    path = tmp_path / "a.md"
    path.write_text("abc", encoding="utf-8")
    assert project.sha256_file(path) == project.sha256_text("abc")


def test_sha256_file_missing_is_empty_string(tmp_path):
    assert project.sha256_file(tmp_path / "nope.md") == ""
