# Shared AI agent workflow

These are Aayush's standing preferences for development projects, websites and apps. Apply them to new and existing projects, regardless of provider or session age. Explicit instructions in the current conversation and host safety/permission rules take precedence. Preserve project-specific requirements; explain an actual conflict instead of discarding either policy.

## Start or resume a project

1. Create new project folders under `~/Working-ly/<project-name>`. Do not create them in `~/Documents`, `~/Desktop`, `/tmp` or directly in the home directory. `/tmp` remains fine for disposable tests/build artifacts. Reuse the requested existing project; never relocate or reinitialize it merely to satisfy this default. Honour a different path when the user explicitly requests one.
2. Use a low-cost setup subagent when the host supports model selection: currently GPT-6 Luna or a supported Claude Haiku-class model, or a comparable economical model from the active provider. Inspect actual model availability; do not invent IDs or silently substitute an expensive model. Keep the selected coding model unchanged.
3. Have the setup worker initialize Git for a new standalone project, add the shared instruction pointer, a suitable `.gitignore`, a factual README and compact project memory. Use `ai-workflow init NAME` for the deterministic scaffold. For an existing checkout, inspect its state and run `ai-workflow adopt PATH` to install the documentation guard while preserving existing hooks. Never stage unrelated user work.
4. Check Graphify and Headroom availability. Use an existing graph before broad searches. Index new source once source exists; an empty starter folder is `pending sources`, not a completed graph. Refresh relevant indexes after structural changes, using a small query budget. Use Headroom through a configured MCP server or verified wrapped session for large observations, retaining original retrieval references. Installing a package alone does not make it active in the current host. If tooling is missing, attempt an ordinary supported setup when available; record the concrete blocker and continue useful work without claiming success. Never request API keys just to build a local code graph.
5. Read the project's compact memory and local instructions, inspect the worktree, then let the user's selected model do coding, debugging, design decisions and validation. Use cheap workers for setup/documentation; do not silently move the main implementation to another model.

## Before every commit

1. Stage only the intended change set. Keep unrelated edits unstaged. Inspect tests, commands and results relevant to that change.
2. Send the SAME low-cost documentation worker used for this project, if still available, the staged changes PLUS all committed changes since the last actual README update. On a new project, review all staged project files. Reuse the project's recorded cheap model/provider in later sessions; if that worker no longer exists, create a replacement with the same economical model when available.
3. The worker reads the current README and the full incremental change range. Update affected setup/run/test commands, features, configuration, architecture and honest limitations. Do not claim tests or live integrations passed without evidence, invent features, copy secrets, or add timestamps/noise merely to manufacture a README diff. Review on every commit; edit the README whenever the changes warrant it. If its content already covers the change, record a verified no-change review instead.
4. The coding agent reviews the proposed README for accuracy. Include the updated README in the SAME commit as the code, avoiding a recursive follow-up documentation commit. Record the review against the current HEAD and exact staged tree; if staging changes afterward, repeat the review.
5. Use `ai-workflow commit -m "..."` to invoke the configured cheap CLI worker and commit, or use the host's native cheap subagent with `ai-workflow context` and `ai-workflow apply-review` before ordinary `git commit`. The local pre-commit guard verifies that review still matches the staged tree. It does not itself launch models or make paid requests.
6. If cheap delegation is unavailable, report that limitation and prepare the context for a supported worker. Do not quietly bill the selected expensive model for the cheap worker's role. Deterministic filesystem/Git operations need no model call. Never bypass the review guard or existing checks just to create a commit.

## Push and reporting

Commit locally when committing is authorized in the task. A general instruction to use this workflow does not authorize committing unrelated existing work. Do not force-push, rewrite shared history, create repositories remotely, or send changes elsewhere implicitly. Push only when the user explicitly requests it or has established a clear standing push instruction for that repository; otherwise leave the commit local. `ai-workflow commit --push` is an explicit opt-in, not a default.

State what changed, which checks actually passed, and material unresolved blockers. Persist decisions and verification in project memory, without full transcripts or credentials. Keep the policy provider-neutral: native agent delegation is preferred; the configurable CLI worker is a fallback for hosts that cannot select a cheap subagent. Instruction files are guidance, not a guarantee that an arbitrary agent honours them; verify host loading and restart an existing session when required.

## Local tools

- Shared source: `~/Working-ly/agent-workflow/POLICY.md`; `~/AGENTS.md` points to it.
- Helper: `ai-workflow --help`; configuration: `~/.config/ai-workflow/config.json`.
- Default inexpensive CLI reviewer: Codex with `gpt-6-luna`; change the command/model in configuration for Claude Haiku or another supported provider. No provider key is stored by this workflow.
- New project: `ai-workflow init project-name`. Existing checkout: `ai-workflow adopt /path/to/project`.
- Normal commit: stage the intended files, then `ai-workflow commit -m "Describe the change"`.
- Native worker: get the context/tree using `ai-workflow context --output /tmp/readme-context.txt`; have the cheap worker write a complete README proposal, inspect it, then run `ai-workflow apply-review --proposal /tmp/README.proposed.md --model MODEL --tree TREE`. Commit normally after approval.
