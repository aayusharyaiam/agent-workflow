# Agent Workflow

A provider-neutral workflow for AI-assisted development in projects under `~/Working-ly`. It keeps shared policy and documentation in one standalone repository, uses a low-cost model for bootstrap and README review, and leaves implementation to the coding model selected for each task.

## Install

From this repository, run:

```sh
python3 scripts/install-instructions.py
```

This installs the `ai-workflow` command and shared instruction pointers where writable, records installation status under `~/.config/ai-workflow/`, and adds project-level pointers to existing Git roots under `~/Working-ly`. Existing instruction content is preserved. The current installation could not create `~/.codex/AGENTS.md` because that location is read-only; project pointers provide the fallback. No global Git hooks or provider model settings are changed.

## Use

```sh
ai-workflow init NAME
ai-workflow adopt /path/to/existing/repository
ai-workflow memory --repo /path/to/repository
ai-workflow docs --repo /path/to/repository
ai-workflow commit --repo /path/to/repository -m "Describe the change"
```

`init` creates a new standalone project under `~/Working-ly`, with Git, policy pointers, a README, memory, and ignore rules. `adopt` installs the documentation guard in an existing checkout while preserving existing hooks; a custom `core.hooksPath` is left intact. `memory` refreshes the local Graphify index when available, prepares Headroom configuration when its SDK is usable, and records tooling status. It does not automatically rewrite `MEMORY.md`. `docs` prepares a review using the configured economical CLI worker. `commit` runs that review and the guard before making a local commit. Add `--push` only when a push is explicitly intended.

For a native low-cost subagent review, stage intended code changes first, then run:

```sh
ai-workflow context --repo /path/to/repository --output /tmp/readme-context.txt
# Have the selected economical worker return a complete README proposal.
# Inspect the proposal before applying it.
ai-workflow apply-review --repo /path/to/repository --proposal /tmp/README.proposed.md --model gpt-6-luna --tree TREE
git -C /path/to/repository commit -m "Describe the change"
```

Replace `TREE` with the exact staged tree reported by `context`. That snapshot detects index changes while the review is prepared. `apply-review` stages the README proposal and records review state bound to HEAD and the final staged tree. Do not stage anything else after applying the review; if the index changes, repeat the review. The guard checks the review but does not invoke a model. The external runner defaults to `codex exec` with `gpt-6-luna` and can be configured; tests used fake runners, so no live provider request is claimed.

## Documentation rule

Review the staged changes together with every commit since the last actual README update. Update the README in the same commit when those changes make it stale; otherwise record a verified no-change review. Keep setup, behavior, configuration, tests, architecture, and known limitations factual. Never claim a tool ran or a check passed without evidence.

## Tool status and limits

Graphify is installed and the project's local code index was built; refresh it after implementation changes. Headroom CLI 0.46.0 is installed, but its MCP SDK is missing. Offline repair lacked cached dependencies and online repair was blocked by PyPI DNS, so Headroom MCP compression is not active. Example MCP configurations are provided, but the server must be repaired and verified before use. Package or CLI availability alone does not mean a capability is active in a host session.

The implementation's nine integration tests pass, and Python compilation passes. Tests exercise Git review enforcement, staged-tree invalidation, hook chaining and provider runner behavior with a fake runner; they do not verify a paid/live provider call.

Push is never inferred from a commit request. Keep local work local unless the user explicitly requests a push.
