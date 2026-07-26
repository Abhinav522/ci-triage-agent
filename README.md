# ci-triage-agent

An MCP server exposing read-only GitLab CI tools, plus a Claude Agent SDK client
that diagnoses failed pipelines and returns a structured root-cause classification.

**Status: week 1 — skeleton.** Toolchain verified end to end; MCP server exposes a
single `ping` tool. No GitLab integration, agent client, or evals yet.

## The problem

A failed CI pipeline gives you a few thousand lines of log and no answer. Most of
the diagnostic work is mechanical: find the first real error, check what changed in
the commit, decide whether it's the code, a dependency, or the build environment.
That's a good fit for an agent — and a bad fit for one without guardrails, because
the failure modes (confident wrong diagnoses) are expensive.

## Design

**MCP primitives are chosen deliberately, not by default.**

| Primitive | Used for                                                   | Why                                                        |
| --------- | ---------------------------------------------------------- | ---------------------------------------------------------- |
| Tools     | Fetch pipeline metadata, tail job logs, read changed files | Model-controlled actions. All read-only.                   |
| Resource  | The failure taxonomy                                       | Reference data — consulting it shouldn't cost a tool call. |
| Prompt    | The triage template                                        | Human-invoked, not model-invoked.                          |

The agent client is read-only and capped at 15 turns. Output is a JSON object with
`class`, `evidence_line`, `suggested_fix`, and `confidence`. `evidence_line` must
quote an actual line from the log, which makes hallucinated diagnoses visible.

## Why only one failure family

v1 diagnoses **Java/Maven Docker build failures** only. That is a deliberate
constraint, not an unfinished feature.

The eval set is 15 hand-labelled real failures. Across one family with ~6 causes,
that's 2–3 examples per class and a score that means something. Across every kind
of CI failure, it's under one example per class and the number becomes noise. Scope
is what makes the metric real.

It also bounds label quality. I can reliably determine the true root cause of a
Maven build failure; I cannot reliably do that for a flaky integration test, where
the "true" cause is often contested. Ground truth quality is the ceiling on
everything downstream.

Out-of-scope input isn't an error case. The agent returns `class: "out_of_scope"`
with low confidence and a reason, and the eval set includes out-of-scope fixtures
to verify it abstains rather than guesses.

Widening is additive: a new family needs new taxonomy entries and new fixtures, no
architecture change.

## Evaluation

The eval suite runs in CI and gates every change to prompts, tool definitions, or
the taxonomy.

<!-- TODO: fill in once the harness runs. Do not publish a number before it's real. -->

- Fixtures: _pending_
- Classification accuracy: _pending_
- Out-of-scope abstention rate: _pending_
- Median tokens / cost per run: _pending_

## Guardrails

- Every tool is read-only. No writes, no MR creation, no pipeline reruns.
- Job logs are treated as untrusted input. Text inside a log that looks like an
  instruction is data, not a command.
- Fixtures are sanitised — no internal hostnames, repo names, paths, or ticket IDs.

## Getting started

```bash
uv sync
uv run mcp version    # 1.28.1
uv run mcp dev src/ci_triage_agent/mcp_server/server.py
```

The last command opens the MCP Inspector (needs `npx` on PATH). Call `ping` to
confirm the server is reachable.

## Roadmap

- [x] Repo skeleton, toolchain verified
- [ ] GitLab read-only tools + taxonomy resource
- [ ] Labelled fixture set and pytest eval harness
- [ ] Agent client, baseline score
- [ ] Eval gate in CI

---

Hosted on GitHub for visibility; the pipelines it reads are GitLab.
