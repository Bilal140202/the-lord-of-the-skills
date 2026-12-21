"""
Tests for the find-skills adaptation (1.6.1).

The find-skills skill from vercel-labs/skills, re-pointed at this catalogue:
- `skills/find-skills/SKILL.md` teaches the lotr flow
- the same text is a canonical Isengard skill in the catalogue + index
- `lotr find` / `lotr add` are aliases of `search` / `install`
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
CLI_DIR = ROOT / "cli"
sys.path.insert(0, str(CLI_DIR))
sys.path.insert(0, str(ROOT))

SKILL = ROOT / "skills" / "find-skills" / "SKILL.md"
CANONICAL = (ROOT / "skills" / "isengard" / "general"
             / "Bilal140202__the-lord-of-the-skills" / "canonical__find-skills.md")
CANONICAL_ID = ("isengard/general/Bilal140202__the-lord-of-the-skills"
                "/canonical__find-skills.md")


class TestFindSkillsSkill:
    def test_skill_exists_with_frontmatter(self):
        text = SKILL.read_text(encoding="utf-8")
        assert text.startswith("---\nname: find-skills\n")
        assert "description:" in text.split("---", 2)[1]

    def test_skill_teaches_lotr_not_skills_sh(self):
        text = SKILL.read_text(encoding="utf-8")
        for needle in ("pip install lotr-skills", "lotr find", "lotr show",
                       "lotr preview", "lotr add --skill", "lotr update",
                       "canonical"):
            assert needle in text, needle
        # The one skills.sh-era command left is how to install this skill.
        assert "npx skills add Bilal140202/the-lord-of-the-skills" in text
        assert "npx skills find" not in text
        assert "-g -y" not in text

    def test_canonical_copy_is_identical(self):
        assert CANONICAL.read_text(encoding="utf-8") == SKILL.read_text(encoding="utf-8")

    def test_index_carries_the_canonical_skill(self):
        index = json.loads((ROOT / "skills" / "index.json").read_text(encoding="utf-8"))
        entry = next(s for s in index["skills"] if s["id"] == CANONICAL_ID)
        assert entry["canonical"] is True
        assert entry["kingdom"] == "isengard"
        assert entry["source_repo"] == "Bilal140202/the-lord-of-the-skills"
        assert entry["size_bytes"] == len(SKILL.read_bytes())
        assert index["total_skills"] == len(index["skills"])
        assert index["canonical_count"] == sum(
            1 for s in index["skills"] if s.get("canonical"))

    def test_search_finds_it(self):
        from cli import search as searchmod
        index = json.loads((ROOT / "skills" / "index.json").read_text(encoding="utf-8"))
        results = searchmod.search(index, "find skills", canonical=True, limit=20)
        assert CANONICAL_ID in [s["id"] for s in results]


class TestFindAddAliases:
    def test_parser_accepts_find_and_add(self):
        from cli.lotr import build_parser, COMMANDS, cmd_search, cmd_install
        parser = build_parser()
        args = parser.parse_args(["find", "code review", "--canonical"])
        assert args.command == "find"
        assert args.query == "code review"
        assert args.canonical is True
        args = parser.parse_args(["add", "write tests", "--skill", "x/y.md"])
        assert args.command == "add"
        assert args.skill == "x/y.md"
        assert COMMANDS["find"] is cmd_search
        assert COMMANDS["add"] is cmd_install
        assert COMMANDS["search"] is cmd_search
        assert COMMANDS["install"] is cmd_install

    def test_main_routes_aliases(self, monkeypatch):
        from cli import lotr
        seen = {}

        def record(key, attr):
            def handler(args):
                seen[key] = getattr(args, attr)
                return 0
            return handler

        monkeypatch.setitem(lotr.COMMANDS, "find", record("find", "query"))
        monkeypatch.setitem(lotr.COMMANDS, "add", record("add", "intent"))
        assert lotr.main(["find", "code review"]) == 0
        assert lotr.main(["add", "write tests"]) == 0
        assert seen == {"find": "code review", "add": "write tests"}

    def test_version_is_1_6_1_everywhere(self):
        from cli.version import __version__
        assert __version__ == "1.6.1"
        assert 'version = "1.6.1"' in (ROOT / "pyproject.toml").read_text()
