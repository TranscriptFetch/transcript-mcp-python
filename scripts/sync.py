#!/usr/bin/env python3
"""Write every package in packages/ from core/ and the PACKAGES table below.

Each package is a complete, installable copy: its own pyproject.toml, README,
LICENSE, entry point, and copies of core/_core.py and core/tool_defs.json.

    python scripts/sync.py           write packages/*
    python scripts/sync.py --check   exit 1 if anything in packages/ is out of date
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.1.0"
REPO = "https://github.com/TranscriptFetch/transcript-mcp-python"

PACKAGES = [
    {
        "name": "tiktok-transcript-mcp",
        "platform": "TikTok",
        "landing": "https://transcriptfetch.com/tiktok-mcp-server",
        "summary": "TikTok transcript MCP server for Claude, Cursor and ChatGPT: TikTok video transcripts with timestamps, AI transcription when a video has no captions, TikTok search and profiles. Also YouTube and Instagram. By TranscriptFetch.",
        "keywords": ["tiktok", "tiktok-transcript", "tiktok-captions", "tiktok-mcp"],
        "instructions": (
            "This server is set up for TikTok first. Give get_transcript a TikTok video URL, a vm.tiktok.com or "
            "vt.tiktok.com share link, or the text TikTok's share button copies: it returns the transcript with "
            "timestamps, from the captions when the video has them and transcribed from the audio when it has none. "
            'search_videos with platform "tiktok" searches TikTok, list_channel_videos lists a TikTok profile and '
            "list_playlist_videos a TikTok playlist. YouTube and Instagram links work too."
        ),
        "lead": (
            "Give Claude, Cursor, ChatGPT or any MCP client the transcript of a TikTok video from its link: the "
            "captions with timestamps, or an AI transcription of the speech when the video has no captions. It also "
            "searches TikTok and lists a profile's videos, so your assistant can pull a batch of TikTok transcripts "
            "in one conversation. YouTube and Instagram work too."
        ),
        "examples": [
            "Get the transcript of this TikTok and summarize it: https://www.tiktok.com/@user/video/...",
            "Get the transcripts of the five newest TikTok videos from @nasa and say what each one covers.",
            'Search TikTok for "sourdough starter" and pull the transcripts of the top 3 videos.',
        ],
        "platform_notes": (
            "## TikTok links it takes\n\n"
            "A TikTok video URL (`https://www.tiktok.com/@user/video/...`), a `vm.tiktok.com` or `vt.tiktok.com` "
            "share link, or the whole text TikTok's share button copies. Many TikTok clips have no captions: those are "
            "transcribed from the audio automatically, and a clip with no speech is never charged.\n"
        ),
    },
    {
        "name": "instagram-transcript-mcp",
        "platform": "Instagram",
        "landing": "https://transcriptfetch.com/instagram-mcp-server",
        "summary": "Instagram transcript MCP server for Claude, Cursor and ChatGPT: Instagram Reel and video transcripts with timestamps, AI transcription when a Reel has no captions, Instagram search and profiles. Also YouTube and TikTok. By TranscriptFetch.",
        "keywords": ["instagram", "instagram-reels", "instagram-transcript", "reels-transcript", "instagram-mcp"],
        "instructions": (
            "This server is set up for Instagram first. Give get_transcript an Instagram Reel or video post URL: it "
            "returns the transcript with timestamps, from the captions when the Reel has them and transcribed from the "
            'audio when it has none. search_videos with platform "instagram" searches Instagram and '
            "list_channel_videos lists an Instagram profile's videos. YouTube and TikTok links work too."
        ),
        "lead": (
            "Give Claude, Cursor, ChatGPT or any MCP client the transcript of an Instagram Reel or video post from its "
            "link: the captions with timestamps, or an AI transcription of the speech when the Reel has no captions, "
            "which most Reels don't. It also searches Instagram and lists a profile's videos, so your assistant can "
            "read a creator's Reels in one conversation. YouTube and TikTok work too."
        ),
        "examples": [
            "Get the transcript of this Reel and turn it into a short summary: https://www.instagram.com/reel/...",
            "List the latest Reels from instagram.com/natgeo and pull the transcripts of the newest three.",
            "Transcribe this Reel and write three hooks in the same style.",
        ],
        "platform_notes": (
            "## Instagram links it takes\n\n"
            "An Instagram Reel URL (`https://www.instagram.com/reel/...`) or video post URL "
            "(`https://www.instagram.com/p/...`), and profile URLs for `list_channel_videos`. Reels without captions are "
            "transcribed from the audio automatically, and a Reel with no speech is never charged.\n"
        ),
    },
    {
        "name": "youtube-transcripts-mcp",
        "platform": "YouTube",
        "landing": "https://transcriptfetch.com/youtube-mcp-server",
        "summary": "YouTube transcripts MCP server for Claude, Cursor and ChatGPT: transcripts of any YouTube video, channel or playlist with timestamps, AI transcription when captions are missing, YouTube search. Works from cloud servers. Also TikTok and Instagram. By TranscriptFetch.",
        "keywords": ["youtube", "youtube-transcript", "youtube-transcripts", "youtube-captions", "youtube-mcp", "youtube-transcript-api"],
        "instructions": (
            "This server is set up for YouTube first. Give get_transcript a YouTube URL or video id: it returns the "
            "transcript with timestamps, from the captions, or transcribed from the audio when a video has none. "
            "search_videos searches YouTube (filter by upload date, length and captions), search_channels finds "
            "channels or playlists, list_channel_videos lists a channel's videos, Shorts or live streams, and "
            "list_playlist_videos a playlist. TikTok and Instagram links work too."
        ),
        "lead": (
            "Give Claude, Cursor, ChatGPT or any MCP client the transcript of any YouTube video from its URL: the "
            "captions or subtitles with timestamps, or an AI transcription of the speech when a video has none. It "
            "also searches YouTube and lists whole channels and playlists, so your assistant can read a creator's "
            "back catalogue in one conversation. It runs on the TranscriptFetch API, so it works from cloud servers "
            "where YouTube blocks direct requests. TikTok and Instagram work too."
        ),
        "examples": [
            "Get the transcript for https://youtu.be/aircAruvnKk and summarize the key points.",
            "List the latest videos from @lexfridman and pull the transcript of the newest one.",
            'Search YouTube for "how transformers work" uploaded this year with captions and list the top 5.',
        ],
        "platform_notes": (
            "## YouTube\n\n"
            "Any YouTube URL or video id: videos, Shorts, live replays. `language` picks a caption track, and "
            '`"original"` gets the creator\'s own language on dubbed videos. Channels take a handle, id or URL; '
            "`list_channel_videos` reads the videos, Shorts or live streams tab, sorted or searched. Because requests "
            "go through the TranscriptFetch API, it works from AWS, GCP and other cloud hosts where YouTube answers "
            "direct requests with RequestBlocked or IpBlocked.\n"
        ),
    },
]

LICENSE = """MIT License

