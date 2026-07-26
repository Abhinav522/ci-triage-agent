# ci-triage-agent

## What this is

An MCP server exposing read-only GitLab CI tools, plus a Claude Agent SDK
client that uses them to diagnose failed pipelines and return a structured
root-cause classification.

## Status

Skeleton only. MCP server has a single `ping` tool proving the toolchain
works. No GitLab integration, no agent client, no evals yet.
Keep this section current — it is how you know what already exists.

## Scope boundary — do not widen without being asked

v1 diagnoses ONE failure family: Java/Maven Docker build failures.
Out of scope: flaky tests, infra flakes, deploy failures, lint/style.
Out-of-scope input is not an error. The agent must return
`class: "out_of_scope"` with low confidence and a one-line reason.
If a change would generalise beyond that family, stop and ask.

## Architecture

- MCP primitives are chosen deliberately, not by default:
  - TOOLS: model-controlled actions (fetch a log, read a file). Read-only.
  - RESOURCE: the failure taxonomy. It is reference data, so it must not
    cost a tool call to consult.
  - PROMPT: the triage template exposed to the human operator.
- Agent client is read-only, capped at 15 turns.
- Output contract (JSON): `class`, `evidence_line`, `suggested_fix`,
  `confidence`. `evidence_line` must quote an actual line from the log.

## Layout

- `src/ci_triage_agent/mcp_server/` — MCP server, read-only tools
- `src/ci_triage_agent/agent/` — Agent SDK client
- `evals/` — labelled fixtures + pytest runner

## Commands

- `uv sync` — install
- `uv run pytest` — unit tests
- `uv run pytest evals/` — eval suite
- `uv run mcp dev src/ci_triage_agent/mcp_server/server.py` — Inspector

## Conventions

- Python >=3.12, managed with uv. Never use pip or a manual venv here.
- `mcp` is pinned to ==1.28.1 and uses the v1 FastMCP API
  (`from mcp.server.fastmcp import FastMCP`). Do NOT upgrade to the v2
  API (`MCPServer`) — the surfaces are incompatible.
- Tool docstrings and parameter names are prompt, not documentation.
  The model reads them to decide what to call. Write them for that reader.
- Type-hint every tool parameter; FastMCP generates the schema from them.
- Log to stderr, never stdout. Stdout is the stdio transport channel and
  printing to it corrupts the protocol.
- Tools return truncated, bounded output. Never return a whole job log.

## Hard rules

- No tool may mutate anything. No writes, no MR creation, no pipeline
  reruns, no deletes in v1.
- NEVER edit files under `evals/fixtures/` or their labels to make a test
  pass. Fixtures are ground truth. Failing evals mean the agent or the
  prompt is wrong, not the data.
- No real logs from work systems. Every fixture is sanitised: no internal
  hostnames, repo names, file paths, ticket IDs, or usernames.
- Prompts and tool descriptions live in version control and change through
  a normal diff. Never hardcode a prompt inline in application logic.
