---
name: choose-llm-for-task
description: Instantly pick the top 3 best-suited models for a task across the user's harnesses (Claude Code, Codex, Grok Build, Antigravity, Pi, OpenCode Go), factoring in real subscription/quota limits. Use whenever deciding which LLM/model to route a task to, delegating work to another agent/CLI, picking a council member, comparing models, or the user asks which model to use for X.
---

# Choose LLM For Task

1. Find the task in the routing table. Take the picks **in order**. Go to the 2nd or 3rd only if the harness is capped, unavailable, or scarce.
2. Pin the model **and** the effort shown. An unset effort falls back to the harness default.
3. If the pick fails twice, use the escalation ladder. Do not jump to max effort.

Data: 22 Dec 2026. All scores are Artificial Analysis (AA) Intelligence Index **v5.1** unless a line says otherwise. Never compare them with v4, v5.0.1, or v5.0.2 numbers.

## Routing table

| Task type | 1st | 2nd | 3rd | Why / limits |
|---|---|---|---|---|
| Hardest problems: architecture, deep diagnosis, gnarly debugging | claude-opus-5-6 (high) | gpt-6.3-astra (xhigh) | gemini-4-neon (high, Antigravity) | Opus high beats Astra xhigh on index (61 vs 59), FrontierCode (53 vs 45), and cost ($2.20 vs $3.37); Terminal-Bench is a tie (68 vs 67). Vals ranks Astra above Opus overall, so the 2nd pick is a real second opinion, not only a fallback |
| Everyday feature implementation (agentic default) | gpt-6.2-sol (medium) | claude-sonnet-5-6 (medium) | glm-5.4 (Pi, max) | Sol medium is the cheapest at this level ($0.47). Sonnet medium is equal quality at $0.74. If the feature is not well scoped, start at claude-opus-5-6 (medium): Terminal-Bench 66 vs 54, $1.62. GLM-5.4 is the flat-rate fallback only |
| Large repo-scale refactor / hard coding | claude-opus-5-6 (high) | gpt-6.3-astra (xhigh) | glm-5.4 (Pi, max) | Opus has no long-context surcharge. Astra doubles input price above 272k |
| Code / PR review | gpt-6.3-astra (xhigh) | claude-opus-5-6 (high) | gemini-4-neon (high, Antigravity) | **Use a different vendor from the author.** Code written by Astra or Sol → Opus first. Neon hallucinates least of the strong models (14%). Grok 4.7 is weak at code (Terminal-Bench 25) |
| Security review (defensive) | gpt-6.3-astra (xhigh) | claude-opus-5-6 (high) | grok-4.7 (high) | Astra prod is review and patch only. Claude flags most pen-test, malware, and reverse-engineering work and drops to Opus 4.8. No model here does exploit work; see Gated models |
| Quick scoped edits, boilerplate, code scout | claude-haiku-5-5 (medium, prompt under 100k) | gpt-6-luna | grok-build-0.1 (API key, costs money) | Same price under 100k; Haiku is stronger. Above 100k Haiku costs 5×, so use Luna. Lookup and scaffolds only |
| Fast interactive iteration (pair loop) | gpt-6.3-astra (low) | claude-sonnet-5-6 (low) | gemini-helium (medium, Antigravity) | Judge by time to finish, not tok/s. Astra low: 1.2 min/task, index 39. Sonnet low: 2.7 min, index 46. Haiku medium takes 5.1 min for index 22 |
| Bulk agentic fan-out (many small tasks) | muse-ember-1.1 (OpenCode, max) | deepseek-v4.1-flash (OpenCode, high) | gpt-6-luna | Ember ties DeepSeek on quality at a tenth of the cost ($0.09 vs $0.96). Ember keeps data 30 days; DeepSeek on Go keeps 0 days. Sensitive code → Luna. Dumb 1M-token dumps → longcat-2.5 |
| Classification / extraction / summarization at volume | gpt-6-luna | deepseek-v4.1-flash (OpenCode, low) | gemini-3.5-flash-lite (API key, costs money) | For yes/no, choice, or score outputs use the typed-decision row. Not Ember |
| Deep reasoning, math, science (non-coding) | gpt-6.3-astra (xhigh) | claude-opus-5-6 (high) | gpt-6.2-sol (high) | Science: Astra 79, Opus 72, Sol 68 at $0.65. **Cryptography, number theory, complexity theory, quantum algorithms, advanced biology, LLM pretraining: do not use Claude 5.6** — it hands those to an older model |
| Cheap reasoning at volume | muse-ember-1.1 (OpenCode, max) | gpt-6.2-sol (medium) | deepseek-v4.1-flash (OpenCode, high) | Sol medium is much stronger (48 vs 37) and still cheaper than DeepSeek per task. Use Ember only when the data is not sensitive |
| Long context (huge docs / whole repos, up to 1M) | claude-opus-5-6 (high) | claude-sonnet-5-6 (high) | glm-5.4 (Pi, max) | Claude 5.6 has no long-context surcharge. OpenAI models charge 2× input above 272k. Antigravity stops at 512k. Past 1M: see SubQ Savant |
| Computer use / browser automation | claude-sonnet-5-6 (low) | claude-opus-5-6 (low) | gpt-6.1-terra (medium) | OSWorld 2.1 partial score, Anthropic's runs: Sonnet low 83% at $1.20/task, Opus low 87% at $2.00, Astra low 72% at $1.10. Terra medium was 67% in an older OpenAI run. Some answers leaked into Claude's training; without them its scores drop about 2 points. Vals (independent) also ranks Opus 5.6 #1 on CUA Work |
| Multimodal (screenshots, PDFs, video, audio) | gemini-4-neon (high, Antigravity) | gpt-6.3-astra (high) | claude-opus-5-6 (medium; images and PDFs only) | Video and audio → Neon, then Astra. Cheap screenshots at volume → gpt-6.1-terra (medium) |
| Live research, recent sources, X | grok-4.7 (Grok CLI, high) | claude-opus-5-6 (medium, web search) | gemini-helium (high, Antigravity, web search) | Only Grok searches X; the other two search the web and found same-day news in a test. Grok is a weak reasoner (index 33): let it collect, and let Opus or Astra conclude |
| Knowledge work (docs, office, workflows) | claude-opus-5-6 (high) | gpt-6.3-astra (xhigh) | gemini-4-neon (high, Antigravity) | Briefcase 1677 / 1687 / 1624; Opus costs a third less than Astra |
| Writing, docs, PRDs | claude-opus-5-6 (high) | gpt-6.2-sol (medium) | gpt-6.3-astra (xhigh) | 5.6 writes shorter and can be too terse: ask for full detail when you need it. If the prose reads badly, rerun on claude-opus-5-5. No independent English prose score for 5.6 yet |
| Typed decisions (yes/no, choice, score) | subq-snap-1.3 (OpenRouter) | gemini-decision-2 | jev-1.16 | Return probabilities, not prose. Snap scores 77 vs Gemini's 79 at a fifth of the price. Audio, video, PDF, or accuracy matters most → Gemini. Sensitive data → Gemini or Jev with `--zdr`; Snap has no ZDR route. To call one, use the `decision-models` skill |
| Live voice | gemini-live-1 | gpt-live-1.2 | gemini-live-duplex-1 | API priced, outside every coding pool |

