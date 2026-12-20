#!/usr/bin/env python3
"""lotr — The Lord of the Skills CLI.

Find the skill for what you are doing and put it where your agent reads it.

  lotr "write unit tests"          find + install for the task
  lotr find "code review"          see what exists (alias: search)
  lotr add "write unit tests"      install for the task (alias: install)
  lotr show "code review"          read a skill before installing it
  lotr frameworks                  what lotr can install for, and where

Every command works offline after the first run, because the catalogue index
is cached in ~/.lotr/cache/.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Optional

CLI_DIR = Path(__file__).resolve().parent
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

try:  # package mode (pip install lotr-skills)
    from cli.version import __version__, REPO_URL, SITE_URL, PYPI_URL
    from cli import project
    from cli.detect import detect as detect_stack
    from cli.match import match as match_intent, match_multi, is_kickoff_intent
    from cli.fetch import (load_index, fetch_index, fetch_skill_by_id,
                           fetch_skills_by_index, index_stats, IndexUnavailable)
    from cli.place import (resolve_destination, destination, place_skill, list_installed,
                           is_global, skill_filename, UnknownFramework, DESTINATIONS)
    from cli.frameworks import FRAMEWORKS, DETECT_ORDER, label as fw_label
    from cli import search as searchmod
except ImportError:  # script mode (python3 cli/lotr.py)
    from version import __version__, REPO_URL, SITE_URL, PYPI_URL
    import project
    from detect import detect as detect_stack
    from match import match as match_intent, match_multi, is_kickoff_intent
    from fetch import (load_index, fetch_index, fetch_skill_by_id,
                       fetch_skills_by_index, index_stats, IndexUnavailable)
    from place import (resolve_destination, destination, place_skill, list_installed,
                       is_global, skill_filename, UnknownFramework, DESTINATIONS)
    from frameworks import FRAMEWORKS, DETECT_ORDER, label as fw_label
    import search as searchmod

KINGDOMS = {
    "gondor":       {"name": "Gondor",       "domain": "Coding & Software Engineering", "symbol": "⚔"},
    "rivendell":    {"name": "Rivendell",    "domain": "Research & Knowledge",          "symbol": "✦"},
    "moria":        {"name": "Moria",        "domain": "DevOps & Infrastructure",       "symbol": "⛏"},
    "lothlorien":   {"name": "Lothlórien",   "domain": "Data & Analysis",               "symbol": "✿"},
    "mordor":       {"name": "Mordor",       "domain": "Security & Auditing",           "symbol": "👁"},
    "the-shire":    {"name": "The Shire",    "domain": "Writing & Content",             "symbol": "✎"},
    "isengard":     {"name": "Isengard",     "domain": "Agents & Orchestration",        "symbol": "⚙"},
    "rohan":        {"name": "Rohan",        "domain": "Testing & Verification",        "symbol": "🐴"},
    "fangorn":      {"name": "Fangorn",      "domain": "Documentation & Memory",        "symbol": "🌳"},
    "mirkwood":     {"name": "Mirkwood",     "domain": "Specialized & Niche",           "symbol": "🕸"},
    "minas-tirith": {"name": "Minas Tirith", "domain": "UI & Design",                   "symbol": "🏰"},
    "harad":        {"name": "Harad",        "domain": "Video & Motion",                 "symbol": "🐘"},
}

STARTER_KINGDOMS = {
    "antigravity": ["gondor", "fangorn", "mordor"],
    "cursor":      ["gondor", "fangorn", "mordor"],
    "claude-code": ["gondor", "fangorn", "isengard"],
    "codex":       ["gondor", "fangorn", "moria"],
    "cline":       ["gondor", "rohan", "fangorn"],
    "roo":         ["gondor", "rohan", "fangorn"],
    "aider":       ["gondor", "fangorn"],
    "continue":    ["gondor", "fangorn", "mordor"],
    "goose":       ["gondor", "fangorn", "mordor"],
    "copilot":     ["gondor", "fangorn", "mordor"],
    "general":     ["gondor", "fangorn", "mordor"],
}

try:  # Windows consoles choke on the symbols above
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

_COLOR = sys.stdout.isatty() and not __import__("os").environ.get("NO_COLOR")
_CODES = {"gold": "\033[33m", "green": "\033[32m", "red": "\033[31m", "blue": "\033[34m",
          "gray": "\033[90m", "bold": "\033[1m", "reset": "\033[0m"}


def c(text: str, color: str) -> str:
    if not _COLOR:
        return text
    return "%s%s%s" % (_CODES.get(color, ""), text, _CODES["reset"])


def out(*parts) -> None:
    """print(), but one line built from any number of parts, and safe on Windows."""
    text = " ".join(str(p) for p in parts) if parts else ""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("ascii", "replace").decode("ascii"))


def err(text: str) -> None:
    try:
        print(text, file=sys.stderr)
    except UnicodeEncodeError:
        print(text.encode("ascii", "replace").decode("ascii"), file=sys.stderr)


def banner() -> None:
    out(c("⚔ THE LORD OF THE SKILLS — lotr %s" % __version__, "gold"))
    out(c("  Find the skill for the job. Put it where your agent reads it.", "gray"))
    out()


def fail(message: str, hint: str = "", code: int = 1) -> int:
    """Every failure says what went wrong and what to do next."""
    err(c("✗ " + message, "red"))
    if hint:
        for line in hint.splitlines():
            err(c("  " + line, "gray"))
    return code


def klabel(key: str) -> str:
    info = KINGDOMS.get(key)
    return info["name"] if info else (key or "?").replace("-", " ").title()


def ksymbol(key: str) -> str:
    info = KINGDOMS.get(key)
    return info["symbol"] if info else "•"


def skill_id(skill: dict) -> str:
    """The index id of a skill: its path without the leading 'skills/'."""
    path = skill.get("path") or ""
    return path[len("skills/"):] if path.startswith("skills/") else path


def short(text: str, width: int = 96) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= width else text[: width - 1].rstrip() + "…"


# ----------------------------------------------------------------------
# Shared helpers
# ----------------------------------------------------------------------

def load_catalogue(args):
    """Load the index. Returns (index, error_code). Prints where it came from."""
    try:
        index, source = load_index(refresh=getattr(args, "refresh", False),
                                   offline=getattr(args, "offline", False))
    except IndexUnavailable as e:
        err(c("✗ " + str(e).splitlines()[0], "red"))
        for line in str(e).splitlines()[1:]:
            err(c(line, "gray"))
        return None, 1
    if source == "stale-cache":
        out(c("  (offline: using the cached catalogue from an earlier run)", "gray"))
    elif source == "local":
        out(c("  (using the copy of the catalogue inside this repo)", "gray"))
    return index, 0


def resolve_target(args, root: Path):
    """Work out the framework to install for. Returns (framework, info, error_code)."""
    override = getattr(args, "framework", None)
    if override and override not in FRAMEWORKS:
        err(c("✗ unknown framework %r" % override, "red"))
        err(c("  lotr can install for: %s" % ", ".join(sorted(FRAMEWORKS)), "gray"))
        err(c("  Run `lotr frameworks` to see where each one writes.", "gray"))
        return None, None, 2
    info = detect_stack(root)
    framework = override or info["framework"]
    if not framework:
        err(c("✗ no agent tool detected in %s" % root, "red"))
        err(c("  lotr installs into a tool you already use. Tell it which one:", "gray"))
        err(c("    lotr framework set cursor        # then run the command again", "gray"))
        err(c("    lotr install \"your task\" --framework cursor", "gray"))
        err(c("  Supported: %s" % ", ".join(sorted(FRAMEWORKS)), "gray"))
        return None, info, 1
    if framework not in FRAMEWORKS:
        err(c("✗ %r is not a tool lotr can install into" % framework, "red"))
        err(c("  Supported: %s" % ", ".join(sorted(FRAMEWORKS)), "gray"))
        return None, info, 1
    return framework, info, 0


def describe_detection(framework: str, info: dict) -> str:
    source = info.get("framework_source")
    where = {
        "flag": "from --framework",
        "config": "from .lotr/config.json (`lotr framework set`)",
        "marker": "detected in this project",
        "remembered": "remembered from an earlier `lotr init`",
    }.get(source, "")
    return "%s  (%s)" % (framework, where) if where else framework


def install_entries(entries, framework: str, root: Path, force: bool = False,
                    offline: bool = False, announce: bool = True):
    """Fetch and place skills. Returns (written, skipped, failed) as lists."""
    written, skipped, failed = [], [], []
    global_warned = False
    dest = resolve_destination(framework, root)
    if announce:
        scope = "global — every project" if is_global(framework, root) else "this project only"
        out(c("[place]", "bold"), "Writing to %s  (%s)" % (c(str(dest), "blue"), scope))
        if is_global(framework, root):
            out(c("  ⚠ %s reads this folder from every project. Use `lotr framework set`"
                  " if that is not what you want." % fw_label(framework), "gray"))
    for skill in entries:
        sid = skill_id(skill)
        try:
            content = fetch_skill_by_id(sid)
        except Exception as e:
            failed.append((skill, str(e)))
            out("  %s %s — %s" % (c("✗", "red"), short(skill.get("title") or sid, 60), short(str(e), 70)))
            continue
        path = place_skill(framework, content, skill_filename(skill), root, force=force)
        if path is None:
            skipped.append(skill)
            out("  %s %s — already there" % (c("⊘", "gray"), short(skill.get("title") or sid, 60)))
        else:
            written.append((skill, path, project.sha256_text(content)))
            out("  %s %s" % (c("✓", "green"), short(skill.get("title") or sid, 60)))
    return written, skipped, failed


def record(written, framework: str, root: Path) -> None:
    if not written:
        return
    entries = []
    for skill, path, digest in written:
        entries.append({
            "id": skill_id(skill),
            "dest": str(path),
            "sha256": digest,
            "title": skill.get("title", ""),
            "kingdom": skill.get("kingdom", ""),
        })
    project.record_installs(root, framework, entries, __version__)


def print_skill_line(skill: dict, rank: Optional[int] = None) -> None:
    star = "⭐" if skill.get("canonical") else "  "
    num = "%2d. " % rank if rank else "    "
    tools = ", ".join((skill.get("frameworks") or [])[:3])
    out("%s%s %s  %s  %s" % (num, star, c(short(skill.get("title") or "(untitled)", 52), "bold"),
                             c("[%s]" % skill.get("kingdom", "?"), "blue"),
                             c(tools, "gray")))
    summary = skill.get("summary") or ""
    if summary:
        out("        " + c(short(summary, 100), "gray"))


def next_step_line(framework: str) -> None:
    out()
    out(c("  Restart %s so it picks up the new files." % fw_label(framework), "gray"))
    out(c("  See what was installed:  lotr status", "gray"))


# ----------------------------------------------------------------------
# detect / kingdoms / frameworks
# ----------------------------------------------------------------------

def cmd_detect(args):
    banner()
    root = Path(args.project_root).resolve()
    info = detect_stack(root)
    out(c("[detect]", "bold"), "Scanning %s" % root)
    if info["framework"]:
        out("  Framework:  %s" % c(describe_detection(info["framework"], info), "gold"))
        try:
            dest = destination(info["framework"], root)
            scope = "global — every project" if is_global(info["framework"], root) else "this project"
            out("  Installs to: %s  (%s)" % (c(str(dest), "blue"), scope))
        except UnknownFramework:
            pass
    else:
        out("  Framework:  %s" % c("none found", "red"))
    out("  Language:   %s" % c(str(info["language"]), "blue"))
    out("  Stack:      %s" % c(str(info["stack"] or "[]"), "blue"))
    pinned = project.explicit_framework(root)
    if pinned and info["framework_source"] != "config":
        out("  Note:       .lotr/config.json pins %s but something else was used first." % pinned)
    if not info["framework"]:
        out()
        out(c("  No agent tool found here. Two ways forward:", "gray"))
        out(c("    lotr framework set cursor     # if you use Cursor and the folder is missing", "gray"))
        out(c("    lotr frameworks               # see every tool lotr knows", "gray"))
    return 0


def cmd_frameworks(args):
    banner()
    out(c("Agent tools lotr can install for", "bold"))
    out()
    for name in DETECT_ORDER:
        fw = FRAMEWORKS[name]
        out("  %s %s" % (c(name.ljust(13), "gold"), c(fw["label"], "bold")))
        out("      writes to  %s  (%s)" % (c(fw["path"], "blue"), fw["scope"]))
        out("      detects    %s" % c(", ".join(fw["markers"]), "gray"))
    out()
    out(c("  lotr framework set <name>   pin one for this project", "gray"))
    out(c("  lotr framework show         what this project resolves to", "gray"))
    return 0


def cmd_kingdoms(args):
    banner()
    out(c("%d kingdoms" % len(KINGDOMS), "bold"))
    out()
    for key, info in KINGDOMS.items():
        out("  %s %s  %s" % (c(info["symbol"], "gold"), c(info["name"].ljust(13), "bold"),
                             c(info["domain"], "blue")))
    out()
    out(c("  Browse them:  %s" % SITE_URL, "gray"))
    out(c("  Filter by one: lotr search \"tests\" --kingdom rohan", "gray"))
    return 0


# ----------------------------------------------------------------------
# search / show / list / status
# ----------------------------------------------------------------------

def cmd_search(args):
    index, code = load_catalogue(args)
    if code:
        return code
    kingdom = args.kingdom
    if kingdom and kingdom not in KINGDOMS:
        close = searchmod.suggest_kingdoms(list(KINGDOMS), kingdom)
        hint = "Did you mean: %s?" % ", ".join(close) if close else "Run `lotr kingdoms` for the list."
        return fail("unknown kingdom %r" % kingdom, hint, code=2)
    results = searchmod.search(index, args.query, kingdom=kingdom,
                               framework=args.framework,
                               canonical=True if args.canonical else None,
                               limit=args.limit or 20)
    total = len(searchmod.search(index, args.query, kingdom=kingdom,
                                 framework=args.framework,
                                 canonical=True if args.canonical else None))
    if args.json:
        out(json.dumps({"query": args.query, "count": total, "results": [
            {"id": skill_id(s), "title": s.get("title"), "kingdom": s.get("kingdom"),
             "frameworks": s.get("frameworks"), "canonical": s.get("canonical"),
             "summary": s.get("summary"), "source_repo": s.get("source_repo"),
             "score": s.get("_score")} for s in results]}, indent=2))
        return 0
    banner()
    out(c("[search]", "bold"), "%r — %s matches%s" % (
        args.query, total,
        "" if not kingdom else " in %s" % klabel(kingdom)))
    if not results:
        out()
        out(c("  Nothing matched every word you typed.", "gray"))
        out(c("  Try fewer words, or browse:  %s" % SITE_URL, "gray"))
        return 0
    out()
    for i, skill in enumerate(results, 1):
        print_skill_line(skill, i)
    out()
    if total > len(results):
        out(c("  %d more — narrow it with --kingdom, --framework, or more words." % (total - len(results)), "gray"))
    out(c("  Read one before installing:  lotr show \"%s\"" % args.query, "gray"))
    return 0


def cmd_show(args):
    index, code = load_catalogue(args)
    if code:
        return code
    skill = None
    if args.id:
        wanted = args.id.lstrip("/")
        for entry in index.get("skills") or []:
            if skill_id(entry) == wanted or entry.get("path") == args.id:
                skill = entry
                break
        if not skill:
            return fail("no skill with id %r" % args.id,
                        "Find the id with `lotr search \"...\"`, or browse %s" % SITE_URL)
    else:
        if not args.query:
            return fail("give lotr something to look for", "lotr show \"code review\"", code=2)
        results = searchmod.search(index, args.query, kingdom=args.kingdom,
                                   framework=args.framework, limit=args.limit or 5)
        if not results:
            return fail("nothing matched %r" % args.query,
                        "Try fewer words, or browse %s" % SITE_URL)
        skill = results[0]

    sid = skill_id(skill)
    banner()
    out(c("%s %s" % (ksymbol(skill.get("kingdom")), skill.get("title") or "(untitled)"), "bold"))
    out()
    out("  kingdom    %s — %s" % (klabel(skill.get("kingdom")), skill.get("kingdom_label") or ""))
    out("  for        %s" % ", ".join(skill.get("frameworks") or ["general"]))
    out("  from       %s" % (skill.get("source_repo") or "unknown repo"))
    out("  id         %s" % c(sid, "blue"))
    if skill.get("canonical"):
        out("  canonical  yes (picked as the best version of this idea)")
    if skill.get("summary"):
        out()
        out("  " + short(skill["summary"], 200))
    out()
    try:
        content = fetch_skill_by_id(sid)
    except Exception as e:
        err(c("✗ could not read the file: %s" % e, "red"))
        return 1
    body = content.splitlines()
    limit = len(body) if args.full else (args.lines or 40)
    out(c("  --- %s of %d lines ---" % ("all" if args.full else "first %d" % min(limit, len(body)), len(body)), "gray"))
    for line in body[:limit]:
        out("  " + line)
    if len(body) > limit:
        out(c("  ... %d more lines (--full to read them all)" % (len(body) - limit), "gray"))
    out()
    out(c("  Install this one:  lotr install --skill %s" % sid, "gold"))
    return 0


def cmd_list(args):
    index, code = load_catalogue(args)
    if code:
        return code
    root = Path(args.project_root).resolve()
    framework, info, code = resolve_target(args, root)
    if code:
        return code
    out(c("[list]", "bold"), "Skills available for %s" % c(framework, "gold"))
    skills = fetch_skills_by_index(index, framework=framework,
                                   canonical_only=not args.all, limit=None)
    out("  %s skills%s" % (len(skills), "" if args.all else " (canonical only — --all for everything)"))
    by_kingdom = {}
    for skill in skills:
        by_kingdom.setdefault(skill.get("kingdom", "?"), []).append(skill)
    out()
    for kingdom in sorted(by_kingdom, key=lambda k: -len(by_kingdom[k])):
        out("  %s %s (%d)" % (c(ksymbol(kingdom), "gold"), c(klabel(kingdom), "bold"), len(by_kingdom[kingdom])))
        for skill in by_kingdom[kingdom][:4]:
            out("      %s %s" % ("⭐" if skill.get("canonical") else "  ", short(skill.get("title") or "", 60)))
        if len(by_kingdom[kingdom]) > 4:
            out("      ... %d more" % (len(by_kingdom[kingdom]) - 4))
    out()
    out(c("  Install a kingdom:  lotr install --kingdom rohan", "gray"))
    return 0


def cmd_status(args):
    root = Path(args.project_root).resolve()
    banner()
    out(c("[status]", "bold"), "What lotr has put in %s" % root)
    manifest = project.read_manifest(root)
    framework = project.remembered_framework(root) or detect_stack(root)["framework"]
    if not framework:
        out(c("  No framework recorded for this project.", "gray"))
        return 0
    out("  Framework: %s" % c(framework, "gold"))
    dest = destination(framework, root)
    out("  Folder:    %s" % c(str(dest), "blue"))
    if not manifest:
        files = list_installed(framework, root)
        out()
        out("  No install record here (files were installed by an older lotr or by hand).")
        out("  %d skill files in that folder." % len(files))
        out(c("  Run `lotr install \"your task\"` to start recording what lotr owns.", "gray"))
        return 0
    skills = manifest.get("skills") or {}
    out("  Recorded:  %d skills, last written %s" % (len(skills), manifest.get("updated_at", "?")))
    out()
    for sid, entry in sorted(skills.items(), key=lambda kv: kv[1].get("title", "")):
        path = Path(entry.get("dest", ""))
        state = "present" if path.is_file() else "missing"
        edited = ""
        if path.is_file() and entry.get("sha256") and project.sha256_file(path) != entry["sha256"]:
            edited = " (edited since install)"
        out("  %s %s — %s%s" % ("✓" if state == "present" else "✗",
                                short(entry.get("title") or sid, 56), state, edited))
    out()
    out(c("  Refresh them:  lotr update", "gray"))
    return 0


# ----------------------------------------------------------------------
# Choosing what to install
# ----------------------------------------------------------------------

def select_entries(args, index, framework):
    """Work out which skills the request means. Returns (entries, kingdom, error_code)."""
    if getattr(args, "skill", None):
        wanted = args.skill.lstrip("/")
        for entry in index.get("skills") or []:
            if skill_id(entry) == wanted or entry.get("path") == args.skill:
                return [entry], entry.get("kingdom"), 0
        err(c("✗ no skill with id %r" % args.skill, "red"))
        err(c("  Get the id from `lotr search \"...\"` or `lotr show \"...\"`.", "gray"))
        return [], None, 1

    kingdom = getattr(args, "kingdom", None)
    if kingdom and kingdom not in KINGDOMS:
        close = searchmod.suggest_kingdoms(list(KINGDOMS), kingdom)
        hint = "Did you mean: %s?" % ", ".join(close) if close else "Run `lotr kingdoms` for the list."
        err(c("✗ unknown kingdom %r" % kingdom, "red"))
        err(c("  " + hint, "gray"))
        return [], None, 2

    intent = getattr(args, "intent", None)
    if not kingdom and not intent:
        err(c("✗ tell lotr what you are doing", "red"))
        err(c("  lotr install \"write unit tests\"", "gray"))
        err(c("  lotr install --kingdom mordor          (a whole kingdom)", "gray"))
        err(c("  lotr search \"code review\"             (just look)", "gray"))
        return [], None, 2

    if not kingdom:
        matches = match_intent(intent, top_n=1)
        if not matches:
            err(c("✗ no kingdom matched %r" % intent, "red"))
            err(c("  Try describing the job differently, or name a kingdom:", "gray"))
            err(c("    lotr install --kingdom gondor", "gray"))
            err(c("    lotr search \"%s\"" % intent, "gray"))
            return [], None, 1
        kingdom = matches[0][0]
        out(c("[match]", "bold"), "%r → %s %s (keywords: %s)" % (
            intent, ksymbol(kingdom), klabel(kingdom), ", ".join(matches[0][2][:4])))
    else:
        out(c("[match]", "bold"), "%s %s (from --kingdom)" % (ksymbol(kingdom), klabel(kingdom)))

    entries = choose_for_kingdom(index, kingdom, framework, intent,
                                 args.limit or 6, args.all, _project_terms(args))
    return entries, kingdom, 0


def choose_for_kingdom(index, kingdom, framework, intent, limit, include_all=False,
                       boost_terms=None):
    """Pick the best skills from one kingdom for one task.

    A skill tagged for your tool always beats the same idea tagged for another,
    but a better match from another tool's edition still beats a worse one of
    your own: the files are plain markdown and they land in your folder either
    way. Anything that came from another edition is counted, so the caller can
    say so out loud.
    """
    pool = fetch_skills_by_index(index, kingdom=kingdom, framework=None,
                                 canonical_only=not include_all, limit=None)
    if not pool:
        pool = fetch_skills_by_index(index, kingdom=kingdom, framework="general",
                                     canonical_only=False, limit=None)
    tokens = searchmod.tokenize(intent) if intent else []
    scored = []
    seen_titles = set()
    for i, skill in enumerate(pool):
        title_key = (skill.get("title") or "").lower().strip()
        score = 0
        if tokens:
            score = searchmod.score_skill(skill, tokens, require_all=False,
                                          boost_terms=boost_terms)
        if framework in (skill.get("frameworks") or []):
            score += 4
        scored.append((score, -i, skill))
    scored.sort(key=lambda t: (-t[0], -t[1]))
    # If some skills actually match the task, do not pad the list with ones
    # that match nothing. A short list of the right skills beats a long one.
    matching = [t for t in scored if t[0] > 0]
    if len(matching) >= 3:
        scored = matching
    chosen = []
    for _, _, skill in scored:
        title_key = (skill.get("title") or "").lower().strip()
        if title_key and title_key in seen_titles:
            continue
        seen_titles.add(title_key)
        chosen.append(skill)
        if len(chosen) >= limit:
            break
    return chosen


def _project_terms(args):
    """The project's language and stack, used to prefer skills that fit it."""
    try:
        info = detect_stack(Path(getattr(args, "project_root", ".")).resolve())
    except Exception:
        return []
    terms = []
    if info.get("language") and info["language"] != "unknown":
        terms.append(info["language"])
    terms.extend((info.get("stack") or [])[:4])
    return terms


