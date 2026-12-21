# ✎ The Shire

> *"Quiet writing, deep roots."*

---

**Domain:** Writing & Content

**Keyword signatures:** `writing, blog, docs, readme, marketing`


## 📊 Statistics

| Metric | Count |
|:---|---:|
| Total artifacts | 2057 |
| Source repositories | 122 |
| Canonical (⭐) | 22 |
| Frameworks represented | 10 |

## ⚙ Frameworks

| Framework | Artifacts |
|:---|---:|
| claude-code | 1473 |
| antigravity | 237 |
| general | 286 |
| cursor | 26 |
| roo | 14 |
| continue | 8 |
| codex | 5 |
| cline | 6 |
| goose | 1 |
| copilot | 1 |

## 📁 Directory Layout

```
the-shire/
├── <framework>/              ← e.g. claude-code, cursor, cline, aider
│   └── <source-repo>/        ← e.g. anthropics__skills
│       ├── SKILL.md          ← original skill file
│       ├── canonical__*.md   ← ⭐ canonical representative
│       └── ...               ← all variants preserved
└── ...
```

## 🚀 Usage

```bash
# Copy all The Shire skills for Claude Code
cp -r the-shire/claude-code/*/* ~/.claude/skills/

# Copy only canonical ⭐ representatives
find the-shire/ -name 'canonical__*' -exec cp {} ~/.claude/skills/ \;
```

---
*Part of [The Lord of the Skills](../README.md)*