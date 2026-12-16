# TranscriptFetch MCP servers for Python

Three MCP servers on PyPI that give Claude, Cursor, ChatGPT and any other [Model Context Protocol](https://modelcontextprotocol.io) client video transcripts from the [TranscriptFetch API](https://transcriptfetch.com/?utm_source=github&utm_medium=mcp&utm_campaign=transcript-mcp-python). Each one leads with a platform and handles all three:

| Package | For | Run it |
|---|---|---|
| [tiktok-transcript-mcp](packages/tiktok-transcript-mcp) | TikTok video transcripts, TikTok search and profiles | `uvx tiktok-transcript-mcp` |
| [instagram-transcript-mcp](packages/instagram-transcript-mcp) | Instagram Reel and video transcripts, Instagram profiles | `uvx instagram-transcript-mcp` |
| [youtube-transcripts-mcp](packages/youtube-transcripts-mcp) | YouTube video, channel and playlist transcripts, YouTube search | `uvx youtube-transcripts-mcp` |

All three need `TRANSCRIPTFETCH_API_KEY`: [create a free key](https://transcriptfetch.com/sign-up?utm_source=github&utm_medium=mcp&utm_campaign=transcript-mcp-python) (50 credits, no card). When a video has no captions, its speech is transcribed automatically, and failed or empty results are never charged. They offer the same seven tools as the hosted server at `https://transcriptfetch.com/mcp` and the Node.js server [transcriptfetch-mcp](https://github.com/TranscriptFetch/youtube-tiktok-instagram-transcript-mcp).

## Layout

- `core/_core.py`: the server, shared by every package.
- `core/tool_defs.json`: the tools' descriptions and input schemas, from the hosted server's public card (`python scripts/sync_tools.py`).
- `scripts/sync.py`: writes `packages/*` (pyproject, README, entry point and copies of `core/`). CI fails if they differ (`--check`).
- `scripts/smoke.py`: starts each installed server and checks its tools.

## Releasing

Bump `VERSION` in `scripts/sync.py`, run `python scripts/sync.py`, commit, then push a tag (`git tag v0.1.1 && git push --tags`). `.github/workflows/release.yml` builds, smoke-tests and publishes each package to PyPI with trusted publishing, in its own GitHub environment (`pypi-tiktok`, `pypi-instagram`, `pypi-youtube`).

## License

MIT
