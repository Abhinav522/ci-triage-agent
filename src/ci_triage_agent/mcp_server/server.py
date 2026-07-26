"""MCP server for CI failure triage.

Week 1: plumbing only. Each of the three MCP primitives is stubbed once so
the wiring can be verified in the Inspector before any real logic exists.
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ci-triage")


@mcp.tool()
def ping() -> str:
    """Health check. Returns pong to confirm the server is reachable."""
    return "pong"


@mcp.resource("taxonomy://failure-classes")
def failure_classes() -> str:
    """The v1 failure taxonomy: the classes the agent may assign.

    Reference data, not an action -- exposed as a resource so consulting it
    costs no tool call.
    """
    # TODO(step 3): replace with the real taxonomy loaded from disk.
    return "STUB: taxonomy not written yet. See evals/ for labelled examples."


@mcp.prompt()
def triage(pipeline_id: str) -> str:
    """Triage template a human invokes to start a diagnosis."""
    # TODO(step 4): expand once the tool surface is settled.
    return f"Diagnose the root cause of failed pipeline {pipeline_id}."


if __name__ == "__main__":
    mcp.run()