def rank_by_intent(entries, intent, boost_terms=None):
    """Order a kingdom's skills by how well they match what you asked for.

    Best match first. Skills that match nothing still follow, so a vague
    request gets something rather than nothing.
    """
    tokens = searchmod.tokenize(intent)
    if not tokens:
        return entries
    scored = []
    for i, skill in enumerate(entries):
        score = searchmod.score_skill(skill, tokens, require_all=False, boost_terms=boost_terms)
        scored.append((score, -i, skill))
    scored.sort(key=lambda t: (-t[0], -t[1]))
    return [skill for _, _, skill in scored]


def cmd_install(args):
    banner()
    root = Path(args.project_root).resolve()
    framework, info, code = resolve_target(args, root)
    if code:
        return code
    index, code = load_catalogue(args)
    if code:
        return code
    language = info.get("language")
    detail = "" if not language or language == "unknown" else "  ·  %s" % language
    out(c("[detect]", "bold"), c(describe_detection(framework, info), "gold") + c(detail, "blue"))
    entries, kingdom, code = select_entries(args, index, framework)
    if code:
        return code
    if not entries:
        return fail("nothing to install for %s" % klabel(kingdom or "?"),
                    "Try `lotr list --all` to see everything available, or\n"
                    "`lotr search \"...\"` to look across all kingdoms.")
    out()
    written, skipped, failed = install_entries(entries, framework, root,
                                               force=args.force, offline=args.offline)
    record(written, framework, root)
    borrowed = [s for s, _, _ in written if framework not in (s.get("frameworks") or [])]
    out()
    if borrowed:
        out(c("  %d of these come from another tool's edition of the same skill;"
              " the text is plain markdown and sits in %s now."
              % (len(borrowed), framework), "gray"))
    if written:
        out(c("✓ %d installed" % len(written), "green") +
            ("  ·  %d already there" % len(skipped) if skipped else "") +
            ("  ·  %d failed" % len(failed) if failed else ""))
        next_step_line(framework)
        return 0
    if skipped and not failed:
        out(c("Nothing new: everything for %s is already installed." % klabel(kingdom or "?"), "gold"))
        out(c("  --force overwrites them.  `lotr status` lists what is there.", "gray"))
        return 0
    return fail("nothing was installed", "Re-run with `--all` to widen the search, or `lotr list`.")


