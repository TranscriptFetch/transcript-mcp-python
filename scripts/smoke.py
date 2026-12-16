#!/usr/bin/env python3
"""Start each installed server over stdio, list its tools, and call get_credits.

    python scripts/smoke.py tiktok-transcript-mcp instagram-transcript-mcp youtube-transcripts-mcp

Without TRANSCRIPTFETCH_API_KEY, get_credits must come back as a tool error that
says how to get a key; with one, it must succeed.
"""

from __future__ import annotations

import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

EXPECTED = sorted(["get_transcript", "search_videos", "search_channels", "list_channel_videos",
                   "list_channel_playlists", "list_playlist_videos", "get_credits"])


async def check(command: str) -> None:
    params = StdioServerParameters(command=command, args=[], env=dict(os.environ))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            names = sorted(t.name for t in (await session.list_tools()).tools)
            assert names == EXPECTED, f"{command}: tools {names}"
            res = await session.call_tool("get_credits", {})
            text = res.content[0].text if res.content else ""
            if os.environ.get("TRANSCRIPTFETCH_API_KEY"):
                assert not res.isError, f"{command}: get_credits failed: {text}"
                outcome = "get_credits ok"
            else:
                assert res.isError and "TRANSCRIPTFETCH_API_KEY" in text, f"{command}: {text}"
                outcome = "get_credits asks for a key"
            print(f"{command}: {init.serverInfo.name} {init.serverInfo.version}, {len(names)} tools, {outcome}")


async def main(commands: list[str]) -> None:
    for c in commands:
        await check(c)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
