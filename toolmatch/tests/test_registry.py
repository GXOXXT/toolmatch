"""Tests for toolmatch registry."""

from __future__ import annotations

from toolmatch.registry import Tool, ToolRegistry


def test_tool_matches() -> None:
    tool = Tool(
        name="test-tool",
        source="skill",
        description="A test tool for video",
        capabilities=["video", "animation"],
        metadata={"tags": ["video", "youtube"]},
    )
    assert tool.matches("video") > 0
    assert tool.matches("animation") > 0
    assert tool.matches("youtube") > 0
    assert tool.matches("unrelated") == 0


def test_registry_discovers_builtins() -> None:
    registry = ToolRegistry()
    tools = registry.discover()
    builtins = [t for t in tools if t.source == "builtin"]
    assert len(builtins) >= 6  # web-search, web-fetch, bash, file-ops, code-execution, github
    names = {t.name for t in builtins}
    assert "web-search" in names
    assert "bash" in names


def test_registry_search() -> None:
    registry = ToolRegistry()
    registry.discover()
    results = registry.search("video narration", top_k=3)
    assert len(results) > 0
    # Should have at least some results
    tool_names = [t.name for t, _ in results]
    # At minimum should have builtins
    sources = {t.source for t, _ in results}
    assert "builtin" in sources or "skill" in sources