def cmd_preview(args):
    banner()
    root = Path(args.project_root).resolve()
    framework, info, code = resolve_target(args, root)
    if code:
        return code
    index, code = load_catalogue(args)
    if code:
        return code
    out(c("[preview]", "bold"), "dry run — nothing is written")
    language = info.get("language")
    detail = "" if not language or language == "unknown" else "  ·  %s" % language
    out(c("[detect]", "bold"), c(describe_detection(framework, info), "gold") + c(detail, "blue"))
    entries, kingdom, code = select_entries(args, index, framework)
    if code:
        return code
    if not entries:
        return fail("nothing matched", "Try `lotr search \"...\"` to look across all kingdoms.")
    dest = destination(framework, root)
    out()
    out("%d skills would go to %s" % (len(entries), c(str(dest), "blue")))
    out()
    for skill in entries:
        print_skill_line(skill)
    out()
    if getattr(args, "intent", None):
        out(c("  Install them:  lotr install %r" % args.intent, "gray"))
    else:
        out(c("  Install them:  lotr install --kingdom %s" % kingdom, "gray"))
    out(c("  Read one:      lotr show --id %s" % skill_id(entries[0]), "gray"))
    return 0


# ----------------------------------------------------------------------
# kickoff / starter / design / update
# ----------------------------------------------------------------------

