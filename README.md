# Agent Workflow

A provider-neutral, portable AI coding workflow for projects under `~/Working-ly`. It combines a shared policy, project bootstrap and commit guard, a six-role coding-team skill, and a restorable bundle of personal skills and rules.

The workflow is instruction-driven: it guides how agents plan, delegate, verify, document and commit without tying projects to one provider or model. Host permissions still apply, and the installer makes no paid model calls.

## Contents

- [What this repository provides](#what-this-repository-provides)
- [Repository layout](#repository-layout)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Restoring on another machine](#restoring-on-another-machine)
- [Using `ai-workflow`](#using-ai-workflow)
- [Coding team workflow](#coding-team-workflow)
- [Portable skill bundle](#portable-skill-bundle)
- [Configuration](#configuration)
- [Testing](#testing)
- [Tool status and limitations](#tool-status-and-limitations)
- [Documentation and commit rules](#documentation-and-commit-rules)
- [License and third-party material](#license-and-third-party-material)

## What this repository provides

- **Shared policy** (`POLICY.md`): project bootstrap rules, economical-worker delegation, RTK/Graphify/Headroom usage, Git authorship, README review before every commit, push rules and coding-team orchestration.
- **`ai-workflow` CLI** (`scripts/ai-workflow.py`): initializes projects under `~/Working-ly`, adopts existing repositories with a README-review guard, prepares documentation-review context, enforces review at commit time and can invoke a configured economical worker.
- **Coding-team skill** (`skills/coding-team/SKILL.md`): instructions for orchestrator, workers, verifier, evals/judge, user review and memory roles, with a sequential fallback when delegation is unavailable.
- **Portable bundle** (`portable/`): a deduplicated snapshot of 158 skills and two `.agents` Graphify rule/workflow files, with a manifest recording provenance, license paths, aliases, skipped entries and SHA-256 integrity hashes.
- **Install scripts**: link policy pointers and the coding-team skill, export and install selected portable skills and rules, and preserve existing files instead of overwriting them.

## Repository layout

```text
agent-workflow/
├── POLICY.md                    Canonical shared user policy
├── PORTABILITY.md               Cross-machine restore, bundle and security notes
├── MEMORY.md                    Compact project decisions and validation status
├── scripts/
│   ├── ai-workflow.py           Bootstrap, context, review guard and commit helper
│   ├── install-instructions.py  Policy pointers and ai-workflow command link
│   ├── install-coding-team.py   Coding-team skill links across harness roots
│   ├── export-portable.py       Snapshot installed skills/rules into portable/
│   ├── install-portable.py      Install selected bundled skills/rules safely
│   └── portable_common.py       Shared filtering, hashing and copy helpers
├── skills/coding-team/          Canonical coding-team skill
├── portable/                    Generated skills/rules snapshot and manifest
├── tests/
│   ├── test_workflow.py         Nine workflow/guard/provider-runner tests
│   └── test_portable.py         Six export/install bundle tests
├── .codex/config.toml.example   Example Headroom MCP config for Codex
├── .mcp.json.example            Example MCP config
├── .graphifyrc                  Local Graphify query budget/depth
├── .cursor/rules/ai-workflow.mdc
└── .github/copilot-instructions.md
```

Provider entrypoints (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/ai-workflow.mdc` and `.github/copilot-instructions.md`) point agents to `POLICY.md`.

## Requirements

- Linux or macOS for the documented path conventions; on Windows use WSL. Native Windows installation is not verified.
- Python 3.10+; scripts use only the standard library.
- Git and `gh` are needed only for the GitHub publication workflow. `gh` is not required by the workflow itself.
- Optional tools for the full policy experience: RTK, Graphify, Headroom with a working MCP integration, and an economical CLI or subagent worker for README reviews. Missing tools must be reported, not assumed active.

## Quick start

From this repository:

```sh
# Install policy pointers, the ai-workflow command and project pointers
python3 scripts/install-instructions.py

# Link the canonical coding-team skill into supported harness roots
python3 scripts/install-coding-team.py

# Preview, then install the bundled skills and rules
python3 scripts/install-portable.py --list
python3 scripts/install-portable.py --dry-run
python3 scripts/install-portable.py --skills all --harnesses all
```

`install-instructions.py` installs shared policy pointers for generic, workspace, Codex, Claude, Gemini, OpenCode and Copilot CLI entrypoints where writable. It creates `~/.local/bin/ai-workflow`, writes defaults under `~/.config/ai-workflow/`, records installation status and adds thin policy pointers to existing Git roots under `~/Working-ly`. Existing content and symlinks are preserved. No global Git hooks or provider model settings are changed.

`install-coding-team.py` links `skills/coding-team` into `.agents/skills`, `.codex/skills`, `.claude/skills`, `.config/opencode/skills` and `.gemini/config/skills`. Differing entries are left untouched and reported as conflicts.

Restart harness sessions and ask each harness to identify its loaded policy and skill before relying on them. Unknown harnesses need a supported instruction entrypoint and skill directory configured manually.

## Restoring on another machine

Copy or clone this repository to `~/Working-ly/agent-workflow`, then run the commands in [Quick start](#quick-start). `PORTABILITY.md` documents the restore procedure, options and security exclusions.

- `install-coding-team.py --home PATH` and `install-portable.py --home PATH` support isolated validation. `install-portable.py` also accepts `--bundle PATH`.
- Reconfigure model commands for the destination in `~/.config/ai-workflow/config.json`; provider API keys are not stored by this workflow.
- Install RTK, Graphify and Headroom separately using their maintained installers. A CLI being present does not mean its integration is active in a host session.
- The portable snapshot comes from the source laptop and needs review before sharing. The staged bundle was scanned for credential-like filenames and high-confidence secret patterns; none were included. Many third-party skills do not include a license file, so inspect provenance before redistribution.

## Using `ai-workflow`

```sh
ai-workflow init NAME
ai-workflow adopt /path/to/existing/repository
ai-workflow memory --repo /path/to/repository
ai-workflow context --repo /path/to/repository --output /tmp/readme-context.txt
ai-workflow docs --repo /path/to/repository
ai-workflow guard --repo /path/to/repository
ai-workflow commit --repo /path/to/repository -m "Describe the change"
```

- `init NAME` creates a standalone Git project under `~/Working-ly` with policy pointers, a factual README, `MEMORY.md` and ignore rules.
- `adopt` installs the documentation guard in an existing checkout while preserving and chaining existing pre-commit hooks. A custom `core.hooksPath` is left intact and reported for manual integration.
- `memory` refreshes the local Graphify index when available, prepares Headroom configuration when its SDK is usable, and records tooling status. It does not automatically rewrite `MEMORY.md`.
- `context` gathers the staged delta since the last actual README update plus committed changes since then. It refuses credential-like files and unstaged README edits.
- `docs` sends that context to the configured economical CLI worker to produce a complete README proposal.
- `apply-review --proposal FILE --model MODEL --tree TREE` verifies the staged tree and README state, writes and stages the reviewed README, and records review metadata under `.git/agent-workflow/review.json`.
- `commit -m MESSAGE` runs the documentation review and guard before creating a local commit. `--push` is an explicit opt-in and is never inferred.
- `guard` is called by the pre-commit hook and verifies the review still matches the current `HEAD` and index tree. Changing the staged tree invalidates the review.

The external runner defaults to `codex exec --model gpt-6-luna` in a read-only sandbox, configured as an argument array with stdin and an `{output}` file placeholder. Tests use fake runners; no paid or live provider call is verified.

For a native low-cost subagent review, stage intended code changes first, run `ai-workflow context --output /tmp/readme-context.txt`, have the economical worker write a complete README proposal, inspect it, then run `ai-workflow apply-review` with the reported `TREE` before committing normally. If the context exceeds 250 KB, use the cheap worker in focused chunks and still apply its proposal through `apply-review`; do not bypass the review guard.

## Coding team workflow

Use the six-role workflow in `POLICY.md` and `skills/coding-team/SKILL.md` proportionately; a trivial edit does not require six model calls:

1. **Orchestrator** defines acceptance criteria, dependencies, file ownership and a bounded task plan.
2. **Workers** implement independent tasks in parallel when supported, using isolated worktrees or disjoint files and integrating sequentially. Economical workers handle setup and documentation while the selected coding model implements.
3. **Verifier** is a separate agent when available; it inspects the integrated diff and runs relevant end-to-end checks against acceptance criteria. If delegation is unavailable, label self-review explicitly.
4. **Evals and judge** define edge cases before judging, grade each criterion PASS/FAIL/UNVERIFIED with command evidence, and limit repair loops to three.
5. **User review** presents the integrated result, checks that actually ran and unresolved risks.
6. **Memory** records concrete mistakes, causes, corrections and regression checks in `MEMORY.md` without credentials or transcripts.

Workers do not commit, push, deploy or contact others unless authorized. Host-required approvals still apply.

## Portable skill bundle

The repository includes `portable/` so a destination machine can restore the source laptop's skills without access to the original home directory:

- `portable/skills/<name>/` — 158 deduplicated skills.
- `portable/rules/agents/rules/graphify.md` and `portable/rules/agents/workflows/graphify.md` — exported `.agents` rule/workflow files.
- `portable/manifest.json` — schema 1 metadata: observed paths, aliases, provenance, license files, file counts, byte sizes, SHA-256 digests, skipped files, skipped name conflicts and skipped rule files.

The reviewed staged bundle has 2,814 skill files plus two rule/workflow files (2,816 total), about 40 MB. Three lower-precedence variants were skipped and recorded: `graphify` from `.gemini/config/skills`, `launch-with-aws` from `.claude/skills`, and Claude's synced `skill-creator`. Four cache directories were skipped; those skips are recorded in the manifest. `coding-team` is not duplicated in `portable/skills` because `skills/coding-team` is its canonical source and has its own installer.

Refresh the snapshot from installed skills after reviewing changes:

```sh
python3 scripts/export-portable.py
```

The exporter scans `.agents/skills`, `.claude/skills` (including nested `synced`), `.config/opencode/skills`, `.config/opencode/skill-bundles`, `.gemini/config/skills` and `.codex/skills`. It resolves top-level symlinks inside the home directory, deduplicates by real path and content digest, and keeps the highest-precedence variant when names conflict. It skips caches, `.git`, `node_modules`, nested symlinks, credential-like filenames and high-confidence secret patterns; skipped entries are recorded in the manifest and export report. The content scan is a safety net, not a guarantee. Review the manifest and report before sharing a refreshed bundle, and never add credential files to the repository.

Install selectively or fully:

```sh
python3 scripts/install-portable.py --list
python3 scripts/install-portable.py --dry-run
python3 scripts/install-portable.py --skills pdf,docx,frontend-design --harnesses claude,codex
python3 scripts/install-portable.py --skills none --skip-rules
python3 scripts/install-portable.py --skills all --harnesses all
```

`--skills` takes `all`, `none` or comma-separated bundled names. `--harnesses` takes `all` or a subset of `agents,claude,codex,opencode,gemini`. The canonical directory is always `~/.agents/skills/<name>`, and selected harness roots receive symlinks under `~/.claude/skills`, `~/.codex/skills`, `~/.config/opencode/skills` and `~/.gemini/config/skills`. Rules are copied to `~/.agents/rules` and `~/.agents/workflows` unless `--skip-rules` is given. `--home` and `--bundle` support isolated validation and alternate snapshots.

Installation is non-destructive and idempotent: matching content is reported as `already_present`; differing files, directories or unexpected symlinks are preserved and reported as conflicts. A conflicting canonical skill is not linked into other harnesses. Each skill is verified against its manifest SHA-256 before installation, and tampered bundles are rejected for that skill. The installer makes no package installs, paid model calls or remote publications.

On the source laptop, the portable install linked 156 skills and 390 new links, preserved two conflicts (`.gemini/config/skills/graphify` and `.claude/skills/launch-with-aws`), and was idempotent on a second run. A fresh-home temporary install of all 158 skills was verified with zero broken links.

## Configuration

`ai-workflow` reads `~/.config/ai-workflow/config.json` by default, or the path in `AI_WORKFLOW_CONFIG`. Defaults are created by `install-instructions.py`:

```json
{
  "workspace": "/home/you/Working-ly",
  "cheap_model": "gpt-6-luna",
  "cheap_command": [
    "codex",
    "exec",
    "--model",
    "gpt-6-luna",
    "--sandbox",
    "read-only",
    "--ephemeral",
    "--skip-git-repo-check",
    "--output-last-message",
    "{output}",
    "-"
  ],
  "runner_timeout_seconds": 180
}
```

Replace the workspace path and economical worker command/model for the destination. The command is executed as an argument array; shell strings are not accepted. Provider authentication stays in each provider's own configuration and is never copied into this repository.

## Testing

```sh
python3 -m unittest discover -s tests -v
python3 -m py_compile scripts/*.py tests/*.py
```

All 15 integration tests pass (nine workflow tests and six portable-bundle tests), and Python compilation passes. Workflow tests cover Git review enforcement, staged-tree invalidation, hook chaining, symlinked-policy preservation and provider-runner behavior with a fake runner. Portable tests cover export exclusions, deduplication and provenance; install selection, conflict preservation, idempotence, dry-run and tamper rejection using temporary homes. Tests do not make paid or live provider calls or verify a live MCP integration.

## Tool status and limitations

- **Graphify**: `graphify update .` refreshed the project index after the portable scripts were added. It emitted warnings about third-party bundled code templates and a missing optional SQL parser.
- **RTK**: version 1.4.0 is available. Automatic command rewriting depends on a verified harness integration; do not assume every harness rewrites automatically.
- **Headroom**: CLI 0.46.0 is installed, but its MCP SDK is missing, so MCP compression is not active. Example configurations (`.mcp.json.example`, `.codex/config.toml.example`) are provided; repair and verify the server before using it.
- **Policy pointers**: `~/.config/ai-workflow/installation.json` records an earlier read-only failure creating `~/.codex/AGENTS.md`, although the file is present now with the shared pointer. Other entrypoints are installed.
- **Workflow guarantees**: the coding-team and policy files are instructions, not an autonomous daemon or a guarantee that independent agents run. Unsupported hosts use the disclosed sequential fallback.
- **Snapshots**: the portable bundle is a point-in-time copy of skills from the source laptop. Review the manifest before distributing; many third-party skills have no license file.

## Documentation and commit rules

Before every commit, stage only the intended change set and send the staged changes plus all committed changes since the last actual README update to the same economical documentation worker. Update the README in the same commit when setup, behavior, configuration, architecture, tests or limitations change; otherwise record a verified no-change review. The coding agent reviews any proposal for accuracy. Review metadata is bound to the current `HEAD` and exact staged tree—changing the index invalidates it. The local pre-commit guard verifies the review but does not launch a model. If cheap delegation is unavailable, report that limitation rather than quietly billing the primary model for the worker role, and never bypass the guard.

Commit locally only when authorized. Push only when explicitly requested or covered by an established standing instruction; never force-push or rewrite shared history without authorization. Commits must use the configured human author identity and must not add AI co-author or assistant attribution trailers.

## License and third-party material

This repository has no repository-wide license file. The canonical workflow code and policy are personal project files. Bundled skills under `portable/skills/` and `skills/` come from third-party, plugin and local sources; license files present in a skill directory are preserved and listed in `portable/manifest.json`, but many bundled skills do not include a license file. Check each skill's provenance and terms before redistributing the bundle or making the repository public.
