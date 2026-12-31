# Agent Workflow

A provider-neutral, portable AI coding workflow for projects under `~/Working-ly`. Its main focus is the **coding-team workflow**; shared policy, CLI tooling and a portable skills bundle support it.

<p align="center">
  <a href="docs/media/agent-workflow-promo.mp4"><img src="docs/media/agent-workflow-preview.webp" width="320" alt="Preview of the Agent Workflow video: an orchestrator, workers, a verifier and a judge pass work along"></a><br>
  <a href="docs/media/agent-workflow-promo.mp4"><b>▶ Watch the video with sound (51 seconds)</b></a>
</p>

## Coding team workflow

```mermaid
flowchart LR
    O["1. Orchestrator"] --> W["2. Workers"]
    W --> V["3. Verifier"]
    V --> E["4. Evals / Judge"]
    E -->|PASS| U["5. User review"]
    E -->|FAIL, max 3 loops| W
    U --> M["6. Memory"]
```

| Role | What it does | Our explanation |
| --- | --- | --- |
| **1. Orchestrator** | Sets acceptance criteria, dependencies, file ownership and a bounded plan. | Scopes the work before code changes. |
| **2. Workers** | Build independent tasks in parallel using isolated worktrees or disjoint files; economical workers handle setup/docs, the selected model codes. | Faster delivery without collisions or changing the chosen coding model. |
| **3. Verifier** | Separate agent checks the integrated diff and runs end-to-end tests; self-review is labeled if no second agent is available. | Evidence beats the implementer's claim. |
| **4. Evals & Judge** | Tests edge cases, grades each criterion PASS, FAIL or UNVERIFIED with command evidence, and limits repair loops to three. | Blocks unverified completion claims. |
| **5. User review** | Shows the integrated result, checks that actually ran and unresolved risks. | The human decides from evidence and real risks, not worker noise. |
| **6. Memory** | Records causes, fixes and regression checks in project `MEMORY.md`; no credentials or transcripts. | Turns mistakes into reusable project knowledge. |

Use it proportionately—a trivial edit does not need six model calls. If delegation is unavailable, report the limitation and use the honest sequential fallback. Source: [POLICY.md](POLICY.md) and [skills/coding-team/SKILL.md](skills/coding-team/SKILL.md).

### Watch the team work

