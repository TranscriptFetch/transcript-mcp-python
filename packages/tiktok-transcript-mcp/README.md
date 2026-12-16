# tiktok-transcript-mcp: TikTok transcripts for Claude, Cursor and ChatGPT

Give Claude, Cursor, ChatGPT or any MCP client the transcript of a TikTok video from its link: the captions with timestamps, or an AI transcription of the speech when the video has no captions. It also searches TikTok and lists a profile's videos, so your assistant can pull a batch of TikTok transcripts in one conversation. YouTube and Instagram work too.

A [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server that runs locally over stdio and calls the [TranscriptFetch API](https://transcriptfetch.com/tiktok-mcp-server?utm_source=pypi&utm_medium=mcp&utm_campaign=tiktok-transcript-mcp) with your key.

## Get an API key

1. Create a free account at [transcriptfetch.com](https://transcriptfetch.com/sign-up?utm_source=pypi&utm_medium=mcp&utm_campaign=tiktok-transcript-mcp). No card needed.
2. Open [Dashboard, then API keys](https://transcriptfetch.com/app/keys?utm_source=pypi&utm_medium=mcp&utm_campaign=tiktok-transcript-mcp) and create a key. It starts with `tf_live_`.
3. Put it in `TRANSCRIPTFETCH_API_KEY` in your client's configuration below.

Every new account gets 50 free credits. Failed, blocked and empty results are never charged.

## Run it

No install needed with [uv](https://docs.astral.sh/uv/):

```bash
TRANSCRIPTFETCH_API_KEY=tf_live_... uvx tiktok-transcript-mcp
```

Or install it with pip (Python 3.10+):

```bash
pip install tiktok-transcript-mcp
tiktok-transcript-mcp
```

## Client configuration

### Claude Desktop

Add this to `claude_desktop_config.json` (Settings, then Developer, then Edit Config):

```json
{
  "mcpServers": {
    "transcriptfetch": {
      "command": "uvx",
      "args": ["tiktok-transcript-mcp"],
      "env": { "TRANSCRIPTFETCH_API_KEY": "tf_live_..." }
    }
  }
}
```

### Claude Code

```bash
claude mcp add transcriptfetch --env TRANSCRIPTFETCH_API_KEY=tf_live_... -- uvx tiktok-transcript-mcp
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

## TikTok links it takes

A TikTok video URL (`https://www.tiktok.com/@user/video/...`), a `vm.tiktok.com` or `vt.tiktok.com` share link, or the whole text TikTok's share button copies. Many TikTok clips have no captions: those are transcribed from the audio automatically, and a clip with no speech is never charged.

## Examples

> Get the transcript of this TikTok and summarize it: https://www.tiktok.com/@user/video/...

> Get the transcripts of the five newest TikTok videos from @nasa and say what each one covers.

> Search TikTok for "sourdough starter" and pull the transcripts of the top 3 videos.

## Pricing

Pay per successful result: a caption transcript or a video list costs 1 credit, and AI transcription costs 1 credit per started 5 minutes of audio, charged only on delivery. Plans start at $5 a month for 1,000 credits; see [pricing](https://transcriptfetch.com/pricing?utm_source=pypi&utm_medium=mcp&utm_campaign=tiktok-transcript-mcp).

## Configuration

| Env var | Required | Default |
|---|---|---|
| `TRANSCRIPTFETCH_API_KEY` | yes | none |
| `TRANSCRIPTFETCH_BASE_URL` | no | `https://transcriptfetch.com` |

## Links

- [TikTok MCP server](https://transcriptfetch.com/tiktok-mcp-server?utm_source=pypi&utm_medium=mcp&utm_campaign=tiktok-transcript-mcp) on transcriptfetch.com
- [MCP docs](https://transcriptfetch.com/docs/mcp?utm_source=pypi&utm_medium=mcp&utm_campaign=tiktok-transcript-mcp) and [API docs](https://transcriptfetch.com/docs?utm_source=pypi&utm_medium=mcp&utm_campaign=tiktok-transcript-mcp)
- The same server for Node.js: [transcriptfetch-mcp on npm](https://www.npmjs.com/package/transcriptfetch-mcp)
- Python SDK: [transcriptfetch-sdk](https://pypi.org/project/transcriptfetch-sdk/)
- Source: [github.com/TranscriptFetch/transcript-mcp-python](https://github.com/TranscriptFetch/transcript-mcp-python)

## License

MIT
