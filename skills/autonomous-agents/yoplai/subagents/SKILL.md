---
name: subagents
description: Use the `yoplai subagents` CLI to delegate work to a Codex, Claude Code or Pi run through a Yoplai gateway, and to monitor, resume, interrupt, archive or delete those runs. Use when an agent must hand off scoped work (code, reviews, research), check on running subagents, read their results, or have a run report back to the current conversation.
---

# Yoplai subagents

`yoplai subagents ...` talks to the HTTP API of a running Yoplai gateway. Each run is a CLI process (Codex, Claude Code or Pi) started by the gateway in a working directory you choose, with an id like `sar_...`.

## Finding the CLI and the gateway

- Installed: `yoplai` on PATH. Check with `command -v yoplai`.
- Repo checkout or worktree: `pnpm yoplai subagents ...` (built `dist`) or `pnpm yoplai:dev subagents ...` (from source), run at the repo root.
- Gateway URL: `YOPLAI_API_URL` wins. Otherwise the CLI reads the gateway host and port from the config in `$YOPLAI_HOME` (default port 4000). Agent shells inherit `YOPLAI_HOME`, so from inside an agent the CLI reaches the gateway that runs the agent.
- `[config] ... is deprecated` lines on stderr are config warnings, not errors.

## Core rules

- `--cwd` must be an existing **absolute** path. Use absolute paths inside the prompt too: a relative path resolves against the gateway's directory, not yours.
- Give each run a clear `--label`.
- Prefer a profile (`--profile <name>`) over raw `--cli`/`--model` so model and effort stay in config. List them with `yoplai subagents profiles`.
- Use `--json` when a script parses the output.
- Never resume a run that is still active: wait, or interrupt first.
- To stop work you may want to inspect later, use `interrupt`, not `delete`.
- Code work goes in its own git worktree, not in a checkout someone else uses.

## Start

From a profile:

```sh
yoplai subagents start \
  --profile worker \
  --cwd /abs/path/to/worktree \
  --label fix-billing-tests \
  --prompt "Read /abs/path/BRIEF.md and do what it says."
```

Direct, with model controls (`--cli` is `codex`, `claude` or `pi`):

```sh
yoplai subagents start \
  --cli codex \
  --model <model-id> \
  --reasoning-effort medium \
  --cwd /abs/path/to/repo \
  --label review-pr-123 \
  --prompt "Review the diff against main. Do not modify files."
```

For long tasks, write the brief to a file and point the prompt at it. Ask the run to write its report to a file as well (see "Reading results").

## Report-back (Durable conversations)

- `--report-back`: when the run ends, the gateway wakes the conversation that started it (Durable Main or a private thread) with the result. No polling needed.
- `--report-to main` or `--report-to thread:<id>`: send the report to Main or to a private thread you own (implies `--report-back`).
- `--report-instruction "<text>"`: what the receiving agent should do with the report.
- This works only from an agent turn in a Durable conversation: the CLI reads `YOPLAI_CONVERSATION_AGENT_ID`, `YOPLAI_CONVERSATION_OWNER_ID` and `YOPLAI_CONVERSATION_REF` from the agent's shell. Elsewhere it fails with "report-back requires Durable Main or a private thread".
- `resume` keeps the run's report-back. When resumed from another conversation, the report goes to that conversation.

## Parent scopes

`--parent <type>:<id>` tags a run so a UI or a list can filter it, for example `projects:<projectId>`. Filter with `yoplai subagents list --parent <type>:<id>`. To get results back into a conversation, use report-back rather than a parent.

## Monitor

```sh
yoplai subagents list --status running
yoplai subagents list --include-archived --json
yoplai subagents status <runId>          # add --json for scripts
yoplai subagents logs <runId> --since 0  # raw event stream, byte cursor
```

Statuses: `starting | running | done | error | interrupted`.

## Reading results

- Check `status` first. In `status --json`, `latestOutput` is the tail of the final message and is truncated (about 500 characters). If it ends mid-sentence, the full text is in `logs`.
- `logs` is a large JSON event stream (hundreds of KB for a long run). Parse it; do not dump it into context.
- Most reliable: have the brief name a report file (for example `/abs/path/REPORT.md`) and read that file when the run is done.
- `done` means the process ended, not that the task succeeded. Read the report and check the work (diff, tests) before you trust it.

## Manage

```sh
yoplai subagents resume <runId> --prompt "Continue with the remaining failures"
yoplai subagents interrupt <runId>   # stop, keep the record
yoplai subagents archive <runId>     # hide from normal lists
yoplai subagents unarchive <runId>
yoplai subagents delete <runId>      # remove the run and its directory
```

## Delegation pattern

1. Pick an absolute `--cwd` (a fresh worktree for code) and write the brief, naming a report file.
2. Start with a profile, a label and `--report-back` when you are in a Durable conversation.
3. Note the run id. Without report-back, poll `status --json` in a loop with a sleep.
4. When it ends, read the report file, then check the work yourself.
5. Follow up with `resume` on the same run, so the CLI keeps its context.

```sh
RUN_ID=$(yoplai subagents start --profile worker --cwd "$WT" --label task-a \
  --prompt "Read $WT/BRIEF.md and do what it says." --json | jq -r '.id')
until yoplai subagents status "$RUN_ID" --json | jq -e '.status | test("done|error|interrupted")' >/dev/null; do sleep 20; done
cat "$WT/REPORT.md"
```
