# Quick start

Five minutes, from nothing to skills in your agent's folder.

## 1. Install

```bash
pip install lotr-skills
```

Python 3.8 or newer. This gives you the `lotr` command.

## 2. Go to a project that uses an agent

```bash
cd my-project/
lotr detect
```

You will see something like:

```
[detect] Scanning /home/you/my-project
  Framework:  cursor  (detected in this project)
  Installs to: /home/you/my-project/.cursor/rules  (this project)
  Language:   typescript
  Stack:      ['react', 'next']
```

If it says `none found`, the tool's folder is not in this project. Name the tool
once and lotr remembers:

```bash
lotr framework set cursor
```

`lotr frameworks` lists what it can install for.

## 3. Install something

```bash
lotr starter                  # a safe default set for your tool
lotr "write unit tests"       # or skills for one job
```

Each file is listed as it lands. Restart your agent so it picks them up.

## 4. Look before you install

```bash
lotr search "code review"     # what exists, one line each
lotr show "code review"       # the actual file
lotr preview "write tests"    # what would install, and where
```

`lotr show` prints the id of the skill it showed you, and you can install that
one on its own:

```bash
lotr install --skill rohan/cursor/anthropics__skills/canonical__SKILL.md
```

Since 1.6.0, `lotr find` is an alias of `lotr search` and `lotr add` is an
alias of `lotr install` — the find-skills vocabulary, same commands.

## 5. Keep it tidy

```bash
lotr status     # what lotr put here, and whether you edited it
lotr update     # refresh those files, leaving your edits alone
```

## Where the files go

| Tool | Folder |
|:---|:---|
| Claude Code | `~/.claude/skills/` (global) |
| Cursor | `.cursor/rules/` |
| Antigravity | `.antigravity/skills/` |
| Cline | `.clinerules/` |
| Roo Code | `.roo/rules/` |
| Continue | `.continue/rules/` |
| Goose | `.goose/extensions/` |
| Aider | appended to `CONVENTIONS.md` |
| Codex | appended to `AGENTS.md` |
| GitHub Copilot | appended to `.github/copilot-instructions.md` |

## If something goes wrong

| What you see | What to do |
|:---|:---|
| `no agent tool detected` | `lotr framework set <tool>` |
| `no kingdom matched` | `lotr search "<your words>"`, or `--kingdom <name>` |
| `nothing was installed` | `lotr list --all`, or `--kingdom <name>` |
| `could not download the catalogue index` | check your connection; after one successful run `--offline` works |
| A file landed somewhere you did not want | `lotr status` shows the path; delete it |

Nothing lotr writes is hard to undo: skill files are ordinary files in the
folder your tool reads, and `lotr status` tells you which ones are its.

## Without the CLI

Clone the repo and copy what you want:

```bash
git clone https://github.com/Bilal140202/the-lord-of-the-skills.git
cp -r the-lord-of-the-skills/skills/rohan/claude-code/* ~/.claude/skills/
```

Or browse and read everything in the browser, no install at all:
[bilal140202.github.io/the-lord-of-the-skills](https://bilal140202.github.io/the-lord-of-the-skills/)

## Next

- [`cli/README.md`](cli/README.md) — every command and flag
- [`README.md`](README.md) — what this project is and why
- [`KINGDOMS.md`](KINGDOMS.md) — what each kingdom holds
