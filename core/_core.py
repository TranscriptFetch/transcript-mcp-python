"""MCP server for the TranscriptFetch API, shared by every package in this repo.

Each package carries its own copy of this file (written by scripts/sync.py), so
it installs and runs on its own. Edit core/_core.py, then run
`python scripts/sync.py`; CI fails if a copy differs.

The seven tools, their descriptions and input schemas come from the hosted
TranscriptFetch MCP server's public card (core/tool_defs.json, refreshed by
scripts/sync_tools.py), so this stdio server offers what
https://transcriptfetch.com/mcp offers. Each tool calls one v2 API endpoint with
the key in TRANSCRIPTFETCH_API_KEY and returns the API's JSON as text.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path
from typing import Any, Callable

import httpx
import mcp.types as types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

DEFAULT_BASE_URL = "https://transcriptfetch.com"
ENV_API_KEY = "TRANSCRIPTFETCH_API_KEY"
ENV_BASE_URL = "TRANSCRIPTFETCH_BASE_URL"
KEY_HELP = (
    f"Missing {ENV_API_KEY}. Create a free key (50 credits, no card needed) at "
    "https://transcriptfetch.com/app/keys and set it in your MCP client's config."
)

# search_videos and list_channel_videos take transcripts: N (1 to 5) and attach
# the caption transcripts of the first N rows, as on the hosted server. Each text
# is cut at LIST_TRANSCRIPT_CHARS so a few long videos cannot flood the context;
# get_transcript returns the whole of one.
LIST_TRANSCRIPTS_MAX = 5
LIST_TRANSCRIPT_CHARS = 12_000
TAKES_TRANSCRIPTS = {"search_videos", "list_channel_videos"}

Args = dict[str, Any]


def _pick(a: Args, keys: list[str]) -> Args:
    return {k: a[k] for k in keys if a.get(k) is not None}


def _transcript_body(a: Args) -> Args:
    body = _pick(a, ["video", "language", "timestamps", "markdown", "chunks"])
    # The default mode reads captions and, when a video has none but has
    # speech, transcribes the audio (billed on delivery). ai_fallback: true
    # goes straight to the audio.
    if a.get("ai_fallback") is True:
        body["mode"] = "audio"
    return body


ROUTES: dict[str, tuple[str, Callable[[Args], Args]]] = {
    "get_transcript": ("/api/v2/transcripts/video", _transcript_body),
    "search_videos": (
        "/api/v2/transcripts/search",
        lambda a: _pick(a, ["query", "platform", "upload_date", "duration", "sort", "captions", "limit"]),
    ),
    "search_channels": (
        "/api/v2/transcripts/search",
        lambda a: {**_pick(a, ["query", "limit"]), "type": a.get("type") or "channel"},
    ),
    "list_channel_videos": (
        "/api/v2/transcripts/channel",
        lambda a: _pick(a, ["channel", "tab", "sort", "query", "limit"]),
    ),
    "list_channel_playlists": (
        "/api/v2/transcripts/channel",
        lambda a: {**_pick(a, ["channel", "limit"]), "tab": a.get("tab") or "playlists"},
    ),
    "list_playlist_videos": ("/api/v2/transcripts/playlist", lambda a: _pick(a, ["playlist", "limit"])),
}
TOOL_NAMES = [*ROUTES, "get_credits"]


class ToolError(Exception):
    """A failure the client sees as the tool's error result."""


def load_tools() -> list[types.Tool]:
    defs = json.loads(Path(__file__).with_name("tool_defs.json").read_text("utf-8"))
    return [types.Tool.model_validate(d) for d in defs["tools"] if d["name"] in TOOL_NAMES]


class ApiClient:
    def __init__(self, user_agent: str) -> None:
        key = os.environ.get(ENV_API_KEY, "").strip()
        if not key:
            raise ToolError(KEY_HELP)
        base = os.environ.get(ENV_BASE_URL, DEFAULT_BASE_URL).rstrip("/")
        self._http = httpx.AsyncClient(
            base_url=base,
            # AI transcription of a long video can take minutes.
            timeout=httpx.Timeout(600.0, connect=20.0),
            headers={
                "Authorization": f"Bearer {key}",
                "Accept": "application/json",
                "User-Agent": user_agent,
            },
        )

    async def request(self, method: str, path: str, body: Args | None = None) -> Any:
        try:
            res = await self._http.request(method, path, json=body)
        except httpx.HTTPError as e:
            raise ToolError(f"Could not reach TranscriptFetch: {e}") from e
        try:
            payload = res.json() if res.content else None
        except ValueError:
            payload = None
        if res.status_code >= 400:
            message = None
            if isinstance(payload, dict) and isinstance(payload.get("error"), dict):
                message = payload["error"].get("message")
            raise ToolError(message or f"Request failed with status {res.status_code}")
        # The API wraps successes as { ok, request_id, data, usage }.
        if isinstance(payload, dict) and payload.get("data") is not None:
            return payload["data"]
        return payload