def _collect_multi(index, kingdoms, framework, per_kingdom, include_all):
    """Skills across several kingdoms. Content may come from another framework;
    the destination never does."""
    chosen, notes = [], []
    for kingdom in kingdoms:
        skills = fetch_skills_by_index(index, kingdom=kingdom, framework=framework,
                                       canonical_only=not include_all, limit=per_kingdom)
        if not skills and not include_all:
            skills = fetch_skills_by_index(index, kingdom=kingdom, framework=framework,
                                           canonical_only=False, limit=per_kingdom)
        if not skills:
            skills = fetch_skills_by_index(index, kingdom=kingdom, framework="general",
                                           canonical_only=False, limit=per_kingdom)
            if skills:
                notes.append("%s has no %s files — using framework-neutral ones" % (klabel(kingdom), framework))
        chosen.extend(skills)
    return chosen, notes


def cmd_kickoff(args):
    banner()
    root = Path(args.project_root).resolve()
    framework, info, code = resolve_target(args, root)
    if code:
        return code
    if not args.intent:
        return fail("describe the project", "lotr kickoff \"building a tauri app\"", code=2)
    index, code = load_catalogue(args)
    if code:
        return code
    language = info.get("language")
    detail = "" if not language or language == "unknown" else "  ·  %s" % language
    out(c("[detect]", "bold"), c(describe_detection(framework, info), "gold") + c(detail, "blue"))
    matches = match_multi(args.intent, top_n=args.top_kingdoms or 6, min_score=1)
    if not matches:
        return fail("no kingdoms matched %r" % args.intent,
                    "Describe the project in a few more words, for example\n"
                    "  lotr kickoff \"react dashboard with postgres and tests\"")
    out(c("[plan]", "bold"), "%r covers %d kingdoms:" % (args.intent, len(matches)))
    for kingdom, score, kws in matches:
        out("  %s %s  %s" % (c(ksymbol(kingdom), "gold"), c(klabel(kingdom).ljust(13), "bold"),
                             c(", ".join(kws[:4]), "gray")))
    entries, notes = _collect_multi(index, [m[0] for m in matches], framework,
                                    args.skills_per_kingdom or 2, args.all)
    for note in notes:
        out(c("  " + note, "gray"))
    if not entries:
        return fail("nothing to install", "Try `lotr list --all` or `lotr search \"...\"`.")
    out()
    written, skipped, failed = install_entries(entries, framework, root, force=args.force,
                                               offline=args.offline)
    record(written, framework, root)
    out()
    out(c("✓ %d installed across %d kingdoms" % (len(written), len(matches)), "green") +
        ("  ·  %d already there" % len(skipped) if skipped else ""))
    out(c("  %d files, not the whole catalogue." % len(written), "gray"))
    next_step_line(framework)
    return 0