[**Agent Glance**](https://github.com/aayusharyaiam/agent-glance) shows these six roles live in the terminal: who did what, what is running, and whether a separate check ran. It works in Claude Code, OpenCode and, in a three-line form, Codex. [**Nudgepet**](https://github.com/aayusharyaiam/Nudgepet) is a desktop pet that calls you when your agent needs you. Both are optional.

<p align="center">
  <a href="https://github.com/aayusharyaiam/agent-glance/blob/main/docs/media/agent-trio.mp4"><img src="docs/media/agent-trio-preview.webp" width="280" alt="Preview: Agent Workflow's six roles, then Agent Glance showing them at work"></a><br>
  <a href="https://github.com/aayusharyaiam/agent-glance/blob/main/docs/media/agent-trio.mp4"><b>▶ See them work together (39 seconds)</b></a>
</p>

## Quick start

Copy this repository to `~/Working-ly/agent-workflow` on a new machine, then run:

```sh
python3 scripts/install-instructions.py   # shared policy pointers + ai-workflow CLI
python3 scripts/install-coding-team.py    # link coding-team skill into harness roots
python3 scripts/install-portable.py --dry-run
python3 scripts/install-portable.py --skills all --harnesses all
```

Existing files are never overwritten: matching content is skipped, and differing content is reported as a conflict. Moving OS? See [PORTABILITY.md](PORTABILITY.md).

## CLI and commit flow

```mermaid
flowchart LR
    S["Stage intended files"] --> R["Cheap worker reviews README"]
    R --> A["apply-review binds HEAD + staged tree"]
    A --> G{"pre-commit guard"}
    G -->|match| C["Commit"]
    G -->|stale| R
```

```sh
ai-workflow init NAME        # new project under ~/Working-ly
ai-workflow adopt PATH       # add the guard to an existing repo
ai-workflow commit -m "msg"  # review + guard + local commit
ai-workflow commit -m "msg" --push   # explicit opt-in only
```

The cheap worker defaults to `codex exec --model gpt-6-luna`; configure it in `~/.config/ai-workflow/config.json`. `ai-workflow commit` runs the README review and guard for you.

The review stops if a credential-like file (such as `.env` or `*.pem`) is being added or changed. Removing one that was committed by mistake is allowed, and its contents are not sent to the reviewer. The old commits still contain it, so rotate the credential too.

## What's inside

| Path | Purpose |
| --- | --- |
| `POLICY.md` | Canonical shared rules: bootstrap, delegation, tools, authorship, commits, push and coding team. |
| `scripts/ai-workflow.py` | Project bootstrap, README-review context, guard and commit helper. |
| `skills/coding-team/` | Canonical six-role coding-team skill. |
| `scripts/install-*.py` | Install policy pointers, coding-team links and the portable bundle safely. |
| `portable/` | 158 skills, 2 Graphify rule/workflow files and a provenance/integrity manifest (~40 MB). |
| `tests/` | 18 tests covering the workflow and portable bundle. |

## Common skills for every agent

All bundled skills share runtime guidance and a canonical copy in `~/.agents/skills`. Harness folders provide discovery links to that same content. Provider names in API examples and integration references describe real dependencies, not restrictions on the agent using the skill. Browser and desktop entrypoints discover capabilities first; exact vendor workflows remain conditional references.

To synchronize existing laptop editions after updating this reviewed bundle:

```sh
python3 scripts/sync-shared-skills.py          # preview
python3 scripts/sync-shared-skills.py --apply  # back up differing editions, then link common copies
```

Backups are retained in `~/.config/ai-workflow/backups/`. The ordinary portable installer still preserves conflicts. Global shared policy tells agents to consult relevant common rules explicitly when their host does not auto-load them. Unknown harnesses can read the same SKILL.md files or configure their own discovery adapter; tool-dependent capabilities require corresponding tools.

## Portable bundle

```text
portable/skills/<name> --> ~/.agents/skills/<name>   (canonical copy)
                         |--> ~/.claude/skills/<name>
                         |--> ~/.codex/skills/<name>
                         |--> ~/.config/opencode/skills/<name>
                         └--> ~/.gemini/config/skills/<name>
```

```sh
python3 scripts/install-portable.py --list
python3 scripts/install-portable.py --skills pdf,docx --harnesses claude,codex
python3 scripts/install-portable.py --skills none --skip-rules
```

Options: `--skills all|none|names`, `--harnesses all|agents,claude,codex,opencode,gemini`, `--skip-rules`, `--dry-run`, `--home PATH`, `--bundle PATH`. Skills are SHA-256 verified before copying; matching paths are skipped and conflicts preserved. The exporter skips caches, credential-like filenames and secret patterns; provenance and licenses are recorded in `portable/manifest.json`—review them before redistribution.

## Status and limits

- **Verified:** 18/18 tests pass (`python3 -m unittest discover -s tests -v`); Python compilation passes; Graphify index refreshed. Tests use fake runners—no paid/live provider call or live MCP integration is verified.
- **Tools:** RTK 1.4.0 available. Headroom CLI 0.46.0 is installed but its MCP SDK is missing, so compression is not active.
- **Source laptop:** older differing skill editions are backed up by the explicit synchronization command; supported discovery folders use common copies.
- **Platforms:** Linux/macOS conventions; Windows via WSL (native Windows unverified).
- **Licensing:** no repository-wide license file; bundled third-party skills keep their own terms where present.

More detail: [PORTABILITY.md](PORTABILITY.md) (restore, security, licensing) · [MEMORY.md](MEMORY.md) (decisions and validation).
