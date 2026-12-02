# toolmatch 🎯

> **AI-powered tool selection agent** — Matches your goals to the best available tools, skills, and plugins.

```
You: "I want to make a YouTube Short with narration"
toolmatch: 🎯 Found 3 tools for you:
  1. voicestudio-omnivoice (skill) — Local TTS/STT with cloned voices
  2. vibe-creating-skill (skill) — AI video-prompt skill for text-to-video
  3. web-fetch (builtin) — Fetch reference content
```

## Features

- 🔍 **Auto-discovers** tools from multiple sources:
  - Claude skills (`~/.claude/skills/`)
  - MCP servers (from `claude_desktop_config.json`)
  - Built-in capabilities (web search, file ops, code execution, GitHub)
- 🎯 **Smart matching** — expands your goal with related capabilities
- 📊 **Ranked recommendations** with reasoning and alternatives
- 🖥️ **Beautiful CLI** with Rich formatting
- 🔌 **Extensible** — add new tool sources easily

## Installation

```bash
# Clone and install
git clone https://github.com/yourusername/toolmatch.git
cd toolmatch
pip install -e .[dev]  # or: pipx install .
```

## Quick Start

```bash
# Discover what tools you have
toolmatch discover

# Find tools for a goal
toolmatch match "make a youtube animation with narration"

# List all tools
toolmatch list

# Get details on a specific tool
toolmatch info voicestudio-omnivoice
```

## Example Output

```
$ toolmatch match "transcribe my meeting audio to subtitles"

🎯 Goal: transcribe my meeting audio to subtitles

┌─────────────────────────────────────────────────────────────┐
│ 1. voicestudio-omnivoice (skill) — 85% match                │
│    Local TTS/STT via VoiceStudio — free, offline, no API    │
│    Why: Installed Claude skill (voicestudio-omnivoice);     │
│         Matches: stt, transcribe, srt, vtt;                 │
│         Tagged: speech, transcription                       │
│    Capabilities: tts, stt, voice, speech, transcribe        │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ 2. web-fetch (builtin) — 15% match                          │
│    Fetch and read web page content                          │
│    Why: Built-in capability: web-fetch                      │
│    Capabilities: fetch, scrape, read                        │
└─────────────────────────────────────────────────────────────┘

Quick Comparison
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Rank ┃ Tool              ┃ Source  ┃ Match   ┃ Key Capabilities           ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 1    │ voicestudio-...   │ skill   │ 85%     │ tts, stt, voice, speech... │
│ 2    │ web-fetch         │ builtin │ 15%     │ fetch, scrape, read        │
└──────┴───────────────────┴─────────┴─────────┴────────────────────────────┘
```

## Commands

| Command | Description |
|---------|-------------|
| `toolmatch match "your goal"` | Find best tools for a goal |
| `toolmatch list` | List all discovered tools |
| `toolmatch list --source skill` | Filter by source |
| `toolmatch info <tool-name>` | Show detailed tool info |
| `toolmatch discover` | Re-scan for tools |

## Adding More Tools

Toolmatch automatically discovers:

1. **Claude Skills** — Install skills to `~/.claude/skills/` (they appear instantly)
2. **MCP Servers** — Configure in `claude_desktop_config.json`
3. **Built-ins** — Always available (web search, files, code, GitHub)

## Development

```bash
# Install dev dependencies
pip install -e .[dev]

# Run tests
pytest

# Lint
ruff check src/

# Type check (if using mypy)
mypy src/
```

## Project Structure

```
toolmatch/
├── src/toolmatch/
│   ├── __init__.py
│   ├── main.py           # Entry point
│   ├── cli.py            # Typer CLI commands
│   ├── registry.py       # Tool discovery & registry
│   └── recommender.py    # Recommendation engine
├── tests/
├── pyproject.toml
├── README.md
├── LICENSE
└── .gitignore
```

## License

MIT — free for personal and commercial use.

## Contributing

PRs welcome! Areas for contribution:
- New tool sources (VS Code extensions, npm packages, etc.)
- Better matching algorithms
- Web UI / TUI interface
- Export formats (JSON, Markdown)