def cmd_starter(args):
    banner()
    root = Path(args.project_root).resolve()
    framework, info, code = resolve_target(args, root)
    if code:
        return code
    index, code = load_catalogue(args)
    if code:
        return code
    kingdoms = STARTER_KINGDOMS.get(framework, STARTER_KINGDOMS["general"])
    out(c("[starter]", "bold"), "safe defaults for %s" % c(framework, "gold"))
    out("  Kingdoms: %s" % ", ".join(klabel(k) for k in kingdoms))
    out()
    entries, notes = _collect_multi(index, kingdoms, framework,
                                    args.skills_per_kingdom or 3, args.all)
    for note in notes:
        out(c("  " + note, "gray"))
    if not entries:
        return fail("no starter skills found for %s" % framework,
                    "Try `lotr list --all`, or install a kingdom: lotr install --kingdom gondor")
    written, skipped, failed = install_entries(entries, framework, root, force=args.force,
                                               offline=args.offline)
    record(written, framework, root)
    out()
    out(c("✓ starter pack ready — %d installed" % len(written), "green") +
        ("  ·  %d already there" % len(skipped) if skipped else ""))
    out(c("  More for a specific job:  lotr install \"your task\"", "gray"))
    next_step_line(framework)
    return 0


def cmd_design(args):
    banner()
    root = Path(args.project_root).resolve()
    framework, info, code = resolve_target(args, root)
    if code:
        return code
    index, code = load_catalogue(args)
    if code:
        return code
    out(c("[design]", "bold"), "Minas Tirith — UI & Design")
    entries = fetch_skills_by_index(index, kingdom="minas-tirith", framework=framework,
                                    canonical_only=bool(args.canonical), limit=args.limit or 10)
    if not entries:
        entries = fetch_skills_by_index(index, kingdom="minas-tirith", framework="general",
                                        canonical_only=False, limit=args.limit or 10)
        if entries:
            out(c("  no %s design files — using framework-neutral ones" % framework, "gray"))
    if not entries:
        return fail("no design skills found", "Try `lotr search \"design\" --kingdom minas-tirith`.")
    out()
    written, skipped, failed = install_entries(entries, framework, root, force=args.force,
                                               offline=args.offline)
    record(written, framework, root)
    out()
    out(c("✓ %d design skills installed" % len(written), "green") +
        ("  ·  %d already there" % len(skipped) if skipped else ""))
    next_step_line(framework)
    return 0


