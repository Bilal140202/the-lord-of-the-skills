"""lotr search — find a skill by what you are trying to do.

Ranking is deliberately simple and explainable:

  every word you type has to appear somewhere (title, tags, summary, repo,
  kingdom), and the score says where it appeared. A word in the title counts
  for more than a word in a summary, because the title is what the skill is.

No embeddings, no network beyond the index, no surprises.
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional

_WORD = re.compile(r"[a-z0-9+#.]+")

# Where a hit counts, and how much.
WEIGHTS = (
    ("title", 6),
    ("tags", 4),
    ("summary", 2),
    ("source_repo", 2),
    ("kingdom", 2),
)


def tokenize(query: str) -> List[str]:
    """Words worth matching. Trailing plurals are trimmed so "tests" finds "testing"."""
    out = []
    for token in _WORD.findall((query or "").lower()):
        if len(token) < 2 and not token.isdigit():
            continue
        if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
            token = token[:-1]
        if token not in out:
            out.append(token)
    return out


def _haystacks(skill: Dict) -> Dict[str, str]:
    tags = " ".join(skill.get("tags") or []).lower()
    return {
        "title": (skill.get("title") or "").lower(),
        "tags": tags,
        "summary": (skill.get("summary") or "").lower(),
        "source_repo": (skill.get("source_repo") or "").lower(),
        "kingdom": " ".join([(skill.get("kingdom") or ""), (skill.get("kingdom_label") or "")]).lower(),
    }


def score_skill(skill: Dict, tokens: List[str], require_all: bool = True,
                boost_terms: Optional[List[str]] = None) -> int:
    """How well a skill matches.

    require_all=True (search): every token must appear somewhere, else 0.
    require_all=False (ranking a shortlist): every token that appears scores,
    so "write unit tests" still ranks a skill about testing first.

    boost_terms add a small bonus, used for the project's language and stack so
    a Python project gets pytest over Rails.
    """
    hay = _haystacks(skill)
    total = 0
    for token in tokens:
        best = 0
        for field, weight in WEIGHTS:
            if token in hay[field]:
                best = max(best, weight)
        if not best:
            if require_all:
                return 0
            continue
        total += best
    for term in boost_terms or []:
        term = (term or "").lower().strip()
        if len(term) < 3:
            continue
        if term in hay["title"] or term in hay["tags"] or term in hay["summary"]:
            total += 3
    return total


def search(index: Dict, query: str, kingdom: Optional[str] = None,
           framework: Optional[str] = None, canonical: Optional[bool] = None,
           limit: Optional[int] = None) -> List[Dict]:
    """Ranked skills for a query. Every returned dict carries `_score`."""
    skills = index.get("skills") or []
    tokens = tokenize(query)

    candidates = []
    for skill in skills:
        if kingdom and skill.get("kingdom") != kingdom:
            continue
        if framework and framework not in (skill.get("frameworks") or []):
            continue
        if canonical is True and not skill.get("canonical"):
            continue
        if canonical is False and skill.get("canonical"):
            continue
        candidates.append(skill)

    if not tokens:
        ranked = [dict(s, _score=0) for s in candidates]
        ranked.sort(key=lambda s: (s.get("title") or "").lower())
        return ranked[:limit] if limit else ranked

    hits = []
    for skill in candidates:
        score = score_skill(skill, tokens)
        if score:
            entry = dict(skill)
            entry["_score"] = score
            hits.append(entry)

    # Rank: score, then canonical first, then shorter titles (tighter match), then title.
    hits.sort(key=lambda s: (-s["_score"], 0 if s.get("canonical") else 1,
                             len(s.get("title") or ""), (s.get("title") or "").lower()))
    return hits[:limit] if limit else hits


def best(index: Dict, query: str, **kwargs) -> Optional[Dict]:
    results = search(index, query, limit=1, **kwargs)
    return results[0] if results else None


def suggest_kingdoms(known: List[str], name: str) -> List[str]:
    """Close matches for a mistyped kingdom name."""
    import difflib
    return difflib.get_close_matches((name or "").lower(), known, n=3, cutoff=0.6)
