# ⚔ Gondor

> *"Gondor sees, Gondor codes."*

---

**Domain:** Coding & Software Engineering

**Keyword signatures:** `coding, refactor, debug, git, typescript, react, api, build`


## 📊 Statistics

| Metric | Count |
|:---|---:|
| Total artifacts | 13687 |
| Source repositories | 292 |
| Canonical (⭐) | 186 |
| Frameworks represented | 14 |

## ⚙ Frameworks

| Framework | Artifacts |
|:---|---:|
| claude-code | 8892 |
| general | 2708 |
| antigravity | 1277 |
| cursor | 436 |
| codex | 196 |
| roo | 70 |
| continue | 33 |
| cline | 27 |
| openhands | 18 |
| copilot | 14 |
| aider | 8 |
| goose | 6 |
| crewai | 1 |
| langgraph | 1 |

## 📁 Directory Layout

```
gondor/
├── <framework>/              ← e.g. claude-code, cursor, cline, aider
│   └── <source-repo>/        ← e.g. anthropics__skills
│       ├── SKILL.md          ← original skill file
│       ├── canonical__*.md   ← ⭐ canonical representative
│       └── ...               ← all variants preserved
└── ...
```

## 🚀 Usage

```bash
# Copy all Gondor skills for Claude Code
cp -r gondor/claude-code/*/* ~/.claude/skills/

# Copy only canonical ⭐ representatives
find gondor/ -name 'canonical__*' -exec cp {} ~/.claude/skills/ \;
```

---
*Part of [The Lord of the Skills](../README.md)*