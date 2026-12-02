"""Tool registry — discovers and catalogs available tools, skills, and plugins."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Tool:
    """A discoverable tool/skill/plugin."""
    name: str
    source: str  # "skill", "mcp", "plugin", "builtin", "custom"
    description: str
    capabilities: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    available: bool = True

    def matches(self, query: str) -> float:
        """Simple relevance score for a query (0-1)."""
        query_lower = query.lower()
        score = 0.0
        # Check name
        if any(word in self.name.lower() for word in query_lower.split()):
            score += 0.4
        # Check description
        if any(word in self.description.lower() for word in query_lower.split()):
            score += 0.3
        # Check capabilities
        for cap in self.capabilities:
            if any(word in cap.lower() for word in query_lower.split()):
                score += 0.2
                break
        # Check metadata tags
        for tag in self.metadata.get("tags", []):
            if any(word in tag.lower() for word in query_lower.split()):
                score += 0.1
                break
        return min(score, 1.0)


class ToolRegistry:
    """Discovers and manages available tools from multiple sources."""

    def __init__(self) -> None:
        self.tools: list[Tool] = []
        self._loaded = False

    def discover(self) -> list[Tool]:
        """Discover all available tools from all sources."""
        self.tools = []
        self._discover_claude_skills()
        self._discover_mcp_servers()
        self._discover_plugins()
        self._add_builtin_tools()
        self._loaded = True
        return self.tools

    def _discover_claude_skills(self) -> None:
        """Discover installed Claude skills from ~/.claude/skills and subdirectories."""
        skills_dir = Path.home() / ".claude" / "skills"
        if not skills_dir.exists():
            return

        # Check direct children and also nested skills directories
        search_dirs = [skills_dir]
        # Also check for nested skills (e.g., voicestudio/skills/)
        for subdir in skills_dir.iterdir():
            if subdir.is_dir():
                nested_skills = subdir / "skills"
                if nested_skills.exists():
                    search_dirs.append(nested_skills)

        for search_dir in search_dirs:
            for skill_dir in search_dir.iterdir():
                if not skill_dir.is_dir():
                    continue
                skill_md = skill_dir / "SKILL.md"
                if not skill_md.exists():
                    continue

                try:
                    content = skill_md.read_text(encoding="utf-8")
                    # Parse frontmatter
                    name = skill_dir.name
                    description = ""
                    if content.startswith("---"):
                        parts = content.split("---", 2)
                        if len(parts) >= 2:
                            import yaml
                            fm = yaml.safe_load(parts[1])
                            name = fm.get("name", name)
                            description = fm.get("description", "")
                    else:
                        description = content.split("\n")[0] if content else ""

                    self.tools.append(Tool(
                        name=name,
                        source="skill",
                        description=description or f"Claude skill: {name}",
                        capabilities=self._extract_capabilities(content),
                        metadata={"path": str(skill_dir), "type": "claude-skill"},
                    ))
                except Exception:  # noqa: BLE001, S110
                    # Skip malformed skills
                    pass

    def _discover_mcp_servers(self) -> None:
        """Discover MCP servers from claude_desktop_config.json."""
        config_paths = [
            Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",  # macOS
            Path.home() / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json",  # Windows
            Path.home() / ".config" / "Claude" / "claude_desktop_config.json",  # Linux
        ]

        for config_path in config_paths:
            if not config_path.exists():
                continue
            try:
                config = json.loads(config_path.read_text())
                mcp_servers = config.get("mcpServers", {})
                for name, server_config in mcp_servers.items():
                    self.tools.append(Tool(
                        name=name,
                        source="mcp",
                        description=server_config.get("description", f"MCP server: {name}"),
                        capabilities=list(server_config.get("tools", [])),
                        metadata={"config": server_config, "type": "mcp-server"},
                    ))
            except Exception:  # noqa: BLE001, S110
                pass

    def _discover_plugins(self) -> None:
        """Discover installed plugins (placeholder - would need plugin API)."""
        # This would connect to the plugin system when available
        return

    def _add_builtin_tools(self) -> None:
        """Add built-in tools that are always available."""
        builtins = [
            Tool(
                name="web-search",
                source="builtin",
                description="Search the web for current information",
                capabilities=["search", "research", "fact-check"],
                metadata={"tags": ["web", "search", "research"]},
            ),
            Tool(
                name="web-fetch",
                source="builtin",
                description="Fetch and read web page content",
                capabilities=["fetch", "scrape", "read"],
                metadata={"tags": ["web", "fetch", "scrape"]},
            ),
            Tool(
                name="bash",
                source="builtin",
                description="Run shell commands",
                capabilities=["execute", "script", "automation"],
                metadata={"tags": ["shell", "command", "automation"]},
            ),
            Tool(
                name="file-ops",
                source="builtin",
                description="Read, write, edit files",
                capabilities=["read", "write", "edit", "glob", "grep"],
                metadata={"tags": ["file", "filesystem", "edit"]},
            ),
            Tool(
                name="code-execution",
                source="builtin",
                description="Execute Python/JavaScript code",
                capabilities=["python", "javascript", "compute"],
                metadata={"tags": ["code", "compute", "script"]},
            ),
            Tool(
                name="github",
                source="builtin",
                description="GitHub operations via MCP",
                capabilities=["repos", "issues", "prs", "actions"],
                metadata={"tags": ["git", "github", "ci"]},
            ),
        ]
        self.tools.extend(builtins)

    def _extract_capabilities(self, content: str) -> list[str]:
        """Extract capability keywords from skill content."""
        # Simple keyword extraction from skill description
        keywords = [
            "video", "animation", "tts", "stt", "voice", "speech", "transcribe",
            "github", "git", "pr", "issue", "release", "maintainer", "oss",
            "mcp", "server", "plugin", "skill", "agent", "sdk",
            "pdf", "docx", "pptx", "xlsx", "spreadsheet", "document",
            "security", "scan", "audit", "vulnerability",
            "frontend", "design", "ui", "react", "css",
            "fact-check", "verify", "avoid-ai", "rewrite",
            "code", "execute", "python", "javascript", "compute",
            "search", "web", "research", "fetch",
            "file", "read", "write", "edit", "glob",
        ]
        found = []
        content_lower = content.lower()
        for kw in keywords:
            if kw in content_lower:
                found.append(kw)
        return found

    def search(self, query: str, top_k: int = 5) -> list[tuple[Tool, float]]:
        """Search tools by relevance to query."""
        if not self._loaded:
            self.discover()

        scored = [(tool, tool.matches(query)) for tool in self.tools if tool.available]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def get_by_name(self, name: str) -> Tool | None:
        """Get a tool by exact name."""
        for tool in self.tools:
            if tool.name == name:
                return tool
        return None

    def list_by_source(self, source: str) -> list[Tool]:
        """List all tools from a specific source."""
        return [t for t in self.tools if t.source == source]
