# lotr — the command line

`lotr` installs AI agent skills into the folder your agent already reads.

It is one command with a few subcommands. You describe a job, it finds the
skills that match, and it copies them where they belong. Nothing else on your
machine changes.

```bash
pip install lotr-skills
```

Python 3.8+. The command is `lotr`.

---

## The shortest useful path

```bash
cd my-project/
lotr detect
lotr "write unit tests"
```

That is: find the tool, install for the job. If you would rather see what is
about to happen, put `preview` before `install`.

---

## What it decides, and how

Every command that installs has to answer one question: **which agent tool is
this for?** lotr answers it in this order, and prints the answer.

1. `--framework <name>` on the command line.
2. `.lotr/config.json`, if you pinned one with `lotr framework set`.
3. The marker folders in your project: `.cursor/`, `.claude/`, `.clinerules/`,
   `.roo/`, `.continue/`, `.goose/`, `.antigravity/`, `AGENTS.md`,
   `CONVENTIONS.md`, `.github/copilot-instructions.md`.
4. Nothing. Then lotr stops and asks, rather than guessing.

It never installs for a different tool than the one it resolved. If a kingdom
has no files for your tool, lotr uses the same skill from another tool's
edition (the text is plain markdown) and says how many it did that for. The
folder is always your tool's folder.

---

## Commands

### `lotr "<task>"`

Shorthand. Reads like a task → `install`. Reads like a new project ("building a
tauri app", "starting a saas") → `kickoff`.

```bash
lotr "write unit tests"
lotr "building a tauri app"
```

### `lotr install "<task>"`

`lotr add "<task>"` is the same command under its find-skills name — every
flag below works identically with either spelling.

Matches the task to a kingdom, ranks that kingdom's skills against what you
typed (and against your project's language), and installs the best few.

```bash
lotr install "add authentication"        # a task
lotr install --kingdom mordor            # a whole kingdom
lotr install --skill <id>                # one exact skill
lotr install "write tests" --limit 3     # fewer files
lotr install "write tests" --all         # include non-canonical skills
lotr install "write tests" --force       # overwrite what is already there
```

Options: `--framework`, `--kingdom`, `--skill`, `--limit` (default 6), `--all`,
`--force`, `--offline`, `--refresh`, `--project-root`.

Default is 6 files. If fewer than that actually match your words, you get
fewer — a short list of the right skills beats a long list of the wrong ones.

### `lotr find "<words>"`

Alias of `lotr search`, named for the find-skills vocabulary: agents and
people arriving from skills.sh ask to "find" a skill, so the command answers
to that name too. Same flags, same results.

### `lotr search "<words>"`

Searches titles, tags, summaries, source repos and kingdom names. Every word
you type has to appear somewhere, so two words are a tighter search than one.

```bash
lotr search "code review"
lotr search "security" --kingdom mordor
lotr search "react" --framework cursor --limit 50
lotr search "pdf" --json
```

### `lotr show "<words>"` / `lotr show --id <id>`

Prints the skill: where it came from, which tools it is tagged for, its id, and
the actual file.

```bash
lotr show "code review"          # first 40 lines of the best match
lotr show "code review" --full   # the whole file
lotr show --id rohan/cursor/anthropics__skills/canonical__SKILL.md
```

Every `show` ends with the exact command to install that one skill.

### `lotr preview "<task>"`

The same selection as `install`, with summaries, and no writes.

### `lotr kickoff "<project>"`

For a new project. Picks several kingdoms that a project like that needs and
installs a couple of skills from each.

```bash
lotr kickoff "react dashboard with postgres"
lotr kickoff "a rust cli" --top-kingdoms 4 --skills-per-kingdom 3
```

### `lotr starter`

Safe defaults for your tool: two or three kingdoms that every project wants
(coding, docs, security or testing), a few canonical skills each.

```bash
lotr starter
lotr starter --skills-per-kingdom 5
```

### `lotr design`

UI and design skills from Minas Tirith, for when the thing works and looks
wrong.

```bash
lotr design
lotr design "make this look premium" --limit 5
```

### `lotr list`

What is available for your tool, grouped by kingdom. `--all` includes
non-canonical skills.

### `lotr status`

What lotr installed in this project, from its own record in
`.lotr/installed.json`: file, folder, and whether you have edited it since.

### `lotr update`

Re-downloads each recorded skill and compares it to the copy on disk.

- file unchanged, catalogue changed → updated
- file matches the catalogue → left alone
- you edited the file → skipped, and it says so (`--force` overwrites)
- file deleted outside lotr → reported as missing

`--dry-run` shows what it would do.

### `lotr detect`

The tool it found, where the files will go, and the project's language and
stack. If the answer is wrong, `lotr framework set <tool>` fixes it.

### `lotr frameworks`

Every tool lotr can install for: name, folder, and the markers it looks for.

### `lotr framework set|show|reset`

```bash
lotr framework set cursor    # pin it for this project
lotr framework show          # what this project resolves to, and why
lotr framework reset         # forget the pin, go back to detection
```

### `lotr init`

Writes `.lotr/AGENTS.md` (so your agent knows lotr is available) and
`.lotr/config.json` (the detected tool and stack). Adds `.lotr/` to
`.gitignore` if you have one.

### `lotr kingdoms` / `lotr guide`

The twelve kingdoms; every command on one screen.

---

## Offline

The catalogue index is cached at `~/.lotr/cache/index.json` for an hour, so the
second command you run is instant and `--offline` works with no connection.
`--refresh` forces a fresh download.

```bash
lotr search "tests" --offline
lotr search "tests" --refresh
```

---

## Exit codes

| Code | Meaning |
|:---|:---|
| 0 | did what you asked (including "already installed, nothing to do") |
| 1 | could not: no tool detected, nothing matched, network failed |
| 2 | you asked for something that does not exist: unknown tool, unknown kingdom, missing argument |

Scripts can rely on these. Every failure prints what went wrong and what to try
next; nothing prints a bare traceback.

---

## What lotr writes

Only three things, ever:

1. Skill files in the destination folder for your tool.
2. `.lotr/config.json` — the tool and stack for this project.
3. `.lotr/installed.json` — the record `status` and `update` use.

Nothing is sent anywhere. The only network calls are downloading
`skills/index.json` and the skill files themselves.
