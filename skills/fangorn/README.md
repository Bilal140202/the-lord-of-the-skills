# 🌳 Fangorn

> *"The old forest remembers."*

---

**Domain:** Documentation & Memory

**Keyword signatures:** `memory, context, rag, embedding, knowledge base`


## 📊 Statistics

| Metric | Count |
|:---|---:|
| Total artifacts | 893 |
| Source repositories | 118 |
| Canonical (⭐) | 15 |
| Frameworks represented | 8 |

## ⚙ Frameworks

| Framework | Artifacts |
|:---|---:|
| claude-code | 515 |
| general | 225 |
| antigravity | 110 |
| cursor | 16 |
| codex | 12 |
| roo | 10 |
| goose | 3 |
| openhands | 2 |

## 📁 Directory Layout

```
fangorn/
├── <framework>/              ← e.g. claude-code, cursor, cline, aider
│   └── <source-repo>/        ← e.g. anthropics__skills
│       ├── SKILL.md          ← original skill file
│       ├── canonical__*.md   ← ⭐ canonical representative
│       └── ...               ← all variants preserved
└── ...
```

## 🚀 Usage

```bash
# Copy all Fangorn skills for Claude Code
cp -r fangorn/claude-code/*/* ~/.claude/skills/

# Copy only canonical ⭐ representatives
find fangorn/ -name 'canonical__*' -exec cp {} ~/.claude/skills/ \;
```

---
*Part of [The Lord of the Skills](../README.md)*