---
name: agy
description: Delegate coding work to the Google Antigravity CLI (`agy`) from any agent or harness — one-shot print-mode `-p` runs, structured JSON/NDJSON pipelines, multi-turn tmux TUI sessions, PR reviews, and parallel worktree workers. Use when asked to hand a feature, refactor, bug fix, or code review to Antigravity CLI, or when you need an autonomous coding subprocess that can read, edit, run sandboxed commands, and manage git.
---

# Antigravity CLI (`agy`) — Orchestration Guide

Delegate coding tasks to [Google Antigravity CLI](https://antigravity.google/docs/cli/reference) (`agy`), Google's autonomous coding agent CLI. `agy` reads and edits files, runs terminal commands inside an OS-level sandbox, spawns subagents, connects to MCP servers, and manages git workflows.

This guide is harness-agnostic: everything is expressed as shell commands you run with whatever command-execution tool you have.

## Harness mapping

| Need | Generic form | Typical mappings |
|------|--------------|------------------|
| Run in a directory | `cd <dir> && <cmd>` | shell/exec tool with `cwd`/`workdir` |
| One-shot headless run | plain `agy -p ...`, no PTY needed | any exec tool |
| Long background run | background flag, `nohup ... > /tmp/agy.log 2>&1 &`, or tmux | `background=true`, `run_in_background` |
| Drive interactive TUI | tmux `send-keys` / `capture-pane` | PTY-capable exec, or tmux |
| Poll / read output | process log, `tmux capture-pane`, or `tail` a log | `process(action="log")` |
| Stop it | kill process or `tmux kill-session` | `process(action="kill")` |

**tmux is the portable fallback** for interactive TUI sessions. Print mode (`-p`) needs no PTY.

## Prerequisites & readiness

- **Install (standalone binary, no Node.js required):**
  - Shell script: `curl -fsSL https://antigravity.google/cli/install.sh | bash` (default binary: `~/.local/bin/agy`)
  - Homebrew: `brew install --cask antigravity-cli`
- **Auth:**
  - Interactive browser OAuth: `agy login`
  - Headless/SSH (paste code): `agy login --no-browser`
  - Check auth without starting a turn: `agy login --status` (exits `0` if signed in, `1` otherwise)
- **Readiness checks:**
  ```bash
  which -a agy
  agy --version
  agy login --status
  agy models
  agy usage --json
  ```
- **Update:** `agy update` (or `brew upgrade --cask antigravity-cli` if installed via Homebrew).

Credentials, settings, and state live under `~/.gemini/antigravity-cli/`. If a harness rewrites `HOME` or blocks `~/.gemini/antigravity-cli/`, `agy` fails at startup (e.g., `open .../installation_id: operation not permitted`). Verify `HOME` and read/write access to `~/.gemini/antigravity-cli/` before debugging the task.

## Two orchestration modes

### Mode 1: Print mode (`-p` / `--print`) — PREFERRED for most tasks

Runs a single prompt non-interactively, writes the model response to `stdout` (diagnostics/notices go to `stderr`), and exits. No PTY needed.

```bash
cd /path/to/repo && agy -p \
  'Add error handling to all API calls in src/. Run tests and report changed files and results.' \
  --mode auto --sandbox --print-timeout 10m
```

**When to use print mode:**
- One-shot coding tasks (bug fix, feature, refactor, review)
- CI/CD automation and shell scripting
- Machine-readable JSON / streaming NDJSON / `--json-schema` extraction
- Piped stdin analysis (`git diff | agy -p "..."`)
- Parallel workers (one process per worktree)

Use `agy -p` (or `--print` / `--prompt`) — there is no `agy exec` or `agy run` subcommand.

### Mode 2: Interactive TUI via tmux — Multi-turn sessions

Full conversational TUI for iterative follow-ups, slash commands (`/plan`, `/compact`, `/rewind`, `/swarm`), and real-time supervision. **Requires a PTY; tmux is the reliable way to provide one.**

```bash
tmux new-session -d -s agy-work -x 140 -y 40
tmux send-keys -t agy-work 'cd /path/to/repo && agy --mode auto --sandbox' Enter

# Wait for startup, inspect pane, then send task
sleep 4 && tmux capture-pane -t agy-work -p -S -40
tmux send-keys -t agy-work 'Refactor the auth module to use JWT tokens' Enter

# Monitor progress
sleep 20 && tmux capture-pane -t agy-work -p -S -60

# Follow-up turn
tmux send-keys -t agy-work 'Now add unit tests and run the test suite' Enter

# Clean exit
tmux send-keys -t agy-work '/exit' Enter
tmux kill-session -t agy-work
```

Start interactively with an initial prompt already queued using `-i` (`--prompt-interactive`):

```bash
tmux send-keys -t agy-work \
  'cd /path/to/repo && agy --mode auto --sandbox -i "Refactor auth to JWT"' Enter
```

## Print mode deep dive

### Structured JSON output

```bash
cd /path/to/repo && agy -p 'Analyze auth.py for security issues' \
  --output-format json --print-timeout 5m > /tmp/agy-out.json

jq -r '.conversation_id' /tmp/agy-out.json
jq -r '.status' /tmp/agy-out.json
jq -r '.response' /tmp/agy-out.json
jq '.usage, .duration_seconds, .num_turns' /tmp/agy-out.json
```

JSON envelope fields:
- `conversation_id` — session UUID for `-r` / `--conversation` resumption
- `status` — terminal status (e.g., `"SUCCESS"`)
- `response` — final text answer
- `error` — present on failure
- `duration_seconds`, `num_turns` — runtime and turn count
- `structured_output`, `json_schema` — present when `--json-schema` is passed
- `usage` — `{input_tokens, output_tokens, thinking_tokens, cache_read_tokens, total_tokens}`

### Streaming NDJSON output

Monitor long-running headless tasks live:

```bash
cd /path/to/repo && agy -p 'Implement X and run tests' \
  --mode auto --sandbox --output-format stream-json \
  > /tmp/agy-events.jsonl 2> /tmp/agy-stderr.log

# Extract final result event usage
jq 'select(.event == "result") | .result.usage' /tmp/agy-events.jsonl
```

### Bidirectional NDJSON streaming

Feed multiple sequential turns into one long-lived process (avoids startup overhead per prompt). `--input-format stream-json` **requires** `--output-format stream-json`:

```bash
agy -p --input-format stream-json --output-format stream-json --mode auto --sandbox
```

### Enforced structured output (`--json-schema`)

Pass an inline JSON Schema string or a path to a `.json` schema file (in `stream-json` mode, enforced on the final result):

```bash
cd /path/to/repo && agy -p 'List all exported functions in src/' \
  --output-format json \
  --json-schema '{"type":"object","properties":{"functions":{"type":"array","items":{"type":"string"}}},"required":["functions"]}' \
  | jq '.structured_output'
```

### Piped stdin context

```bash
git diff main...HEAD | agy -p 'Review this diff for bugs, regressions, and security issues'
cat error.log        | agy -p 'Identify the root cause of this stack trace'
```

### Session continuation

```bash
# Capture conversation ID from a JSON run
CID=$(cd /path/to/repo && agy -p 'Start refactoring the DB layer' \
  --mode auto --sandbox --output-format json | jq -r '.conversation_id')

# Resume specific conversation
cd /path/to/repo && agy -p 'Add connection pooling and tests' \
  -r "$CID" --mode auto --sandbox

# Resume most recent conversation
cd /path/to/repo && agy -p 'Summarize what you changed' -c
```

## Execution modes, permissions & sandbox

Choose the narrowest permission posture that lets headless automation finish without stalling:

| Mode / Flag | Behavior | Best for |
|-------------|----------|----------|
| `--mode auto --sandbox` | Auto-approves safe workspace edits; runs terminal commands inside OS sandbox; prompts only on risky/unsandboxed ops | Default for unattended coding workers |
| `--mode accept-edits` | Auto-approves workspace file edits; prompts for shell commands | Supervised interactive coding |
| `--mode plan` | Plans step-by-step before modifying files | Read-only analysis / architecture design |
| `--sandbox` | Enables OS-level terminal sandbox (Seatbelt on macOS, namespaces on Linux, AppContainer on Windows): workspace + temp writes only, no network, blocks `~/.ssh` / host secrets | Always pair with autonomous runs |
| `--dangerously-skip-permissions` | Auto-approves all tool permission prompts without asking (explicit deny rules still apply) | Isolated throwaway worktrees / CI containers only |

Pass one-off session settings without touching `~/.gemini/antigravity-cli/settings.json`:

```bash
agy -p 'Audit this repo' --settings '{"enableTerminalSandbox":true,"toolPermission":"proceed-in-sandbox"}'
```

Disable slash-command and skill expansion in print mode when piping untrusted or literal text that starts with `/`:

```bash
agy -p "$RAW_INPUT" --disable-slash-commands
```

## Models & reasoning effort

List available models for your current account before pinning one:

```bash
agy models
```

Pick model and `--effort` (`none|low|medium|high|xhigh|max`) by task role:

| Role | Suggested tier | Effort | When |
|------|----------------|--------|------|
| Fast worker / small edits | Gemini 4 Hydrogen (or fast model) | `low`–`medium` | Mechanical edits, tests, quick triage |
| Standard coding / review | Gemini 4 Neon / Carbon | `medium`–`high` | Features, refactors, PR reviews |
| Hybrid plan + execute | Orchestrator | default | Large multi-file implementations |
| Hard diagnosis / architecture | Gemini 4 Neon / Carbon | `xhigh`–`max` | Root-cause analysis, design tradeoffs |

```bash
cd /path/to/repo && agy -p 'Diagnose this race condition' \
  --model "Gemini 4 Neon (High)" --effort xhigh --print-timeout 10m
```

## Shared server vs embedded server

By default, `agy` attaches to or starts a shared local CLI server so conversations and Agent View state persist across terminal invocations and startup is fast.

```bash
agy server status                 # Check running server, skew, and active turns
agy server start                  # Start shared server in background
agy server restart --wait         # Restart cleanly once active turns finish
agy server stop                   # Stop shared server
```

- Pass `--server` to **require** attaching to an already-running shared server (fails fast if none is running).
- Pass `--no-server` to run with an **embedded** language server instead — useful in CI or completely isolated workers.

## Complete CLI flags reference

### Session & workspace
| Flag | Effect |
|------|--------|
| `-p, --print, --prompt` | Non-interactive one-shot mode; print response and exit |
| `-i, --prompt-interactive` | Run an initial prompt interactively and stay in TUI |
| `-c, --continue` | Continue the most recent conversation |
| `-r, --conversation, --resume <id>` | Resume a previous conversation by ID |
| `--add-dir <path>` | Add an extra directory to the workspace (repeatable) |
| `--project <id-or-name>` | Project ID or name for the session |
| `--new-project` | Create a new project for the session |
| `--remote-agent` | Run conversations using remote agents (`--project` targets remote project) |
| `--remote-control` | Start a remote-control connection on launch |
| `--hub` / `--hub-port <port>` | Serve Web UI locally instead of TUI (`0` = port `4400`) |
| `--log-file <path>` | Override CLI log file path |

### Model, agent & effort
| Flag | Effect |
|------|--------|
| `--model <name>` | Model for the current session (`agy models` to list) |
| `--effort <level>` | Reasoning effort: `none`, `low`, `medium`, `high`, `xhigh`, `max` |
| `--agent <name>` | Agent for the current session (`agy agents` to list) |

### Permissions, sandbox & config
| Flag | Effect |
|------|--------|
| `--mode <mode>` | Agent execution mode: `accept-edits`, `auto`, `plan` |
| `--sandbox` | Enable OS-level terminal sandbox |
| `--dangerously-skip-permissions` | Auto-approve all tool permission requests (isolated envs only) |
| `--settings <json-or-path>` | Session-only `settings.json` overrides (never saved to disk) |
| `--disable-slash-commands` | Disable slash command and skill expansion in print mode |

### Input, output & timeout
| Flag | Effect |
|------|--------|
| `--output-format <fmt>` | `text` (default), `json`, `stream-json` |
| `--input-format <fmt>` | `text` (default), `stream-json` (requires `--output-format stream-json`) |
| `--json-schema <schema-or-path>` | Enforce JSON schema on output (final result in `stream-json`) |
| `--print-timeout <duration>` | Time limit for print mode, e.g. `5m`, `300s` (`0s` = wait until done) |

### Server lifecycle
| Flag | Effect |
|------|--------|
| `--server` | Attach to a running shared CLI server (fail if none running) |
| `--no-server` | Use an embedded language server instead of the shared server |

## Subcommands

| Subcommand | Purpose |
|------------|---------|
| `agy` / `agy -i "prompt"` | Interactive TUI (optional initial prompt) |
| `agy -p "prompt"` | Non-interactive print mode |
| `agy login [--no-browser\|--status]` | Authenticate or check login status |
| `agy logout` | Sign out and clear saved credentials |
| `agy models` | List available models |
| `agy agent` / `agy agents` | List available agents |
| `agy usage [--json]` | Show account quota usage (`--output-format text\|json\|stream-json`) |
| `agy conversations list\|clean\|compact` | Inspect, prune, or shrink saved conversations |
| `agy server start\|status\|stop\|restart\|run` | Manage shared local CLI server |
| `agy mcp add\|remove\|list\|enable\|disable` | Manage MCP servers |
| `agy plugin` / `agy plugins` | Install, import (`gemini`/`claude`), list, enable, disable, validate plugins |
| `agy acp [flags]` | Start Agent Client Protocol (ACP) stdio JSON-RPC server |
| `agy agentview [search] [--needs-you]` | Open Agent View across conversations |
| `agy remote-control start\|status\|stop\|pair\|unpair` | Manage web/mobile Remote Control daemon |
| `agy mic-serve [--addr 127.0.0.1:4713]` | Serve local microphone to a remote CLI |
| `agy changelog` | Show CLI release notes |
| `agy install [--dir ...]` | Configure PATH and shell settings |
| `agy update` | Self-update CLI |

## Interactive TUI essentials

### Useful slash commands
| Command | Purpose |
|---------|---------|
| `/help` | List all slash commands |
| `/model` | Switch model mid-session |
| `/effort` | Adjust reasoning effort |
| `/plan` | Enter plan mode before mutating code |
| `/compact` | Compress conversation context |
| `/clear` | Clear current conversation |
| `/rewind` / `/undo` | Roll back conversation and file changes |
| `/fork` | Branch conversation lineage |
| `/resume` | Open past conversation picker |
| `/config` / `/settings` | Open visual settings overlay |
| `/permissions` | Review/edit tool permissions |
| `/usage` | Show quota and rate-limit status |
| `/swarm` / `/boost` | Multi-agent swarm / deep reasoning workflows |
| `/exit` / `/quit` | Exit TUI |

### Keybindings & input prefixes
| Key / Prefix | Action |
|--------------|--------|
| `?` (on empty prompt) | Show full keybinding help |
| `Shift+Tab` | Cycle execution modes |
| `Esc Esc` | Clear prompt / open rewind or transcript view |
| `Ctrl+D Ctrl+D` | Exit session |
| `@` | File path autocomplete |
| `!` | Execute shell command directly |
| `/` | Slash commands |

## Settings, rules, hooks & MCP

- **Settings:** `~/.gemini/antigravity-cli/settings.json` (key fields: `agentMode`, `model`, `effort`, `enableTerminalSandbox`, `toolPermission`, `permissions.{allow,ask,deny}`). Override ephemerally with `--settings`.
- **Project rules:** `AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md` — discovered walking from CWD up to repo root (global rules in `~/.gemini/config/`). Run `agy` from a neutral temp dir (`mktemp -d`) when you want to avoid loading a repo's rules.
- **Skills:** `.agents/skills/<name>/SKILL.md` (project) or `~/.gemini/config/skills/` (global).
- **Hooks:** `.agents/hooks.json` (`SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop`). Command hooks receive camelCase JSON on stdin and return strict protojson on stdout; to block in `PreToolUse`, exit `0` with `{"decision":"deny","reason":"..."}`.
- **MCP:** Stored in `~/.gemini/config/mcp_config.json`. Manage via CLI:
  ```bash
  agy mcp list
  agy mcp add fs npx -y @modelcontextprotocol/server-filesystem /work
  agy mcp add --header "Authorization: Bearer $TOKEN" api https://example.com/mcp
  agy mcp add --env GITHUB_TOKEN="$GITHUB_TOKEN" gh -- docker run -i ghcr.io/github/mcp
  ```
  **Important:** Flags (`--env`, `--header`, `--type`) MUST come **before** `<name>`; flags placed after `<name>` are rejected. Use `--` before args starting with `-`.
- **ACP integration (IDEs / SDKs):**
  ```bash
  agy acp --sandbox --process-per-session
  ```

## Common workflows

### PR review (quick piped diff)
```bash
cd /path/to/repo && git diff main...HEAD | \
  agy -p 'Review this diff for bugs, security risks, race conditions, and missing tests. Cite file paths and lines.' \
  --mode plan --output-format json --print-timeout 5m | jq -r '.response'
```

### PR review (isolated clone)
```bash
REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git "$REVIEW" \
  && cd "$REVIEW" && gh pr checkout 42 \
  && agy -p 'Review this PR vs origin/main. Do not edit files. Report concrete findings with file:line references.' \
       --mode plan --sandbox --print-timeout 8m
```

### Parallel workers in git worktrees

Give every concurrent writer its own git worktree, branch, and log file — never share a cwd/git index:

```bash
cd /path/to/repo
git worktree add "$HOME/.worktrees/agy-a" -b fix/issue-a HEAD
git worktree add "$HOME/.worktrees/agy-b" -b fix/issue-b HEAD
mkdir -p /tmp/agy-logs

(cd "$HOME/.worktrees/agy-a" && agy -p 'Fix issue A. Run targeted tests. Report changed files and test output.' \
  --mode auto --sandbox --output-format json --print-timeout 15m \
  > /tmp/agy-logs/a.json 2> /tmp/agy-logs/a.stderr) &

(cd "$HOME/.worktrees/agy-b" && agy -p 'Fix issue B. Run targeted tests. Report changed files and test output.' \
  --mode auto --sandbox --output-format json --print-timeout 15m \
  > /tmp/agy-logs/b.json 2> /tmp/agy-logs/b.stderr) &

wait
```

Verify each lane before merging:

```bash
jq -r '.status, .error // empty' /tmp/agy-logs/a.json
git -C "$HOME/.worktrees/agy-a" status --short
git -C "$HOME/.worktrees/agy-a" diff --stat
git -C "$HOME/.worktrees/agy-a" diff --check
# Run the repo's actual targeted test suite in each worktree before integrating.
```

### Conversation storage hygiene
```bash
agy conversations list --limit 20 --sort size
agy conversations compact --dry-run
agy conversations clean --older-than 30d --keep-recent 20 --dry-run
```

## Pitfalls & gotchas

1. **Use `agy -p`, not `agy exec` or `agy run`** — neither subcommand exists.
2. **No `--max-turns` flag** — bound unattended print runs with `--print-timeout <duration>` (e.g. `10m`) and tight prompt scope.
3. **App data directory access** — `agy` reads/writes `~/.gemini/antigravity-cli/` (`installation_id`, auth, logs). Running inside a nested sandbox or rewritten `HOME` that blocks that directory fails immediately at startup.
4. **Permissions in print mode** — interactive approval dialogs cannot be answered in `-p` mode; use `--mode auto --sandbox` (or pre-configured `permissions.allow` in `settings.json` / `--settings`), and reserve `--dangerously-skip-permissions` for isolated worktrees/containers.
5. **Streaming input requires streaming output** — `--input-format stream-json` fails unless paired with `--output-format stream-json`.
6. **`agy mcp add` flag order** — put `-e`/`--env`, `-H`/`--header`, `-t`/`--type` before `<name>`, and `--` before command args starting with `-`.
7. **Interactive TUI requires a PTY** — use tmux for interactive sessions; `-p` does not need a PTY.
8. **Ancestor rule loading** — `agy` walks from CWD up to the repo root loading `AGENTS.md`/`GEMINI.md`. Run from `mktemp -d` for neutral, repo-independent prompts.
9. **Shared cwd across parallel writers** — concurrent writers in one repo collide on git index/files; always isolate in separate worktrees.
10. **Verify outcomes independently** — do not trust exit `0` or final prose alone; inspect `status`, `git status`, `git diff`, and run targeted tests.

## Verification smoke test

```bash
agy login --status && agy -p 'Respond with exactly: AGY_SMOKE_OK' --disable-slash-commands --print-timeout 60s
```

Success: exits `0`, `stdout` contains `AGY_SMOKE_OK`, no auth or startup errors on `stderr`.

## Rules for orchestrating `agy`

1. **Prefer print mode (`-p`) for single tasks** — no PTY, clean stdout/stderr separation, structured JSON output.
2. **Always set `--print-timeout`** on unattended headless runs to prevent hangs.
3. **Default to `--mode auto --sandbox`**; use `--dangerously-skip-permissions` only in isolated worktrees or containers.
4. **Always set the working directory** (`cd <repo>`) and use `--add-dir` for auxiliary paths.
5. **Use tmux (or a PTY tool) only when multi-turn TUI is needed**; exit with `/exit` and kill the tmux session when done.
6. **Give parallel workers separate worktrees and log files** — never share a git index.
7. **Check `agy server status`** if multiple runs share state, or pass `--no-server` for fully isolated CI runs.
8. **Verify concrete outcomes** — check JSON `status`, `git diff`, and targeted tests before reporting done.