def cmd_update(args):
    root = Path(args.project_root).resolve()
    framework, info, code = resolve_target(args, root)
    if code:
        return code
    banner()
    manifest = project.read_manifest(root)
    if not manifest:
        out(c("[update]", "bold"), "No install record in this project.")
        out()
        out("  lotr 1.5 records what it installs in .lotr/installed.json. Files from an")
        out("  earlier version were never recorded, so lotr cannot tell which are its own")
        out("  and which you edited. Nothing here will be touched.")
        out()
        out(c("  Install something once and it starts tracking:", "gray"))
        out(c("    lotr install \"your task\"", "gray"))
        out(c("  What is in the folder now:  lotr status", "gray"))
        return 0
    index, code = load_catalogue(args)
    if code:
        return code
    skills = manifest.get("skills") or {}
    out(c("[update]", "bold"), "%d recorded skills for %s" % (len(skills), framework))
    out()
    updated, same, skipped, missing, failed = [], [], [], [], []
    for sid, entry in sorted(skills.items()):
        path = Path(entry.get("dest", ""))
        if not path.is_file():
            missing.append(entry)
            continue
        on_disk = project.sha256_file(path)
        if on_disk != entry.get("sha256"):
            if not args.force:
                skipped.append(entry)
                continue
        try:
            content = fetch_skill_by_id(sid)
        except Exception as e:
            failed.append((entry, str(e)))
            continue
        if project.sha256_text(content) == on_disk:
            same.append(entry)
            continue
        if args.dry_run:
            updated.append(entry)
            out("  would update  %s" % short(entry.get("title") or sid, 56))
            continue
        path.write_text(content, encoding="utf-8")
        entry["sha256"] = project.sha256_text(content)
        updated.append(entry)
        out("  %s %s" % (c("✓", "green"), short(entry.get("title") or sid, 56)))
    if updated and not args.dry_run:
        project.record_installs(root, framework, [
            {"id": sid, "dest": e.get("dest"), "sha256": e.get("sha256"),
             "title": e.get("title"), "kingdom": e.get("kingdom")}
            for sid, e in skills.items() if e in updated], __version__)
    out()
    out("  %s up to date  ·  %d %s  ·  %d edited by you (skipped)%s%s" % (
        len(same), len(updated), "to update" if args.dry_run else "updated", len(skipped),
        "  ·  %d missing" % len(missing) if missing else "",
        "  ·  %d failed" % len(failed) if failed else ""))
    if skipped:
        out(c("  Files you edited are left alone. --force overwrites them.", "gray"))
    if missing:
        out(c("  Missing files were deleted outside lotr; reinstall them with `lotr install`.", "gray"))
    return 0


# ----------------------------------------------------------------------
# init / framework / guide
# ----------------------------------------------------------------------

BOOTSTRAP = """# lotr — skills for this project

This project uses [lotr]({repo}), a CLI that installs AI agent skills from
The Lord of the Skills catalogue into the folder your agent already reads.

## Commands worth knowing

```bash
lotr starter                     # safe defaults for this project
lotr find "code review"          # find skills for a job (alias: lotr search)
lotr show "code review"          # read one before installing it
lotr add "write unit tests"      # install the skills for a task (alias: lotr install)
lotr add --skill <id>            # install exactly the one you read
lotr kickoff "a tauri app"       # several kingdoms for a new project
lotr status                      # what lotr has installed here
lotr update                      # refresh them, leaving your edits alone
lotr frameworks                  # which tools lotr can install for
```

## How it decides

1. It finds your agent tool: `{framework}` ({where}).
2. It matches your task to a kingdom of related skills.
3. It downloads only the canonical ones (a handful of files, not the catalogue).
4. It writes them to `{dest}`.

## The kingdoms

{kingdoms}

Restart your agent after installing so it reads the new files.
"""