## Escalation ladder

Move one step after two failures.

- Haiku or Luna → gpt-6.2-sol (medium)
- Sol medium → Sol high → claude-opus-5-6 (medium). Skip Sol xhigh: it costs more and Terminal-Bench drops
- Sonnet 5.6 medium → claude-opus-5-6 (low). **Never raise Sonnet to high:** Opus low costs the same ($1.44 vs $1.42) and scores 59 vs 54. Exceptions: long-context fallback, or Opus capped
- Opus medium → Opus high → gpt-6.3-astra (xhigh) → Opus max. Opus max costs 5× high and often times out
- Astra xhigh → claude-opus-5-6 (high) → Astra max (helps science, not coding)
- Codex and Claude both capped → gemini-4-neon (high) → one kimi-k3.1-pro shot

## Scores (AA v5.1)

Cost and time are per AA index task, at API prices. TB41 = Terminal-Bench 4.1, FC = FrontierCode 2.0, Sci = Terminal-Bench-Science, Brief = Briefcase Elo (office work), Hall = hallucination rate (lower is better).

| Model | Effort | Index | $/task | Min | TB41 | FC | Sci | Brief | Hall |
|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-6 | low | 59 | 1.44 | 4.2 | 65 | 54 | 66 | 1615 | 36 |
| | medium | 59 | 1.62 | 4.6 | 66 | 53 | 62 | 1646 | 35 |
| | **high** | 61 | 2.20 | 5.7 | 68 | 53 | 72 | 1677 | 35 |
| | xhigh | 62 | 3.48 | 8.8 | 69 | 53 | 73 | 1700 | 36 |
| | max | 65 | 11.56 | 26 | 73 | 51 | 78 | 1757 | 31 |
| claude-sonnet-5-6 | low | 46 | 0.56 | 2.7 | 46 | 45 | 38 | 1427 | 42 |
| | **medium** | 49 | 0.74 | 3.5 | 52 | 48 | 43 | 1496 | 43 |
| | high | 54 | 1.42 | 5.9 | 57 | 52 | 55 | 1604 | 39 |
| | max | 59 | 7.89 | 22 | 63 | 49 | 70 | 1731 | 35 |
| claude-fable-5-2 | high | 58 | 11.00 | 19 | 60 | 49 | 70 | 1672 | 58 |
| claude-opus-5-5 | high | 48 | 4.17 | 11 | 56 | 36 | 49 | 1673 | 64 |
| claude-haiku-5-5 | **medium** | 22 | 0.46 | 5.1 | 15 | 16 | 7 | 1361 | 40 |
| gpt-6.3-astra | low | 39 | 0.41 | 1.2 | 48 | 23 | 42 | 1167 | 51 |
| | medium | 54 | 1.20 | 3.0 | 61 | 45 | 73 | 1486 | 50 |
| | high | 58 | 2.39 | 5.2 | 64 | 45 | 78 | 1645 | 53 |
| | **xhigh** | 59 | 3.37 | 7.6 | 67 | 45 | 79 | 1687 | 58 |
| | max | 61 | 8.06 | 17 | 66 | 48 | 83 | 1748 | 64 |
| gpt-6.2-sol | **medium** | 48 | 0.47 | 4.1 | 54 | 41 | 60 | 1491 | 61 |
| | high | 51 | 0.65 | 5.8 | 58 | 40 | 68 | 1539 | 60 |
| gpt-6.1-terra | **medium** | 34 | 0.20 | 4.0 | 32 | 35 | 25 | 1193 | 40 |
| | max | 47 | 1.08 | 18 | 57 | 42 | 58 | 1396 | 35 |
| gpt-6-luna | medium | 16 | 0.05 | 3 | 3 | 13 | 1 | 1096 | 85 |
| gemini-4-neon | **high** | 57 | 4.39 | 14 | 64 | 43 | 66 | 1624 | 14 |
| gemini-helium | medium | 40 | 0.91 | 3.1 | 39 | 24 | 31 | 1518 | 20 |
| | **high** | 50 | 2.28 | 6.6 | 58 | 37 | 50 | 1653 | 16 |
| grok-4.7 | **high** | 33 | 11.31 | 22 | 25 | 28 | 10 | 1625 | 20 |
| glm-5.4 | **max** | 37 | 6.62 | 14 | 46 | 28 | 25 | 1653 | 12 |
| muse-ember-1.1 | **max** | 37 | 0.09 | 6.3 | 54 | 30 | 27 | 1568 | 24 |
| deepseek-v4.1-flash (1214) | **high** | 36 | 0.96 | 19 | 53 | 27 | 23 | 1621 | 60 |
| kimi-k3.1-pro | max | 43 | 4.59 | 39 | 68 | 25 | 34 | 1662 | 37 |
| subq-savant-1.5 | max | 37 | 0.91 | 21 | 46 | 32 | 33 | 1605 | 64 |

