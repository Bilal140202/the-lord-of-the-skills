# 🗺 Map of the Kingdoms

> *Twelve kingdoms, twelve domains, one catalogue to rule them all.*

Every skill in the catalogue belongs to one kingdom, chosen by what the skill is
for. The kingdom is a way to browse, not a claim about quality.

| Kingdom | Domain | Motto |
|:---|:---|:---|
| [⚔ Gondor](skills/gondor/README.md) | Coding & Software Engineering | *Gondor sees, Gondor codes.* |
| [✦ Rivendell](skills/rivendell/README.md) | Research & Knowledge | *Knowledge flows from the Last Homely House.* |
| [⛏ Moria](skills/moria/README.md) | DevOps & Infrastructure | *Speak, friend, and enter the deploy.* |
| [✿ Lothlórien](skills/lothlorien/README.md) | Data & Analysis | *Where data roots run deep.* |
| [👁 Mordor](skills/mordor/README.md) | Security & Auditing | *One audit to rule them all.* |
| [✎ The Shire](skills/the-shire/README.md) | Writing & Content | *Quiet writing, deep roots.* |
| [⚙ Isengard](skills/isengard/README.md) | Agents & Orchestration | *Industry wakes the deep.* |
| [🐴 Rohan](skills/rohan/README.md) | Testing & Verification | *Ride now, ride to verify.* |
| [🌳 Fangorn](skills/fangorn/README.md) | Documentation & Memory | *The old forest remembers.* |
| [🕸 Mirkwood](skills/mirkwood/README.md) | Specialized & Niche | *Strange paths through the wood.* |
| [🏰 Minas Tirith](skills/minas-tirith/README.md) | UI & Design | *The White City, where every surface is crafted with intention.* |
| [🐘 Harad](skills/harad/README.md) | Video & Motion | *From the southern sands come the great beasts that carry the story.* |

## How many skills are in each one

The counts live in the catalogue, not in this file, so they cannot go stale:

```bash
lotr kingdoms                      # the list, from the CLI
lotr search "anything" --kingdom rohan
```

Or see them in the browser: [bilal140202.github.io/the-lord-of-the-skills](https://bilal140202.github.io/the-lord-of-the-skills/).
The raw numbers are in [`skills/index.json`](skills/index.json).

## What each kingdom holds

Each kingdom's own README lists what it covers and how it was sorted. The
classifier that decides membership is [`crawler/classify.py`](crawler/classify.py);
its keyword lists are the definition, and they are short enough to read.
