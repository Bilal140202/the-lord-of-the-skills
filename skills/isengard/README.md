# ⚙ Isengard

> *"Industry wakes the deep."*

---

**Domain:** Agents & Orchestration

**Keyword signatures:** `agent, subagent, orchestrat, workflow, delegation`


## 📊 Statistics

| Metric | Count |
|:---|---:|
| Total artifacts | 2884 |
| Source repositories | 141 |
| Canonical (⭐) | 20 |
| Frameworks represented | 10 |

## ⚙ Frameworks

| Framework | Artifacts |
|:---|---:|
| claude-code | 2522 |
| antigravity | 96 |
| general | 245 |
| openhands | 4 |
| codex | 5 |
| goose | 3 |
| continue | 2 |
| cline | 2 |
| roo | 2 |
| cursor | 3 |

## 📁 Directory Layout

```
isengard/
├── <framework>/              ← e.g. claude-code, cursor, cline, aider
│   └── <source-repo>/        ← e.g. anthropics__skills
│       ├── SKILL.md          ← original skill file
│       ├── canonical__*.md   ← ⭐ canonical representative
│       └── ...               ← all variants preserved
└── ...
```

## 🚀 Usage

```bash
# Copy all Isengard skills for Claude Code
cp -r isengard/claude-code/*/* ~/.claude/skills/

# Copy only canonical ⭐ representatives
find isengard/ -name 'canonical__*' -exec cp {} ~/.claude/skills/ \;
```

---
*Part of [The Lord of the Skills](../README.md)*