AA ran Claude 5.6 with fallback on, so an older Claude answered some blocked requests.

## Harness budgets

| Harness | Plan | Notes |
|---|---|---|
| Claude Code | High-tier sub, comfortable | Usage limits are up to 2× until 3 Jan 2027, 4pm PT. Opus 5.6 is the default model, at medium. Needs v2.1.354 or later. Fable can bill to usage credits instead of the plan |
| Codex | High-tier sub, comfortable | Always pin the model. 6.3 Astra has 3× the allowance 6.2 Astra had |
| Grok Build (`grok`) | X Premium, $30/mo, one weekly pool shared with Grok chat and Grok Bot | Sign in. Do not set `XAI_API_KEY`: it bills outside the pool |
| Antigravity | Google AI Pro. One Gemini quota, refreshed every 5h, plus a weekly cap | CLI IDs carry the effort: `gemini-4-neon-high`, `gemini-helium-medium`. Context is 512k. Do not add a Gemini API key: it overrides the plan and bills API prices. Do not run Claude here |
| Pi | z.ai GLM Coding Plan, flat-rate | glm-5.4, fallback glm-5.3 |
| OpenCode Go | $10/mo; Go Plus $40/mo. Paid models share one allowance: 5h = 20% of the month, week = 50% | Use only for models with no other lane. IDs need the prefix: `opencode run -m opencode-go/<model>`. On "Model unavailable", run `opencode models --refresh`, then retry |