def cmd_init(args):
    root = Path(args.project_root).resolve()
    if not root.is_dir():
        return fail("no such folder: %s" % root, "Run lotr from the project you want to set up.", code=2)
    banner()
    info = detect_stack(root)
    framework = info["framework"] or args.framework
    lotr_dir = root / ".lotr"
    lotr_dir.mkdir(parents=True, exist_ok=True)

    kingdoms = "\n".join("- %s %s — %s" % (i["symbol"], i["name"], i["domain"])
                         for i in KINGDOMS.values())
    dest = ""
    where = "not detected yet"
    if framework and framework in FRAMEWORKS:
        dest = str(resolve_destination(framework, root))
        where = {"config": "pinned in .lotr/config.json", "marker": "found in this folder",
                 "remembered": "remembered from earlier"}.get(info.get("framework_source"), "chosen")
    (lotr_dir / "AGENTS.md").write_text(
        BOOTSTRAP.format(repo=REPO_URL, framework=framework or "your agent",
                         where=where, dest=dest or "your agent's skills folder",
                         kingdoms=kingdoms), encoding="utf-8")
    out("  %s wrote %s" % (c("✓", "green"), c(str(lotr_dir / "AGENTS.md"), "blue")))

    config = project.read_config(root)
    if not config.get("framework") or not project.explicit_framework(root):
        project.write_config(root, framework=framework, language=info["language"],
                             stack=info["stack"], framework_source=project.SOURCE_AUTO,
                             initialized_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        out("  %s wrote %s" % (c("✓", "green"), c(str(project.config_path(root)), "blue")))
    else:
        out("  %s kept %s (framework already pinned)" % (c("✓", "green"),
                                                        c(str(project.config_path(root)), "blue")))
    out("    framework: %s   language: %s" % (c(framework or "none detected", "gold"), info["language"]))

    gitignore = root / ".gitignore"
    if gitignore.is_file():
        text = gitignore.read_text(encoding="utf-8", errors="replace")
        if ".lotr/" not in text:
            gitignore.write_text(text.rstrip() + "\n.lotr/\n", encoding="utf-8")
            out("  %s added .lotr/ to .gitignore" % c("✓", "green"))
    out()
    if framework:
        out(c("  Next:  lotr starter", "gray"))
        out(c("         lotr install \"what you are working on\"", "gray"))
    else:
        out(c("  No agent tool found in this folder yet.", "gray"))
        out(c("  Tell lotr which one you use:  lotr framework set cursor", "gray"))
    return 0


def cmd_framework(args):
    root = Path(args.project_root).resolve()
    action = getattr(args, "framework_action", None) or "show"
    if action == "set":
        name = args.framework_name
        if name not in FRAMEWORKS:
            close = searchmod.suggest_kingdoms(list(FRAMEWORKS), name)
            hint = "Did you mean: %s?" % ", ".join(close) if close else "Run `lotr frameworks` for the list."
            return fail("unknown framework %r" % name, hint, code=2)
        old = project.read_config(root).get("framework")
        path = project.write_config(root, framework=name, framework_source=project.SOURCE_EXPLICIT)
        banner()
        out("  %s framework: %s → %s" % (c("✓", "green"), c(old or "(none)", "gray"), c(name, "gold")))
        out("  written to %s" % c(str(path), "blue"))
        out("  installs to %s" % c(str(destination(name, root)), "blue"))
        return 0
    if action == "reset":
        cfg = project.read_config(root)
        cfg.pop("framework", None)
        cfg.pop("framework_source", None)
        path = project.config_path(root)
        if path.is_file():
            path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        banner()
        out("  %s cleared the pinned framework; detection decides again" % c("✓", "green"))
        out("  detected now: %s" % c(detect_stack(root)["framework"] or "none", "gold"))
        return 0
    # show
    info = detect_stack(root)
    banner()
    out(c("[framework]", "bold"), root)
    out("  using      %s" % c(str(info["framework"] or "none"), "gold"))
    out("  source     %s" % (info.get("framework_source") or "none"))
    pinned = project.read_config(root).get("framework")
    out("  pinned     %s" % (pinned or "(nothing pinned)"))
    if info["framework"]:
        out("  writes to  %s" % c(str(destination(info["framework"], root)), "blue"))
    out()
    out(c("  lotr framework set <name>   pin a tool", "gray"))
    out(c("  lotr framework reset        go back to detection", "gray"))
    return 0


def cmd_guide(args):
    banner()
    out(c("SET UP A PROJECT (once)", "gold"))
    out("  lotr init                       write .lotr/AGENTS.md so your agent knows lotr")
    out("  lotr framework set cursor       pin the tool if detection misses it")
    out("  lotr starter                    install safe defaults for that tool")
    out()
    out(c("GET A SKILL FOR A JOB", "gold"))
    out("  lotr find \"code review\"         find skills, read the one-liners (alias: search)")
    out("  lotr show \"code review\"         read the actual file before installing")
    out("  lotr add \"write tests\"          install what matches (alias: install)")
    out("  lotr add --skill <id>           install exactly the one you read")
    out("  lotr install --kingdom mordor   install a whole kingdom")
    out("  lotr kickoff \"a tauri app\"      several kingdoms for a new project")
    out()
    out(c("KEEP IT TIDY", "gold"))
    out("  lotr status                     what lotr installed here, and what changed")
    out("  lotr update                     refresh, leaving your edits alone")
    out("  lotr list                       what is available for your tool")
    out()
    out(c("LOOK AROUND", "gold"))
    out("  lotr frameworks                 the tools lotr can install for")
    out("  lotr kingdoms                   the twelve kingdoms")
    out("  lotr detect                     what lotr sees in this folder")
    out()
    out(c("Catalogue: %s" % SITE_URL, "gray"))
    out(c("Source:    %s" % REPO_URL, "gray"))
    return 0


# ----------------------------------------------------------------------
# Argument parsing
# ----------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="lotr",
        description="Install the AI agent skill you need, into the tool you already use.",
        epilog="Catalogue: %s   ·   Source: %s" % (SITE_URL, REPO_URL),
    )
    parser.add_argument("--version", action="version", version="lotr %s" % __version__)

    def catalogue_flags(p):
        p.add_argument("--offline", action="store_true",
                       help="use the cached catalogue; never touch the network")
        p.add_argument("--refresh", action="store_true",
                       help="download a fresh catalogue index even if the cache is warm")

    p_init = parser.add_subparsers(dest="command")

    p = p_init.add_parser("init", help="set up .lotr/ in this project")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")

    p = p_init.add_parser("install", aliases=["add"], help="install the skills for a task")
    p.add_argument("intent", nargs="?", help="what you are doing, in your own words")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")
    p.add_argument("--kingdom")
    p.add_argument("--skill", help="install exactly this skill id")
    p.add_argument("--all", action="store_true", help="include non-canonical skills")
    p.add_argument("--limit", type=int, default=6,
                   help="how many skills to install (default 6)")
    p.add_argument("--force", action="store_true", help="overwrite files that are already there")
    catalogue_flags(p)

    p = p_init.add_parser("preview", help="show what would be installed, write nothing")
    p.add_argument("intent", nargs="?")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")
    p.add_argument("--kingdom")
    p.add_argument("--skill")
    p.add_argument("--all", action="store_true")
    p.add_argument("--limit", type=int, default=10)
    catalogue_flags(p)

    p = p_init.add_parser("kickoff", help="set up a new project across several kingdoms")
    p.add_argument("intent", nargs="?")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")
    p.add_argument("--all", action="store_true")
    p.add_argument("--top-kingdoms", type=int, default=6)
    p.add_argument("--skills-per-kingdom", type=int, default=2)
    p.add_argument("--force", action="store_true")
    catalogue_flags(p)

    p = p_init.add_parser("starter", help="install safe defaults for your tool")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")
    p.add_argument("--all", action="store_true")
    p.add_argument("--skills-per-kingdom", type=int, default=3)
    p.add_argument("--force", action="store_true")
    catalogue_flags(p)

    p = p_init.add_parser("design", help="install UI and design skills from Minas Tirith")
    p.add_argument("intent", nargs="?")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")
    p.add_argument("--canonical", action="store_true")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--force", action="store_true")
    catalogue_flags(p)

    p = p_init.add_parser("search", aliases=["find"], help="search the catalogue")
    p.add_argument("query")
    p.add_argument("--kingdom")
    p.add_argument("--framework")
    p.add_argument("--canonical", action="store_true")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    catalogue_flags(p)

    p = p_init.add_parser("show", help="read a skill before installing it")
    p.add_argument("query", nargs="?")
    p.add_argument("--id", help="exact skill id")
    p.add_argument("--kingdom")
    p.add_argument("--framework")
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--lines", type=int, default=40)
    p.add_argument("--full", action="store_true", help="print the whole file")
    catalogue_flags(p)

    p = p_init.add_parser("list", help="what is available for your tool")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")
    p.add_argument("--all", action="store_true")
    catalogue_flags(p)

    p = p_init.add_parser("status", help="what lotr has installed in this project")
    p.add_argument("--project-root", default=".")

    p = p_init.add_parser("update", help="refresh installed skills, leaving your edits alone")
    p.add_argument("--project-root", default=".")
    p.add_argument("--framework")
    p.add_argument("--force", action="store_true", help="also overwrite files you edited")
    p.add_argument("--dry-run", action="store_true")
    catalogue_flags(p)

    p = p_init.add_parser("detect", help="what lotr sees in this folder")
    p.add_argument("--project-root", default=".")

    p = p_init.add_parser("kingdoms", help="the eleven kingdoms")

    p = p_init.add_parser("frameworks", help="the agent tools lotr can install for")

    p = p_init.add_parser("guide", help="every command, on one screen")

    p = p_init.add_parser("framework", help="pin or show the agent tool for this project")
    sub = p.add_subparsers(dest="framework_action")
    s = sub.add_parser("set", help="pin a tool for this project")
    s.add_argument("framework_name")
    s.add_argument("--project-root", default=".")
    s = sub.add_parser("show", help="what this project resolves to")
    s.add_argument("--project-root", default=".")
    s = sub.add_parser("reset", help="forget the pin and use detection")
    s.add_argument("--project-root", default=".")
    p.add_argument("--project-root", default=".")
    return parser


