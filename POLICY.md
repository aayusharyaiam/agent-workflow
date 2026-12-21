# Shared AI agent workflow

These are Aayush's standing preferences for development projects, websites and apps. Apply them to new and existing projects, regardless of provider or session age. Explicit instructions in the current conversation and host safety/permission rules take precedence. Preserve project-specific requirements; explain an actual conflict instead of discarding either policy.

## Start or resume a project

1. Create new project folders under `~/Working-ly/<project-name>`. Do not create them in `~/Documents`, `~/Desktop`, `/tmp` or directly in the home directory. `/tmp` remains fine for disposable tests/build artifacts. Reuse the requested existing project; never relocate or reinitialize it merely to satisfy this default. Honour a different path when the user explicitly requests one.
2. Use a low-cost setup subagent when the host supports model selection: currently GPT-6 Luna or a supported Claude Haiku-class model, or a comparable economical model from the active provider. Inspect actual model availability; do not invent IDs or silently substitute an expensive model. Keep the selected coding model unchanged.
3. Have the setup worker initialize Git for a new standalone project, add the shared instruction pointer, a suitable `.gitignore`, a factual README and compact project memory. Use `ai-workflow init NAME` for the deterministic scaffold. For an existing checkout, inspect its state and run `ai-workflow adopt PATH` to install the documentation guard while preserving existing hooks. Never stage unrelated user work.
4. Check Graphify and Headroom availability. Use an existing graph before broad searches. Index new source once source exists; an empty starter folder is `pending sources`, not a completed graph. Refresh relevant indexes after structural changes, using a small query budget. Use Headroom through a configured MCP server or verified wrapped session for large observations, retaining original retrieval references. Installing a package alone does not make it active in the current host. If tooling is missing, attempt an ordinary supported setup when available; record the concrete blocker and continue useful work without claiming success. Never request API keys just to build a local code graph.
5. Read the project's compact memory and local instructions, inspect the worktree, then let the user's selected model do coding, debugging, design decisions and validation. Use cheap workers for setup/documentation; do not silently move the main implementation to another model.

## RTK command-output compression

Use RTK (`rtk-ai/rtk`, Rust Token Killer) alongside Graphify and Headroom in every harness that loads this common policy. Graphify locates relevant code; RTK reduces command output before it enters model context; Headroom handles configured context compression/retrieval. None changes the selected coding model or grants permission for an action.

- At session startup, check whether `rtk` is available and verify `rtk --version` and `rtk gain`. Do not install the unrelated Rust Type Kit package just because its binary has the same name. If RTK is absent, record that it is unavailable and use normal tools; do not pretend output was compressed.
- When RTK is available, prefer supported wrappers for human-readable command observations: `rtk git status`, `rtk git diff`, `rtk git log -n 10`, `rtk ls .`, `rtk pytest`, `rtk cargo test`, or `rtk test <command>`. Use the installed version's help to confirm support and flags. Do not double-prefix a command already rewritten by a harness hook.
- Preserve exit codes and inspect the complete relevant errors. For exact patch review, raw stack traces, machine-readable JSON, NUL-delimited Git data, provider IDs/prices, or any omitted detail needed for a decision, use the original output or the installed RTK version's recall/bypass facility. Never feed compressed display output into parsers or treat a summary as proof that every file was examined.
- Automatic rewriting depends on the harness's supported hook/plugin API and a verified global integration. Otherwise explicitly invoke RTK under this common policy. Do not claim every agent automatically rewrites commands merely because instructions or a binary were installed. Check `rtk gain` after actual use; do not present upstream savings estimates as this laptop's measured results.
- Global setup is `bash ~/.config/ai-workflow/setup-rtk.sh` from a normal terminal with GitHub access. It installs the official binary when missing, verifies the correct RTK, backs up global settings, protects shared-policy symlinks, then runs the official `rtk init -g` harness selector. Basic command compression needs no proxy or paid model pipeline. Restart selected harnesses and verify their integrations afterward.

Common-tool setup is restricted to this shared policy and user-level harness configuration. It does not authorize editing, staging, committing or pushing any application repository. Do not sweep `~/Working-ly` or infer a multi-repository push from a single-project request. For Git publication, use an explicit repository allowlist and inspect the entire outgoing commit range, including previously unpushed local commits.

## Git authorship

- Every commit in every project must be authored and committed as Aayush Arya `<aayush10738@gmail.com>`. Check `git config user.name` and `git config user.email` before committing and remove or fix any repo-local identity that names a bot, assistant, project, or placeholder (for example `Krikbuzz Dev <dev@krikbuzz.local>`). Never commit as an AI, bot, or fictional persona.
- Never add `Co-authored-by`, `Signed-off-by`, or other co-author/assistant attribution trailers.
- Rewriting existing history to correct authorship is allowed only when the user explicitly requests it; preserve commit messages, dates, trees, and order, then update the remote with an explicit force-with-lease push.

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

## Coding team orchestration

# Coding team workflow

For development tasks, use this workflow proportionately. A trivial edit does not require six model calls. Respect host permissions and the selected coding model. Never claim independent verification when only the implementer checked the result.

1. Orchestrator: define acceptance criteria, dependencies, file ownership and a bounded task plan. Inspect local instructions, memory and worktree first.
2. Workers: delegate independent implementation tasks in parallel when supported. Use isolated worktrees or disjoint file ownership; integrate sequentially. Use a verified economical worker for setup and documentation, preserving the selected coding model for implementation. Bootstrap Git with ai-workflow; check RTK, Graphify and configured Headroom. Report missing capabilities honestly.
3. Verifier: a separate agent inspects the integrated diff and runs relevant end-to-end checks against the acceptance criteria. Give it raw evidence and access to the result. It must identify failures with reproduction steps. After fixes, rerun affected checks. If delegation is unavailable, label self-review explicitly.
4. Evals and judge: define edge cases from requirements before judging implementation. Cover relevant failure paths, boundaries and regressions. Grade each acceptance criterion PASS, FAIL or UNVERIFIED, with command/result evidence. A separate judge may share the verifier role for small tasks; disclose this. Failed or unverified required criteria block a verified-completion claim. Limit repair loops to three before reporting the blocker.
5. User review: present the integrated result, checks that actually ran and unresolved risks. Do not ask the user to review intermediary worker output. Host-required approvals still apply before protected actions. Never hide blockers in order to present only successes.
6. Memory: after verification, record concrete mistakes, causes, corrections and regression checks in project MEMORY.md. Keep credentials and transcripts out. Keep CLAUDE.md, AGENTS.md and other harness entrypoints short pointers to shared rules and project memory. Do not turn one incident into an unrelated universal rule.

Each delegated task states goal, allowed files, dependencies, acceptance criteria and reporting format. Workers must not commit, push, deploy or contact others unless authorized. Track completion and evidence in project memory; documentation review requirements still apply before commits.

Fallback: if the host has no agents or cannot select the economical model, report the limitation and perform authorized implementation and checks sequentially. Do not invent agent executions, model availability or test results.

## Common skills and rules

All agents use the same canonical skills in ~/.agents/skills and the rules/workflows in ~/.agents/rules and ~/.agents/workflows. Consult relevant rule files explicitly when the host does not load them automatically. Harness directories are discovery adapters, not different skill editions. Provider names in bundled examples do not restrict which agent can use a skill. Discover actual tools; preserve real API requirements and permissions. Consult vendor-specific references only when that integration is present. Report missing capabilities honestly.
