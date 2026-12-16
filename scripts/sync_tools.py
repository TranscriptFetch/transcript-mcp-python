#!/usr/bin/env python3
"""Refresh core/tool_defs.json from the hosted TranscriptFetch MCP server's public card.

Keeps the seven tools core/_core.py routes, with their titles, descriptions,
annotations and input schemas. outputSchema is left out: this server returns the
API's JSON as text, and a declared outputSchema obliges structuredContent.

    python scripts/sync_tools.py           write core/tool_defs.json, then run scripts/sync.py
    python scripts/sync_tools.py --check   exit 1 if it is out of date
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "core" / "tool_defs.json"
CARD = os.environ.get("TRANSCRIPTFETCH_CARD_URL", "https://transcriptfetch.com/.well-known/mcp/server-card.json")
TOOLS = ["get_transcript", "search_videos", "search_channels", "list_channel_videos",
         "list_channel_playlists", "list_playlist_videos", "get_credits"]


def build() -> str:
    req = urllib.request.Request(CARD, headers={"User-Agent": "transcript-mcp-python sync_tools"})
    card = json.load(urllib.request.urlopen(req, timeout=30))
    by_name = {t["name"]: t for t in card["tools"]}
    missing = [n for n in TOOLS if n not in by_name]
    if missing:
        raise SystemExit(f"the hosted card has no {missing}")
    keep = ("name", "title", "description", "annotations", "inputSchema")
    tools = [{k: by_name[n][k] for k in keep if k in by_name[n]} for n in TOOLS]
    doc = {"hosted_version": card["version"], "source": CARD, "instructions": card["instructions"], "tools": tools}
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    text = build()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text("utf-8") != text:
            print("core/tool_defs.json is out of date: run python scripts/sync_tools.py")
            return 1
        print("core/tool_defs.json matches the hosted server")
        return 0
    OUT.write_text(text, "utf-8")
    print(f"wrote core/tool_defs.json from hosted {json.loads(text)['hosted_version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
