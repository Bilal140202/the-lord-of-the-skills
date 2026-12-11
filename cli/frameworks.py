"""The agent tools lotr can install into, in one table.

Everything that needs to know "which tool is this for" reads this file:
detection markers, the destination directory, whether the destination is
project-local or global, and how files are written there.

Adding a tool means adding one entry here. Nothing else.
"""
from __future__ import annotations

# mode:
#   "dir"    -> write each skill as its own file inside `path`
#   "append" -> append skill text to the single file `path`
# scope:
#   "project" -> lives inside the project you run lotr in
#   "global"  -> lives in your home directory and affects every project
FRAMEWORKS = {
    "claude-code": {
        "label": "Claude Code",
        "markers": [".claude", "CLAUDE.md"],
        "mode": "dir",
        "path": "~/.claude/skills/",
        "scope": "global",
        "docs": "https://docs.claude.com/en/docs/claude-code/skills",
    },
    "cursor": {
        "label": "Cursor",
        "markers": [".cursor", ".cursorrules"],
        "mode": "dir",
        "path": ".cursor/rules/",
        "scope": "project",
        "docs": "https://docs.cursor.com/context/rules",
    },
    "antigravity": {
        "label": "Google Antigravity",
        "markers": [".antigravity"],
        "mode": "dir",
        "path": ".antigravity/skills/",
        "scope": "project",
        "docs": "https://antigravity.google",
    },
    "cline": {
        "label": "Cline",
        "markers": [".clinerules", ".cline"],
        "mode": "dir",
        "path": ".clinerules/",
        "scope": "project",
        "docs": "https://docs.cline.bot/features/cline-rules",
    },
    "roo": {
        "label": "Roo Code",
        "markers": [".roo"],
        "mode": "dir",
        "path": ".roo/rules/",
        "scope": "project",
        "docs": "https://docs.roocode.com/features/custom-instructions",
    },
    "continue": {
        "label": "Continue",
        "markers": [".continue"],
        "mode": "dir",
        "path": ".continue/rules/",
        "scope": "project",
        "docs": "https://docs.continue.dev/customize/rules",
    },
    "goose": {
        "label": "Block Goose",
        "markers": [".goose"],
        "mode": "dir",
        "path": ".goose/extensions/",
        "scope": "project",
        "docs": "https://block.github.io/goose/",
    },
    "aider": {
        "label": "Aider",
        "markers": ["CONVENTIONS.md", ".aider.conf.yml", ".aider.conf.yaml"],
        "mode": "append",
        "path": "CONVENTIONS.md",
        "scope": "project",
        "docs": "https://aider.chat/docs/usage/conventions.html",
    },
    "codex": {
        "label": "OpenAI Codex",
        "markers": ["AGENTS.md"],
        "mode": "append",
        "path": "AGENTS.md",
        "scope": "project",
        "docs": "https://github.com/openai/codex",
    },
    "copilot": {
        "label": "GitHub Copilot",
        "markers": [".github/copilot-instructions.md"],
        "mode": "append",
        "path": ".github/copilot-instructions.md",
        "scope": "project",
        "docs": "https://docs.github.com/en/copilot/how-tos/configure-custom-instructions",
    },
}

# Detection order. First marker found wins, so the more specific tools come
# before the ones whose marker files are also used by others (AGENTS.md,
# CONVENTIONS.md).
DETECT_ORDER = [
    "antigravity",
    "cursor",
    "claude-code",
    "cline",
    "roo",
    "continue",
    "goose",
    "aider",
    "codex",
    "copilot",
]

# Frameworks that only exist in the catalogue as a fetch target (skills tagged
# "general" are framework-agnostic). Not installable destinations.
FETCH_ONLY = ("general",)

VALID = tuple(DETECT_ORDER)


def get(name):
    """Return the framework entry, or None."""
    return FRAMEWORKS.get(name)


def label(name):
    fw = FRAMEWORKS.get(name)
    return fw["label"] if fw else (name or "unknown")


def is_valid(name):
    return name in FRAMEWORKS


def destinations():
    """The legacy {framework: {mode, path}} shape used by place.py."""
    return {name: {"mode": fw["mode"], "path": fw["path"]} for name, fw in FRAMEWORKS.items()}