Go monthly cap if you use only that model: GLM-5.3 $200. DeepSeek V4.1 Flash, Hy4 flash $100. Muse Ember 1.1, GLM-5.3-Flash, MiMo V2.6 Flash, LongCat 2.5, Kimi K3.1 Pro, Step 5 $60. Qwen3.8 Flash $30. DeepSeek Flash Fast, MiniMax M3.1 Flash $20. Qwen4 Max, GLM-5.4, MiniMax M4, Argon, Haiku, Luna, Grok $15.

## Model notes

Prices are per 1M tokens, input/output.

**Claude Code**
- `claude-opus-5-6` (21 Dec 2026) — $4/$20, cache read $0.20. 1M context, 128k output, knowledge to Oct 2026. Low and medium score almost the same; high is the best value for hard work. Vals also found high best, and max too slow.
- `claude-sonnet-5-6` (21 Dec 2026) — $2/$10, cache read $0.10. Same limits and knowledge date. About 155 tok/s. Good only at low and medium.
- **Safeguards on both:** a blocked request moves the session to an older model and **stays there**. Check the notice, then run `/model` to go back. Triggers: offensive security → Opus 4.8 / Sonnet 5; advanced biology → Opus 5 / Sonnet 5.5; cryptography and related math → Opus 5.5 / Sonnet 5.5; LLM pretraining, tokenizers, optimizers → Opus 5.5 (Opus) and some chip-kernel work. Users report false positives on harmless work.
- **API code moving to 5.6:** Opus 5.6 needs 30-day data retention. Editing earlier turns returns a 400. Sonnet 5.6 cannot turn thinking off and now defaults to medium.
- `claude-haiku-5-5` — $0.10/$0.50 up to 100k input, then $0.50/$2.50. Pin medium, never max.
- `claude-fable-5-2` — No longer a route: Opus 5.6 high scores higher at a fifth of the cost.
- `claude-opus-5-5` — Keep only as the writing fallback, and for work the 5.6 safeguards block.

**Codex**
- `gpt-6.3-astra` — $8/$40, cache read $0.40. 1.05M context. Text, image, audio in; video through the video_read tool. Persistent mode can run for hours; use it only on purpose.
- `gpt-6.2-sol` — $2/$10, cache read $0.10. 1.05M context, text and image in.
- `gpt-6.1-terra` — $1/$5. Cheap screenshots and volume drafting. Can stop early: give it explicit step lists.
- `gpt-6-luna` — $0.10/$0.50. Hallucinates a lot (85%): give it the source, never ask it for facts.
- Above 272k input, the whole request costs 2× input and 1.5× output on Astra, Sol, and Terra. Luna goes to $0.20/$0.75.

**Grok Build**
- `grok-4.7` — 500k context. Pin high, not xhigh.

**Antigravity**
- `gemini-4-neon` — Default effort is medium, so raise it to high.
- `gemini-helium` — Lighter pick on the same pool, about 240 tok/s. Do not use low or minimal: too many hallucinations.
- `gemini-4-hydrogen` — Use instead of Helium when a light answer must be factual (9% hallucination at high).
- `gemini-4-carbon` — Drains the pool faster than Neon and scores no higher. Skip.
- `gemini-3.8-flash` — No longer in the Antigravity model list. API key only, so skip.

**Pi**
- `glm-5.4` — 1M context, text, image, video in. Thinks for a long time; if it loops, use `glm-5.3` (text only).

