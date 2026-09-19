"""MCP server for The Lord of the Skills."""

import json
import sys
import urllib.request
from pathlib import Path

# ── Config ──────────────────────────────────────────────────────────────────
INDEX_URL = "https://raw.githubusercontent.com/Bilal140202/the-lord-of-the-skills/main/skills/index.json"
RAW_BASE = "https://raw.githubusercontent.com/Bilal140202/the-lord-of-the-skills/main"
LOCAL_INDEX = Path(__file__).resolve().parent.parent / "skills" / "index.json"
DEFAULT_LIMIT = 10

# ── Pure logic (no MCP, no network) ──────────────────────────────────────────
def _load_index() -> dict:
    """Try remote index, fall back to local checkout."""
    try:
        req = urllib.request.Request(INDEX_URL, headers={"User-Agent": "lotr-mcp/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except Exception:
        if LOCAL_INDEX.exists():
            with open(LOCAL_INDEX, encoding="utf-8") as f:
                return json.load(f)
        raise RuntimeError("Could not load skills index (no network, no local file)")


def _search(skills: list[dict], query: str, kingdom: str | None, framework: str | None, limit: int) -> list[dict]:
    """ponytail: linear scan, O(n) where n=17659 entries (~3.5MB string scan, sub-second).
    Upgrade path: build an inverted index (term -> skill ids) if latency matters."""
    q = query.lower()
    results: list[dict] = []
    for s in skills:
        if kingdom and s.get("kingdom") != kingdom:
            continue
        if framework and framework not in s.get("frameworks", []):
            continue
        haystack = " ".join([
            s.get("title", ""),
            s.get("summary", ""),
            " ".join(s.get("tags", [])),
        ]).lower()
        if q in haystack:
            results.append({
                "title": s["title"],
                "kingdom": s["kingdom"],
                "frameworks": s["frameworks"],
                "summary": s["summary"],
                "path": s["path"],
                "source_repo": s["source_repo"],
            })
            if len(results) >= limit:
                break
    return results


def _fetch_content(path: str) -> str:
    """Fetch raw markdown for a skill path."""
    url = f"{RAW_BASE}/{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "lotr-mcp/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8")


def _list_kingdoms(kingdoms: dict[str, int]) -> list[dict]:
    return [{"name": k, "count": v} for k, v in sorted(kingdoms.items(), key=lambda kv: -kv[1])]


# ── Self-check (no MCP, no network for pure logic) ──────────────────────────
def _self_check() -> None:
    """Assert the pure logic works without any MCP or network call."""
    index = _load_index()
    skills = index.get("skills", [])
    kingdoms = index.get("kingdoms", {})
    assert len(skills) > 0, "index empty"
    assert len(kingdoms) > 0, "no kingdoms"
    
    results = _search(skills, "code review", None, None, 3)
    assert isinstance(results, list)
    if results:
        assert "title" in results[0]
        assert "path" in results[0]
    
    mordor = _search(skills, "security", "mordor", None, 5)
    assert all(s["kingdom"] == "mordor" for s in mordor)
    
    listed = _list_kingdoms(kingdoms)
    assert len(listed) == len(kingdoms)
    assert listed[0]["count"] >= listed[-1]["count"], "not sorted descending"
    
    print(f"OK — {len(skills)} skills, {len(kingdoms)} kingdoms")


# ── MCP wiring (lazy — only loaded when running as server) ──────────────────
def main() -> None:
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("the-lord-of-the-skills")
    index = _load_index()
    skills = index.get("skills", [])
    kingdoms = index.get("kingdoms", {})

    @mcp.tool()
    def search_skills(query: str, kingdom: str = None, framework: str = None, limit: int = DEFAULT_LIMIT) -> list[dict]:
        """Search the skill catalog by keyword. Filters by kingdom and/or framework."""
        return _search(skills, query, kingdom, framework, limit)

    @mcp.tool()
    def get_skill_content(path: str) -> str:
        """Fetch raw markdown content of a skill by its `path` field from the index."""
        return _fetch_content(path)

    @mcp.tool()
    def list_kingdoms() -> list[dict]:
        """List all 11 kingdoms with skill counts, sorted descending."""
        return _list_kingdoms(kingdoms)

    mcp.run()


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        _self_check()
    else:
        main()