COMMANDS = {
    "init": cmd_init,
    "install": cmd_install,
    "add": cmd_install,
    "preview": cmd_preview,
    "kickoff": cmd_kickoff,
    "starter": cmd_starter,
    "design": cmd_design,
    "search": cmd_search,
    "find": cmd_search,
    "show": cmd_show,
    "list": cmd_list,
    "status": cmd_status,
    "update": cmd_update,
    "detect": cmd_detect,
    "kingdoms": cmd_kingdoms,
    "frameworks": cmd_frameworks,
    "guide": cmd_guide,
    "framework": cmd_framework,
}

KNOWN = set(COMMANDS) | {"-h", "--help", "--version"}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)

    # `lotr "write unit tests"` — shorthand for install (or kickoff, if it
    # reads like a project description rather than a task).
    if argv and argv[0] not in KNOWN and not argv[0].startswith("-"):
        intent = argv[0]
        argv = (["kickoff"] if is_kickoff_intent(intent) else ["install"]) + argv

    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0
    handler = COMMANDS.get(args.command)
    if not handler:
        parser.print_help()
        return 2
    try:
        return handler(args)
    except KeyboardInterrupt:
        err("")
        return 130
    except UnknownFramework as e:
        return fail(str(e), code=2)
    except FileNotFoundError as e:
        return fail(str(e), "Check the folder you are running lotr in.", code=2)


if __name__ == "__main__":
    sys.exit(main())