def _read_transcripts(raw: Any) -> int:
    if raw is None:
        return 0
    n = raw
    if isinstance(raw, str) and raw.strip():
        try:
            n = int(raw)
        except ValueError:
            n = None
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= LIST_TRANSCRIPTS_MAX:
        raise ToolError(f'"transcripts" must be a whole number from 1 to {LIST_TRANSCRIPTS_MAX}.')
    return n


async def _attach_transcripts(client: ApiClient, data: Any, n: int, language: Any) -> Any:
    videos = data.get("videos") if isinstance(data, dict) else None
    if not isinstance(videos, list) or not videos:
        return data
    picked = videos[:n]
    ids = [str(v.get("url") or v.get("video_id") or v.get("videoId") or "") for v in picked]
    body: Args = {"video_ids": ids, "mode": "captions"}
    if language is not None:
        body["language"] = language
    batch = await client.request("POST", "/api/v2/transcripts/batch", body)
    results = (batch or {}).get("results") or [] if isinstance(batch, dict) else []
    out = []
    for i, v in enumerate(videos):
        if i >= len(picked):
            out.append(v)
            continue
        e = results[i] if i < len(results) else None
        if not isinstance(e, dict):
            out.append({**v, "transcript": {"outcome": "error", "reason": "Could not fetch this transcript right now."}})
            continue
        text = e.get("text")
        if e.get("outcome") != "ok" or not text:
            err = e.get("error") or {}
            none = err.get("code") in ("no_captions", "no_transcript")
            out.append({**v, "transcript": {"outcome": "no_transcript" if none else "error", "reason": err.get("message") or "No caption transcript."}})
            continue
        t: Args = {"outcome": "ok", "language": e.get("language")}
        if len(text) > LIST_TRANSCRIPT_CHARS:
            t["text"] = re.sub(r"\s+\S*$", "", text[:LIST_TRANSCRIPT_CHARS]) + " ..."
            t["truncated"] = True
        else:
            t["text"] = text
        out.append({**v, "transcript": t})
    return {**data, "videos": out}


async def call_tool(client: ApiClient, name: str, args: Args) -> str:
    if name == "get_credits":
        return json.dumps(await client.request("GET", "/api/v2/me"), indent=2, ensure_ascii=False)
    route = ROUTES.get(name)
    if route is None:
        raise ToolError(f"Unknown tool: {name}")
    path, body = route
    transcripts = _read_transcripts(args.get("transcripts")) if name in TAKES_TRANSCRIPTS else 0
    language = args.get("language") if name in TAKES_TRANSCRIPTS else None
    if language is not None and transcripts == 0:
        raise ToolError('"language" picks the caption language of the transcripts: pass "transcripts" too.')
    data = await client.request("POST", path, body(args))
    if transcripts:
        data = await _attach_transcripts(client, data, transcripts, language)
    return json.dumps(data, indent=2, ensure_ascii=False)


def build_server(name: str, version: str, instructions: str) -> Server:
    defs = json.loads(Path(__file__).with_name("tool_defs.json").read_text("utf-8"))
    server = Server(name, version=version, instructions=f"{instructions}\n\n{defs['instructions']}")
    tools = load_tools()
    state: dict[str, ApiClient] = {}

    @server.list_tools()
    async def _list_tools() -> list[types.Tool]:
        return tools

    @server.call_tool()
    async def _call_tool(tool: str, arguments: Args | None) -> list[types.TextContent]:
        if "client" not in state:
            state["client"] = ApiClient(f"{name}/{version} (python)")
        text = await call_tool(state["client"], tool, arguments or {})
        return [types.TextContent(type="text", text=text)]

    return server


async def _serve(server: Server) -> None:
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


def run(name: str, version: str, instructions: str) -> None:
    asyncio.run(_serve(build_server(name, version, instructions)))
