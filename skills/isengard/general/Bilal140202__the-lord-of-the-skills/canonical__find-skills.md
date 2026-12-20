---
name: find-skills
description: Helps users discover and install agent skills from The Lord of the Skills catalogue with the lotr CLI. Use when the user asks to find or install a skill, or asks whether one exists for a task. Skip ordinary how-to questions that need no new capability.
---

# Find Skills — the lotr way

This skill helps you discover and install skills from
[The Lord of the Skills](https://github.com/Bilal140202/the-lord-of-the-skills):
a catalogue of AI agent skills organised into twelve kingdoms, plus a small
command — `lotr` — that installs the ones you need into the folder your agent
already reads (Claude Code, Cursor, Cline, Codex, Antigravity, and more).

Adapted from the `find-skills` skill in
[vercel-labs/skills](https://github.com/vercel-labs/skills) (MIT), with every
step re-pointed at the lotr catalogue and CLI instead of skills.sh.

## When to Use This Skill

Use this skill when the user:

- Asks to find or install a skill for a task
- Asks whether an installable skill exists for a capability or workflow
- Expresses interest in extending agent capabilities with skills

Ordinary how-to questions do not require this skill unless the user is
looking for an installable skill.

## What is lotr?

`lotr` is the package manager for this catalogue. Skills are modular packages
of instructions that extend agent capabilities with specialised knowledge,
workflows, and tools. Install the CLI once:

```bash
pip install lotr-skills
```

**Key commands:**

- `lotr find "<words>"` — search the catalogue (alias of `lotr search`)
- `lotr show "<words>"` — read a skill's actual file before installing it
- `lotr preview "<task>"` — exactly what would be installed, writing nothing
- `lotr add "<task>"` — install the skills for a job (alias of `lotr install`)
- `lotr add --skill <id>` — install one exact skill you have read
- `lotr update` — refresh installed skills, leaving the user's edits alone

**Browse the catalogue at:** https://bilal140202.github.io/the-lord-of-the-skills/

This skill itself can also be installed through the open skills ecosystem:

```bash
npx skills add Bilal140202/the-lord-of-the-skills --skill find-skills
```

## How to Help Users Find Skills

### Step 1: Understand What They Need

When a user is looking for an installable skill, identify:

1. The domain (e.g., React, testing, design, deployment)
2. The specific task (e.g., writing tests, creating animations, reviewing PRs)
3. Which agent tool they use — run `lotr detect` in their project; if it
   finds nothing, `lotr framework set <tool>` pins one (`lotr frameworks`
   lists every supported tool and where it writes)
4. Whether this is a common enough task that a skill likely exists

### Step 2: Check the Canonical Skills First

Before a broad search, check the canonical skills — the catalogue's picked
best version of each idea, marked ⭐. They are lotr's equivalent of a
leaderboard: battle-tested defaults instead of the long tail.

```bash
lotr search "<words>" --canonical
lotr starter        # safe defaults for the detected tool, for a fresh project
lotr kingdoms       # the twelve kingdoms and what each one covers
```

For example, canonical skills cover code review and refactoring (Gondor),
testing and verification (Rohan), security auditing (Mordor), and UI design
(Minas Tirith).

### Step 3: Search for Skills

If the canonical set doesn't cover the user's need, search the catalogue:

```bash
lotr find "<words>" [--kingdom <kingdom>] [--framework <tool>]
```

Every word typed has to appear somewhere, so two words are a tighter search
than one. For example:

- User asks "is there a skill for improving React performance?" → `lotr find "react performance"`
- User asks "find a skill to help with PR reviews" → `lotr find "code review"`
- User asks "is there an installable skill for creating changelogs?" → `lotr find "changelog"`

Add `--json` when you need machine-readable results (id, title, kingdom,
canonical flag, source repo) to reason over.

### Step 4: Verify Quality Before Recommending

**Do not recommend a skill based solely on search results.** Always verify:

1. **Read the actual file** — `lotr show "<words>" --full` prints the whole
   skill, where it came from, and the exact command to install it. Read what
   it tells the agent to do before suggesting it.
2. **Canonical status** — prefer ⭐ canonical skills. Non-canonical skills
   (`lotr add --all`) are the unfiltered long tail; treat them with more
   skepticism, not less.
3. **Source reputation** — `lotr show` names the source repo. Official
   sources (`anthropics`, `vercel-labs`, `microsoft`) are more trustworthy
   than unknown authors; a skill from an unknown repo deserves a full read.
4. **What it asks for** — flag any skill whose instructions run shell
   commands, reach the network, or ask for credentials. That is sometimes
   legitimate; it is never something to install blind.

### Step 5: Present Options to the User

When you find relevant skills, present them to the user with:

1. The skill name and what it does
2. Its kingdom, canonical status, and source repo
3. The install command they can run
4. A link to browse the catalogue

Example response:

```
I found a skill that might help! The "Code Review" skill in Rohan
(Testing & Verification) is the canonical pick for reviewing pull
requests, sourced from anthropics/skills.

To install it:

lotr add --skill rohan/cursor/anthropics__skills/canonical__SKILL.md

Browse the catalogue: https://bilal140202.github.io/the-lord-of-the-skills/
```

### Step 6: Offer to Install

If the user wants to proceed, preview first, then install:

```bash
lotr preview "<task>"     # what would be installed, and where — writes nothing
lotr add "<task>"         # install the skills for the job
lotr add --skill <id>     # or exactly the one skill you read together
```

lotr installs into the detected tool's folder and says so in the terminal
whenever that destination is global. It never overwrites a file that is
already there unless `--force` is passed — do not pass `--force`, and do not
install globally, without the user asking for exactly that. There is no
`-y` skip-confirmation equivalent, by design: the preview *is* the
confirmation.

After installing, tell the user to restart their agent so it picks up the
new files, and that `lotr status` lists what lotr installed and
`lotr update` refreshes it later without touching their edits.

## Common Skill Categories

When searching, consider these categories — each maps to a kingdom:

| Category        | Kingdom       | Example Queries                          |
| --------------- | ------------- | ---------------------------------------- |
| Web Development | Gondor        | react, nextjs, typescript, css, tailwind |
| Testing         | Rohan         | testing, jest, playwright, e2e           |
| DevOps          | Moria         | deploy, docker, kubernetes, ci-cd        |
| Documentation   | Fangorn       | docs, readme, changelog, api-docs        |
| Code Quality    | Gondor        | review, lint, refactor, best-practices   |
| Security        | Mordor        | security, owasp, audit, auth             |
| Design          | Minas Tirith  | ui, ux, design-system, accessibility     |
| Data            | Lothlórien    | data, etl, pandas, ml, statistics        |
| Research        | Rivendell     | research, analyze, citation              |
| Writing         | The Shire     | writing, blog, marketing, content        |
| Agents          | Isengard      | agent, subagent, orchestration, workflow |
| Video & Motion  | Harad         | video, storyboard, ffmpeg, render        |
| Specialised     | Mirkwood      | niche, experimental                      |

## Tips for Effective Searches

1. **Use specific keywords**: "react testing" is better than just "testing"
2. **Try alternative terms**: If "deploy" doesn't work, try "deployment" or "ci-cd"; if a search returns nothing, drop a word — every word must match
3. **Narrow by kingdom**: `lotr find "tests" --kingdom rohan` beats scanning the whole catalogue
4. **Check canonical first**: `--canonical` filters to the picked best version of each idea
5. **New project instead of one task?** `lotr kickoff "<project>"` installs across several kingdoms at once

## When No Skills Are Found

If no relevant skills exist:

1. Acknowledge that no existing skill was found — try fewer words and
   `--all` once before concluding that
2. Offer to help with the task directly using your general capabilities
3. Suggest the user could create their own skill: a folder with a `SKILL.md`
   whose frontmatter carries `name` and `description`, placed where their
   agent reads skills — and, if it is generally useful, contributed back to
   the catalogue

Example:

```
I searched the catalogue for "xyz" but didn't find any matches.

I can still help you with this task directly! Would you like me to proceed?

If this is something you do often, you could create your own skill —
a SKILL.md with a name and description in frontmatter is all it takes.
```