Copyright (c) 2026 TranscriptFetch

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def utm(url: str, pkg: str) -> str:
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}utm_source=pypi&utm_medium=mcp&utm_campaign={pkg}"


def module(pkg: dict) -> str:
    return pkg["name"].replace("-", "_")


def pyproject(pkg: dict) -> str:
    kw = ["mcp", "mcp-server", "model-context-protocol", "claude", "cursor", "chatgpt", *pkg["keywords"],
          "transcript", "transcription", "speech-to-text", "ai-agents", "transcriptfetch"]
    kws = ", ".join(f'"{k}"' for k in dict.fromkeys(kw))
    n = pkg["name"]
    return f'''[build-system]
requires = ["hatchling>=1.27"]
build-backend = "hatchling.build"

[project]
name = "{n}"
version = "{VERSION}"
description = "{pkg["summary"]}"
readme = "README.md"
license = "MIT"
license-files = ["LICENSE"]
requires-python = ">=3.10"
authors = [{{ name = "TranscriptFetch", email = "support@transcriptfetch.com" }}]
keywords = [{kws}]
classifiers = [
  "Development Status :: 4 - Beta",
  "Intended Audience :: Developers",
  "Operating System :: OS Independent",
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.10",
  "Programming Language :: Python :: 3.11",
  "Programming Language :: Python :: 3.12",
  "Programming Language :: Python :: 3.13",
  "Topic :: Multimedia :: Sound/Audio :: Speech",
  "Topic :: Scientific/Engineering :: Artificial Intelligence",
]
dependencies = ["mcp>=1.9,<2", "httpx>=0.27"]

[project.urls]
Homepage = "{utm(pkg["landing"], n)}"
Documentation = "{utm("https://transcriptfetch.com/docs/mcp", n)}"
Pricing = "{utm("https://transcriptfetch.com/pricing", n)}"
Source = "{REPO}"
Issues = "{REPO}/issues"

[project.scripts]
{n} = "{module(pkg)}:main"

[tool.hatch.build.targets.wheel]
packages = ["src/{module(pkg)}"]
'''


def init_py(pkg: dict) -> str:
    return f'''"""{pkg["platform"]} transcript MCP server by TranscriptFetch.

Generated by scripts/sync.py: edit that file, not this one.
"""

from ._core import run

__version__ = "{VERSION}"
NAME = "{pkg["name"]}"
INSTRUCTIONS = {pkg["instructions"]!r}


def main() -> None:
    run(NAME, __version__, INSTRUCTIONS)
'''


MAIN_PY = "from . import main\n\nmain()\n"


