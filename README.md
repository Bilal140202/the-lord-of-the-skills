<div align="center">

<img src="assets/banner.png" alt="The Lord of the Skills" width="100%"/>

# The Lord of the Skills

### A catalogue of AI agent skills, and a small command that installs the ones you need.

[![Stars](https://img.shields.io/github/stars/Bilal140202/the-lord-of-the-skills?style=flat-square&logo=github&logoColor=white)](https://github.com/Bilal140202/the-lord-of-the-skills/stargazers)
[![Forks](https://img.shields.io/github/forks/Bilal140202/the-lord-of-the-skills?style=flat-square&logo=github&logoColor=white)](https://github.com/Bilal140202/the-lord-of-the-skills/fork)
[![CI](https://img.shields.io/github/actions/workflow/status/Bilal140202/the-lord-of-the-skills/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Bilal140202/the-lord-of-the-skills/actions)
[![License](https://img.shields.io/github/license/Bilal140202/the-lord-of-the-skills?style=flat-square)](LICENSE)
[![PyPI](https://img.shields.io/pypi/v/lotr-skills?style=flat-square&label=pypi)](https://pypi.org/project/lotr-skills/)
[![Python](https://img.shields.io/pypi/pyversions/lotr-skills?style=flat-square)](https://pypi.org/project/lotr-skills/)

**[Browse the catalogue](https://bilal140202.github.io/the-lord-of-the-skills/)** · **[Every command](cli/README.md)** · **[PyPI](https://pypi.org/project/lotr-skills/)**

</div>

---

## What this is

Two things in one repo.

**A catalogue.** Skills, rules and agent instructions that other people published in public repos. I collected them, sorted them into twelve kingdoms by what they are for, and marked one canonical version of each idea so you get the best copy instead of forty near-copies. Every file keeps its original licence and links back to the repo it came from.

**A command.** `lotr` looks at your project, works out which agent tool you use, matches what you are doing to a kingdom, and copies a handful of files into the folder that tool already reads.

```bash
pip install lotr-skills
cd my-project
lotr "write unit tests"
```

That is the whole idea. You do not browse a catalogue and download a zip. You say what you are working on, and the right few files land where your agent will see them.

## Why you would want it

Your agent only knows what is in its rules folder. A fresh project has nothing there, so you get generic help until you hand-write instructions for everything you care about: how you want tests written, what your security rules are, how your team does reviews.

People have already written those instructions and given them away. This project collects them and puts the relevant ones in front of your agent in one command, so the first hour of a new project is not spent teaching a tool things other people already taught it.

It is also a decent way to find out what is out there. `lotr search` and `lotr show` let you read what people are doing for a given problem before you decide anything.

## Install

```bash
pip install lotr-skills
```

Python 3.8 or newer. The command is `lotr`.

```bash
cd my-project/

lotr detect                 # what tool it found, and where skills will go
lotr starter                # a safe default set for that tool
lotr "write unit tests"     # skills for one job
```

If `lotr detect` finds nothing, you are either in a project with no agent tool set up yet, or the tool's folder is missing. Name it once and lotr remembers:

```bash
lotr framework set cursor
```

`lotr frameworks` lists every tool it can install for, with the folder it writes to.

## Read before you install

Nothing here asks you to install blind.

```bash
lotr search "code review"      # what exists, with a one-line summary each
lotr show "code review"        # print the actual file, or the first 40 lines
lotr preview "write tests"     # exactly what would be installed, and where
lotr install "write tests"     # do it
```

`lotr show` prints the real text of the skill and the id to install it on its own:

```bash
lotr install --skill rohan/cursor/anthropics__skills/canonical__SKILL.md
```

Every skill in the catalogue is also readable in the browser at
[bilal140202.github.io/the-lord-of-the-skills](https://bilal140202.github.io/the-lord-of-the-skills/), which needs no install at all.

## Where the files go

| Tool | Folder | Scope |
|:---|:---|:---|
| **Claude Code** | `~/.claude/skills/` | global — every project |
| **Cursor** | `.cursor/rules/` | this project |
| **Antigravity** | `.antigravity/skills/` | this project |
| **Cline** | `.clinerules/` | this project |
| **Roo Code** | `.roo/rules/` | this project |
| **Continue** | `.continue/rules/` | this project |
| **Goose** | `.goose/extensions/` | this project |
| **Aider** | appended to `CONVENTIONS.md` | this project |
| **Codex** | appended to `AGENTS.md` | this project |
| **GitHub Copilot** | appended to `.github/copilot-instructions.md` | this project |

lotr says so, in the terminal, whenever a destination is global. It never writes outside those folders, and it never overwrites a file that is already there unless you pass `--force`.

## Commands

| Command | What it does |
|:---|:---|
| `lotr "a task"` | shorthand for `install`, or `kickoff` if it reads like a new project |
| `lotr install "<task>"` | install the skills for one job |
| `lotr add "<task>"` | alias of `install`, for find-skills vocabulary |
| `lotr install --kingdom mordor` | install a whole kingdom |
| `lotr install --skill <id>` | install one exact skill |
| `lotr search "<words>"` | search the catalogue |
| `lotr find "<words>"` | alias of `search`, for find-skills vocabulary |
| `lotr show "<words>"` | read a skill before installing it |
| `lotr preview "<task>"` | show what would be installed, write nothing |
| `lotr kickoff "<project>"` | several kingdoms for a new project |
| `lotr starter` | safe defaults for your tool |
| `lotr list` | what is available for your tool |
| `lotr status` | what lotr installed here, and whether you edited it |
| `lotr update` | refresh installed skills, leaving your edits alone |
| `lotr detect` | what lotr sees in this folder |
| `lotr frameworks` | the tools lotr can install for, and where each writes |
| `lotr kingdoms` | the twelve kingdoms |
| `lotr init` | write `.lotr/AGENTS.md` so your agent knows lotr exists |
| `lotr framework set <tool>` | pin a tool for this project |
| `lotr guide` | all of the above on one screen |

Full detail for every flag: [`cli/README.md`](cli/README.md).

### Let your agent find skills itself

[`skills/find-skills/SKILL.md`](skills/find-skills/SKILL.md) is a skill that
teaches an agent this whole flow — understand the need, check the canonical
skills first, `lotr find`, read with `lotr show`, preview, then
`lotr add --skill <id>` — adapted from the `find-skills` skill in
[vercel-labs/skills](https://github.com/vercel-labs/skills) (MIT), re-pointed
at this catalogue instead of skills.sh. Install it into your agent with:

```bash
npx skills add Bilal140202/the-lord-of-the-skills --skill find-skills
# or, from the catalogue itself:
lotr add --skill isengard/general/Bilal140202__the-lord-of-the-skills/canonical__find-skills.md
```

## When it guesses wrong

The matching is keyword-based and the catalogue is large, so a vague request gets a broad answer. Two things help:

```bash
lotr search "<what you are doing>" --kingdom rohan    # narrow to one kingdom
lotr install "<what you are doing>" --limit 3         # fewer files
```

If the wrong kingdom matched, name the kingdom directly with `--kingdom`. If a file landed in a folder you did not want, `lotr status` shows exactly what lotr put there and where, and you can delete it.

`lotr update` compares each installed file against the copy it recorded at install time. If you edited a file, it leaves it alone and says so. `--force` overrides that.

## The twelve kingdoms

| | Kingdom | What lives there |
|:---:|:---|:---|
| ⚔ | [Gondor](skills/gondor/README.md) | coding and software engineering |
| ✦ | [Rivendell](skills/rivendell/README.md) | research and knowledge work |
| ⚙ | [Isengard](skills/isengard/README.md) | agents and orchestration |
| ✎ | [The Shire](skills/the-shire/README.md) | writing and content |
| ⛏ | [Moria](skills/moria/README.md) | DevOps and infrastructure |
| 🐴 | [Rohan](skills/rohan/README.md) | testing and verification |
| 🌳 | [Fangorn](skills/fangorn/README.md) | documentation and memory |
| ✿ | [Lothlórien](skills/lothlorien/README.md) | data and analysis |
| 👁 | [Mordor](skills/mordor/README.md) | security and auditing |
| 🕸 | [Mirkwood](skills/mirkwood/README.md) | the specialised and the niche |
| 🏰 | [Minas Tirith](skills/minas-tirith/README.md) | UI and design |
| 🐘 | [Harad](skills/harad/README.md) | video and motion: script to finished file |

The kingdoms are a browsing aid, not a claim that every file inside one is good. See [KINGDOMS.md](KINGDOMS.md) for what each one covers.

## The catalogue

- **[Browse it](https://bilal140202.github.io/the-lord-of-the-skills/)** — search, filter by kingdom or tool, read any skill in the page.
- **`skills/index.json`** — the machine-readable index the CLI reads. It carries the live counts; this README deliberately does not, because a number in a README goes stale the day after it is written.
- **[SOURCES.md](SOURCES.md)** — every source repo, with its licence.
- **[CREDITS.md](docs/CREDITS.md)** — attribution.
- **[MANIFEST.md](MANIFEST.md)** — what is in the index and what each field means.
- **[DEDUP.md](DEDUP.md)** — how one canonical version is chosen per idea.

## What this is not

- **Not a guarantee of quality.** These are files other people wrote. Some are excellent, some are thin. That is why `lotr show` exists: read before you install.
- **Not a sandbox.** A skill is instructions your agent will follow. Treat one from a stranger the way you would treat code from a stranger.
- **Not a rewrite of your rules.** lotr adds files. It does not edit what you already have, and it does not remove anything.
- **Not a service.** Nothing here phones home. The CLI downloads the index and the skill files, and that is all the network it uses.

## How the catalogue is built

The crawler in [`crawler/`](crawler/) walks public repos, extracts skill and rule files, classifies them into kingdoms, clusters near-duplicates and marks a canonical copy of each. It is the same code that built what you see, and you can point it at your own sources:

```bash
cd crawler/
pip install -r requirements.txt
python3 crawler.py          # collect
python3 classify.py         # sort into kingdoms
python3 dedup.py            # pick canonical versions
python3 build_package.py    # write skills/ + index.json
```

`LOTR_ROOT` and `LOTR_OUT` set where it works and where it writes.

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) covers adding a skill, adding a kingdom, and improving the crawler. Bug reports and "this skill is bad" reports are both welcome — open an issue.

## Licence

The code in this repo (CLI, crawler, build scripts) is MIT, see [LICENSE](LICENSE). The skills themselves keep the licence of the repo they came from; [SOURCES.md](SOURCES.md) lists them, and [docs/CREDITS.md](docs/CREDITS.md) credits the authors. If you own a skill here and want it gone, open an issue and it comes out.

<div align="center">

**[Browse the catalogue](https://bilal140202.github.io/the-lord-of-the-skills/)** · **[Install it](https://pypi.org/project/lotr-skills/)** · **[Report a problem](https://github.com/Bilal140202/the-lord-of-the-skills/issues/new)**

Built by [Ansari Mohammad Bilal](https://github.com/Bilal140202)

Built and maintained with help from [Muse](https://muse.ai/join), my personal AI agent — try it via my invite (referral code `1RPZ2J`; redeem in Settings within 48 hours of joining and we both get 1 billion Muse tokens).

</div>
