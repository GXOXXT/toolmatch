"""Recommendation engine — matches goals to tools with reasoning."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from .registry import Tool, ToolRegistry


@dataclass
class Recommendation:
    """A tool recommendation with reasoning."""
    tool: Tool
    score: float
    reason: str
    alternatives: list[Tool] = None

    def __post_init__(self):
        if self.alternatives is None:
            self.alternatives = []


class ToolRecommender:
    """Recommends tools based on user goals."""

    # Goal-to-capability mappings for better matching
    GOAL_HINTS: ClassVar[dict[str, list[str]]] = {
        "video": ["video", "animation", "tts", "voice", "speech"],
        "animation": ["animation", "video", "motion", "webgl", "manim"],
        "youtube": ["video", "animation", "tts", "voice", "speech", "transcribe"],
        "short": ["video", "animation", "tts", "voice"],
        "explainer": ["video", "animation", "tts", "voice", "doc", "pdf"],
        "narration": ["tts", "voice", "speech", "tts-1"],
        "transcribe": ["stt", "transcribe", "whisper", "speech-to-text"],
        "subtitle": ["stt", "transcribe", "srt", "vtt", "caption"],
        "github": ["github", "git", "pr", "issue", "repo"],
        "maintain": ["maintainer", "oss", "release", "issue", "pr"],
        "mcp": ["mcp", "server", "plugin", "integration"],
        "skill": ["skill", "agent", "prompt", "workflow"],
        "pdf": ["pdf", "document", "extract", "read"],
        "docx": ["docx", "word", "document", "write"],
        "pptx": ["pptx", "powerpoint", "presentation", "slide"],
        "xlsx": ["xlsx", "spreadsheet", "excel", "data"],
        "security": ["security", "scan", "audit", "vulnerability"],
        "frontend": ["frontend", "design", "ui", "react", "css"],
        "fact-check": ["fact-check", "verify", "claim", "source"],
        "rewrite": ["avoid-ai", "rewrite", "edit", "polish"],
        "code": ["code", "execute", "python", "javascript", "compute"],
        "search": ["search", "web", "research", "fetch"],
        "file": ["file", "read", "write", "edit", "glob"],
    }

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def recommend(self, goal: str, top_k: int = 3) -> list[Recommendation]:
        """Generate ranked recommendations for a goal."""
        # Expand goal with hints
        expanded_query = self._expand_query(goal)

        # Search registry
        results = self.registry.search(expanded_query, top_k=top_k * 3)

        # Build recommendations with reasoning
        recommendations = []
        for tool, score in results:
            if score <= 0:
                continue
            reason = self._generate_reason(tool, goal)
            alternatives = self._find_alternatives(tool, goal)
            recommendations.append(Recommendation(
                tool=tool,
                score=score,
                reason=reason,
                alternatives=alternatives[:2],
            ))
            if len(recommendations) >= top_k:
                break

        return recommendations

    def _expand_query(self, goal: str) -> str:
        """Expand goal with related capability keywords."""
        goal_lower = goal.lower()
        extra_terms = []
        for keyword, capabilities in self.GOAL_HINTS.items():
            if keyword in goal_lower:
                extra_terms.extend(capabilities)
        return f"{goal} {' '.join(set(extra_terms))}"

    def _generate_reason(self, tool: Tool, goal: str) -> str:
        """Generate human-readable reason for recommendation."""
        reasons = []

        # Source-specific reasons
        if tool.source == "skill":
            reasons.append(f"Installed Claude skill ({tool.name})")
        elif tool.source == "mcp":
            reasons.append(f"MCP server: {tool.name}")
        elif tool.source == "builtin":
            reasons.append(f"Built-in capability: {tool.name}")

        # Capability match
        matched_caps = [c for c in tool.capabilities if c in goal.lower()]
        if matched_caps:
            reasons.append(f"Matches: {', '.join(matched_caps[:3])}")

        # Metadata tags
        tags = tool.metadata.get("tags", [])
        matched_tags = [t for t in tags if t in goal.lower()]
        if matched_tags:
            reasons.append(f"Tagged: {', '.join(matched_tags[:3])}")

        return "; ".join(reasons) if reasons else "General-purpose tool"

    def _find_alternatives(self, tool: Tool, goal: str) -> list[Tool]:
        """Find alternative tools for the same goal."""
        all_results = self.registry.search(goal, top_k=10)
        alternatives = []
        for t, score in all_results:
            if t.name != tool.name and score > 0:
                alternatives.append(t)
        return alternatives[:3]

    def explain_recommendation(self, rec: Recommendation, goal: str) -> str:
        """Generate detailed explanation for a recommendation."""
        lines = [
            f"🎯 **{rec.tool.name}** (score: {rec.score:.0%})",
            f"   Source: {rec.tool.source}",
            f"   Why: {rec.reason}",
            f"   Description: {rec.tool.description}",
        ]

        if rec.tool.capabilities:
            lines.append(f"   Capabilities: {', '.join(rec.tool.capabilities[:5])}")

        if rec.alternatives:
            lines.append("   Alternatives:")
            for alt in rec.alternatives:
                alt_score = alt.matches(goal)
                lines.append(f"     • {alt.name} ({alt.source}) — {alt_score:.0%}")

        return "\n".join(lines)
