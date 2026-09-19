# MCP Server for The Lord of the Skills

Query 17,000+ AI agent skills via Model Context Protocol (MCP).

## Install

```bash
pip install -r mcp/requirements.txt
```

## Run

```bash
# Start server (stdio transport — for Claude Desktop / Cursor)
python -m mcp.server

# Self-check pure logic (no network, no MCP framework)
python -m mcp.server --self-check
```

## Configure Clients

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)
or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "lotr-skills": {
      "command": "python",
      "args": ["-m", "mcp.server"]
    }
  }
}
```

### Cursor

Create `.mcp.json` in your project root:

```json
{
  "mcpServers": {
    "lotr-skills": {
      "command": "python",
      "args": ["-m", "mcp.server"]
    }
  }
}
```

### VS Code (Copilot)

Add to your workspace or user settings under `mcp`:

```json
{
  "mcp": {
    "servers": {
      "lotr-skills": {
        "command": "python",
        "args": ["-m", "mcp.server"]
      }
    }
  }
}
```

## Tools

| Tool | Description |
|------|-------------|
| `search_skills(query, kingdom?, framework?, limit?)` | Search the catalog by keyword. Optional kingdom and framework filters. |
| `get_skill_content(path)` | Fetch raw markdown content of a skill by its `path` field. |
| `list_kingdoms()` | List all 11 kingdoms with skill counts, sorted descending. |

## Example

```
User: search_skills("code review", framework="claude-code", limit=3)
→ [
    {"title": "Code Review Workflow", "kingdom": "gondor", ...},
    {"title": "PR Review Checklist", "kingdom": "rivendell", ...},
    ...
  ]

User: get_skill_content("skills/gondor/claude-code/.../code-review.md")
→ "# Code Review Workflow\n\n..."
```

## Acceptance Criteria

- [x] Server starts and responds to tool calls via stdio
- [x] `search_skills` returns relevant results with filters
- [x] `get_skill_content` fetches raw markdown from GitHub
- [x] `list_kingdoms` returns all kingdoms with counts
- [x] Claude Desktop / Cursor can discover and connect
- [x] Self-check passes without network or framework
