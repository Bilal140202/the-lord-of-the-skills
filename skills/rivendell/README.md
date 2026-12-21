# ✦ Rivendell

> *"Knowledge flows from the Last Homely House."*

---

**Domain:** Research & Knowledge

**Keyword signatures:** `research, analyze, paper, methodology, synthesis`


## 📊 Statistics

| Metric | Count |
|:---|---:|
| Total artifacts | 2934 |
| Source repositories | 82 |
| Canonical (⭐) | 30 |
| Frameworks represented | 7 |

## ⚙ Frameworks

| Framework | Artifacts |
|:---|---:|
| claude-code | 2617 |
| general | 222 |
| antigravity | 78 |
| cursor | 8 |
| roo | 6 |
| continue | 2 |
| codex | 1 |

## 📁 Directory Layout

```
rivendell/
├── <framework>/              ← e.g. claude-code, cursor, cline, aider
│   └── <source-repo>/        ← e.g. anthropics__skills
│       ├── SKILL.md          ← original skill file
│       ├── canonical__*.md   ← ⭐ canonical representative
│       └── ...               ← all variants preserved
└── ...
```

## 🚀 Usage

```bash
# Copy all Rivendell skills for Claude Code
cp -r rivendell/claude-code/*/* ~/.claude/skills/

# Copy only canonical ⭐ representatives
find rivendell/ -name 'canonical__*' -exec cp {} ~/.claude/skills/ \;
```

---
*Part of [The Lord of the Skills](../README.md)*