# Restore on another operating system

Copy or clone this project into `~/Working-ly/agent-workflow`. Python 3 and Git are prerequisites. Linux and macOS follow the path conventions below; on Windows use WSL. Native Windows installation is not verified. `install-coding-team.py` and `install-portable.py` accept `--home` for isolated testing without touching a real home directory; `install-instructions.py` uses the current user's home.

## Restore the shared workflow

Run these commands from `~/Working-ly/agent-workflow`:

```sh
python3 scripts/install-coding-team.py
python3 scripts/install-instructions.py
python3 scripts/install-portable.py --dry-run
python3 scripts/install-portable.py --skills all --harnesses all
```

Inspect each command's JSON report. `install-coding-team.py` links the canonical `skills/coding-team` skill into `.agents/skills`, `.codex/skills`, `.claude/skills`, `.config/opencode/skills` and `.gemini/config/skills`; differing existing entries are preserved and reported as conflicts. `install-instructions.py` installs shared policy pointers, the `ai-workflow` command link, configuration defaults under `~/.config/ai-workflow/` and pointers in existing Git roots under `~/Working-ly`; it does not change global Git hooks or provider model settings. `install-portable.py` installs the bundled skills and rules described below. Restart harness sessions and ask each harness to identify its loaded policy and skill before relying on them. Unknown harnesses need a supported instruction entrypoint and skill directory configured manually.

## Bundled skills and rules

`portable/` is a generated, reviewable snapshot of the source laptop's installed skills and `.agents` rules/workflows:

- `portable/skills/<name>/` — 158 deduplicated skills.
- `portable/rules/agents/rules/` and `portable/rules/agents/workflows/` — `.agents` rule and workflow files, currently `graphify.md` in each directory. At export time the skills and rules together were 2,816 files and about 40 MB.
- `portable/manifest.json` — schema 1: source and resolved paths, observed harness paths, aliases, provenance, license file paths, per-skill sizes and SHA-256 tree digests, skipped files, skipped name conflicts and skipped rule files.

The exporter (`python3 scripts/export-portable.py`) scans `.agents/skills`, `.claude/skills` (including nested `synced`), `.config/opencode/skills`, `.config/opencode/skill-bundles`, `.gemini/config/skills` and `.codex/skills`. It resolves top-level symlinks inside the home directory, deduplicates by real path and content digest, and keeps the highest-precedence variant when the same skill name has different content (`.agents` > `.claude` > opencode skills > Gemini > opencode bundles > Codex > Claude synced). The current snapshot records three skipped lower-precedence variants: `graphify` (`.gemini/config/skills/graphify`), `launch-with-aws` (`.claude/skills/launch-with-aws`) and `skill-creator` (Claude synced copy). Provenance comes from `~/.agents/.skill-lock.json` when available, otherwise plugin, opencode-bundle, claude-synced or local source paths. License files present in a skill directory are kept; many third-party skills do not include one, so check licensing before redistributing the bundle. `coding-team` is not duplicated in `portable/skills` because its canonical source is `skills/coding-team`.

### Security exclusions

The bundle is limited to skill and rule directories; it does not copy provider sessions, credentials, raw settings files or unrelated configuration folders. Export skips `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`, `.DS_Store`, `.pyc` files, nested symlinks, credential-like filenames (`.env*` except `.example`/`.sample`/`.template`, `credentials.json`, `auth.json`, SSH private keys and `*.pem`/`*.key`/`*.p12`/`*.pfx`) and files matching high-confidence secret patterns (private keys and common cloud/provider tokens). Skipped entries are recorded in the manifest and export report; the content scan is a safety net, not a guarantee. Review the manifest and export report before sharing a refreshed bundle. Do not add credential files to the repository.

### Installing selectively

```sh
python3 scripts/install-portable.py --list
python3 scripts/install-portable.py --dry-run
python3 scripts/install-portable.py --skills all --harnesses all
python3 scripts/install-portable.py --skills pdf,docx,frontend-design --harnesses claude,codex
python3 scripts/install-portable.py --skills none --skip-rules
```

Options:

- `--skills all` (default), `none`, or a comma-separated list of bundled skill names.
- `--harnesses all` (default) or a comma-separated subset of `agents,claude,codex,opencode,gemini`. The canonical directory is always `~/.agents/skills/<name>`; selected harness roots get symlinks to that directory: `~/.claude/skills`, `~/.codex/skills`, `~/.config/opencode/skills` and `~/.gemini/config/skills`. If a harness entry recorded in the manifest's observed paths is already present in the target home, that harness entry is left alone.
- `--skip-rules` to leave `.agents/rules` and `.agents/workflows` untouched.
- `--dry-run` to print the same JSON report without writing.
- `--home PATH` and `--bundle PATH` for isolated validation or a snapshot stored elsewhere.

Installation is non-destructive and idempotent: existing paths with matching content are reported as `already_present`; differing files, directories or unexpected symlinks are preserved and reported as `conflicts` (never overwritten). A conflicting canonical `~/.agents/skills/<name>` is not linked into other harnesses. Each bundled skill is verified against its manifest SHA-256 before use; tampering is reported as an error and that skill is not installed. Rules are copied to the same relative paths under `~/.agents/`; identical files are `already_present` and differing files are conflicts. The installer makes no package installs, paid model calls or remote publications.

## Tools and configuration

Install official RTK, Graphify and Headroom separately using their maintained installers and inspect their versions. The existing `setup-rtk.sh` in user configuration is not part of this portable package. Headroom must have a working configured MCP integration; CLI presence is insufficient. Reconfigure model commands and availability for the destination in `~/.config/ai-workflow/config.json`; no provider API keys are stored by this workflow.

The workflow defines orchestrator, workers, verifier, evaluation/judge, user review and memory roles. It is instruction-driven, not an autonomous daemon or a guarantee of independent agents. Unsupported hosts use a disclosed sequential fallback.

## Common runtime content

Use `python3 scripts/sync-shared-skills.py` to preview migration of existing skill editions and add `--apply` to back them up and install common copies. Ordinary installation preserves conflicts. Shared skills work through capability discovery; vendor integration references apply only when those tools exist. Re-exporting creates a new snapshot from installed sources: review its content and integrity manifest before synchronization.
