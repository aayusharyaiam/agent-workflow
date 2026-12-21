---
name: coding-team
description: Coordinate coding tasks with parallel workers, independent verification, edge-case evaluation and project memory.
---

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