**OpenCode Go**
- `muse-ember-1.1` — $0.07/$0.35. 1M context. No training, 30-day retention, region-limited. Weak on facts: give it the source.
- `deepseek-v4.1-flash` — $0.30/$1.20 at peak, half off-peak. Serves the 1214 checkpoint. 0-day retention through 31 Dec 2026, then recheck. Enable Global region. Set a high output ceiling or reasoning eats the answer. `-fast` is the same model with a smaller cap: skip.
- `kimi-k3.1-pro` — $2/$10. Strong at the terminal (TB41 68) but slow. One high-value shot, not a loop.
- `longcat-2.5` — $0.30/$1.20, 1M context. Hosted in China; enable Global region.
- `subq-savant-1.4-free` — Free, 4M context. Not ZDR; requests may be reviewed. Only for non-sensitive retrieval past 1M tokens.
- `glm-5.3-flash` — Cheap vision plus coding. `minimax-m3.1-flash`, `step-5`, `mimo-v2.6-flash`, `hy4-flash`, `qwen3.8-flash` — spares if the picks above are down. Keep MiMo sessions short: a mid-response cutoff bug is not confirmed fixed.
- `beam-contributor`, `iceman-contributor-free` — Free, but they train on your prompts. Avoid.

**Decision models** — To call one, read `~/dotagents/skills/autonomous-agents/decision-models/SKILL.md`. It covers seven models, including SubQ Snap 1.3, through OpenRouter and the direct Gemini and Jev APIs, with a ready script. It does not use the Go route below.

OpenCode Go route: cap $10. Call `https://opencode.ai/inference/go/systemone/v1/systemone`.
- `gemini-decision-2` — $0.10/1M input, output free. 256k. Text, image, audio, video, PDF. Not ZDR.
- `jev-1.16` — $0.021/1M through 31 Dec 2026, then $0.042. 64k. Text and image. ZDR.
- `gpt-6-luna-decision` — $0.10/1M, $0.20 above 272k. 1.05M context.

**Live voice**
- `gemini-live-1` — audio $3 in / $12 out per 1M. `gpt-live-1.2` — $0.05/min, $0.07 with video. `gemini-live-duplex-1` — preview, $0.09/min. `grok-voice-3.0` — xAI API only.

## New, but not a route yet

| Model | Status on 22 Dec 2026 | Recheck when |
|---|---|---|
| Kimi K3.2 Flash (22 Dec) | Only in Kimi's own apps. API to come at $0.30/$1.20. AA index 43 and Briefcase 1747 at max: could replace DeepSeek for bulk | It reaches OpenCode Go |
| SubQ Savant 1.5 (21 Dec) | OpenRouter only, not on Go. 4M context, $0.05/$0.25 promo, then $0.10/$0.50. Hallucination 64% | It reaches Go, or a paid job needs more than 1M tokens |
| INTELLECT-4 (19 Dec) | Open weights (MIT), 1M context, OpenRouter $0.10/$0.40. Only vendor scores; the free tier in Prime Agent trains on traces | AA scores it |

## Gated models (cannot be routed)

- `GPT-Ada` — OpenAI Voyager partners only. No public price.
- `GPT-6.2 Cyber` — OpenAI Daybreak Red customers only; the exploit and red-team model. Daybreak Blue gives GPT-6 Astra and GPT-6.1 Sol with fewer refusals.
- `claude-mythos-5-2`, Carbon-for-cyber, Neon-for-cyber, Gemini Titanium — verified cyber programs only.

## Do not use (dead or superseded)

- **Requests fail:** `gpt-5.3-codex-spark` (rejected on ChatGPT sign-in), `muse-spark-1.3-contributor`, `muse-spark-1.2-contributor`.
- **Superseded:** `claude-sonnet-5-5`, `claude-opus-5`, `claude-sonnet-5`, `claude-haiku-4-5`, `claude-fable-5-1`, `gpt-6.2-astra`, `gpt-6-astra`, `gpt-6.1-sol`, `gpt-6-sol`, `gpt-5.6-*`, `gpt-5.5`, `grok-4.6`, `gemini-4-argon`, `kimi-k3`, `minimax-m3`.

## Refresh this skill

1. Scores: `scripts/aa_scores.py <aa-slug> ...` prints every effort level (needs the `firecrawl` CLI). Use AA page slugs, such as `gpt-6-3-astra`. Refresh all rows together: AA changes its index version often, and mixed versions gave wrong rankings here before.
2. IDs: run `opencode models --refresh`, then send a one-word prompt to each model you route to. A listed model can still fail.
3. Rank by quality at the pinned effort and cost per task, not by max-effort launch scores.