def readme(pkg: dict) -> str:
    n, p = pkg["name"], pkg["platform"]
    signup = utm("https://transcriptfetch.com/sign-up", n)
    keys = utm("https://transcriptfetch.com/app/keys", n)
    examples = "\n\n".join(f"> {e}" for e in pkg["examples"])
    return f"""# {n}: {p} transcripts for Claude, Cursor and ChatGPT

{pkg["lead"]}

A [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server that runs locally over stdio and calls the [TranscriptFetch API]({utm(pkg["landing"], n)}) with your key.

## Get an API key

1. Create a free account at [transcriptfetch.com]({signup}). No card needed.
2. Open [Dashboard, then API keys]({keys}) and create a key. It starts with `tf_live_`.
3. Put it in `TRANSCRIPTFETCH_API_KEY` in your client's configuration below.

Every new account gets 50 free credits. Failed, blocked and empty results are never charged.

## Run it

No install needed with [uv](https://docs.astral.sh/uv/):

```bash
TRANSCRIPTFETCH_API_KEY=tf_live_... uvx {n}
```

Or install it with pip (Python 3.10+):

```bash
pip install {n}
{n}
```

## Client configuration

### Claude Desktop

Add this to `claude_desktop_config.json` (Settings, then Developer, then Edit Config):

```json
{{
  "mcpServers": {{
    "transcriptfetch": {{
      "command": "uvx",
      "args": ["{n}"],
      "env": {{ "TRANSCRIPTFETCH_API_KEY": "tf_live_..." }}
    }}
  }}
}}
```

### Claude Code

```bash
claude mcp add transcriptfetch --env TRANSCRIPTFETCH_API_KEY=tf_live_... -- uvx {n}
```

### Cursor

Add the same block under `mcpServers` in `~/.cursor/mcp.json`.

Restart the client and the seven tools appear.

### Prefer a hosted server?

Point any client that supports remote MCP servers at `https://transcriptfetch.com/mcp` (OAuth, or your key as a Bearer header). Nothing to install, and it waits inline for short AI transcriptions.

## Tools

| Tool | What it does |
|---|---|
| `get_transcript` | Transcript of a YouTube, TikTok or Instagram video, or a direct media URL. When a video has no captions but has speech, the audio is transcribed automatically; `ai_fallback: true` goes straight to the audio. Optional `markdown`, `chunks` (about 500 tokens each, for a vector store) and `timestamps: false` |
| `search_videos` | Search YouTube (default), TikTok or Instagram. On YouTube, filter by `upload_date`, `duration` and `captions`, and `sort` by views. `transcripts: N` attaches the first N transcripts |
| `search_channels` | Find YouTube channels (default) or playlists by keyword |
| `list_channel_videos` | A YouTube channel's videos, Shorts or live streams, or a TikTok or Instagram profile's videos |
| `list_channel_playlists` | A YouTube channel's playlists or podcasts |
| `list_playlist_videos` | A YouTube or TikTok playlist's videos |
| `get_credits` | Your remaining credits. Never billed |

These are the same tools, with the same inputs, as the hosted server at `https://transcriptfetch.com/mcp`.

{pkg["platform_notes"]}
## Examples

{examples}

## Pricing

Pay per successful result: a caption transcript or a video list costs 1 credit, and AI transcription costs 1 credit per started 5 minutes of audio, charged only on delivery. Plans start at $5 a month for 1,000 credits; see [pricing]({utm("https://transcriptfetch.com/pricing", n)}).

## Configuration

| Env var | Required | Default |
|---|---|---|
| `TRANSCRIPTFETCH_API_KEY` | yes | none |
| `TRANSCRIPTFETCH_BASE_URL` | no | `https://transcriptfetch.com` |

## Links

- [{p} MCP server]({utm(pkg["landing"], n)}) on transcriptfetch.com
- [MCP docs]({utm("https://transcriptfetch.com/docs/mcp", n)}) and [API docs]({utm("https://transcriptfetch.com/docs", n)})
- The same server for Node.js: [transcriptfetch-mcp on npm](https://www.npmjs.com/package/transcriptfetch-mcp)
- Python SDK: [transcriptfetch-sdk](https://pypi.org/project/transcriptfetch-sdk/)
- Source: [{REPO.removeprefix("https://")}]({REPO})

## License

MIT
"""


def expected() -> dict[Path, str]:
    core = (ROOT / "core" / "_core.py").read_text("utf-8")
    defs = (ROOT / "core" / "tool_defs.json").read_text("utf-8")
    files: dict[Path, str] = {}
    for pkg in PACKAGES:
        d = ROOT / "packages" / pkg["name"]
        src = d / "src" / module(pkg)
        files[d / "pyproject.toml"] = pyproject(pkg)
        files[d / "README.md"] = readme(pkg)
        files[d / "LICENSE"] = LICENSE
        files[src / "__init__.py"] = init_py(pkg)
        files[src / "__main__.py"] = MAIN_PY
        files[src / "_core.py"] = core
        files[src / "tool_defs.json"] = defs
    files[ROOT / "LICENSE"] = LICENSE
    return files


def main() -> int:
    check = "--check" in sys.argv
    stale = []
    for path, text in expected().items():
        current = path.read_text("utf-8") if path.exists() else None
        if current == text:
            continue
        if check:
            stale.append(path.relative_to(ROOT))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, "utf-8")
            print(f"wrote {path.relative_to(ROOT)}")
    if check and stale:
        print("out of date, run python scripts/sync.py:", *stale, sep="\n  ")
        return 1
    if check:
        print("packages/ matches core/ and scripts/sync.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
