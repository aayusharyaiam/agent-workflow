# Agent workflow memory

User wants one shared policy across agents and projects. New projects belong in ~/Working-ly. Economical workers (GPT-6 Luna or equivalent/Haiku) handle bootstrap and README maintenance; the selected main model handles implementation. Every commit requires README review of staged changes and history since its last actual update. README and code belong in the same commit. Push is separate and opt-in.

Canonical policy: POLICY.md. ~/AGENTS.md and supported global provider files point to it. Thin project pointers were installed in 24 existing Working-ly Git roots, preserving prior instructions. ~/.codex/AGENTS.md could not be created because that directory is read-only; repo-local pointers are the fallback. No global Git hooks or provider model settings were changed.

CLI: scripts/ai-workflow.py, linked as ~/.local/bin/ai-workflow. Configuration: ~/.config/ai-workflow/config.json. Default external cheap runner is codex exec with gpt-6-luna in a read-only sandbox. Commands use an argument array with stdin and an output-file placeholder, so another provider can be configured. Native cheap subagents can use context/apply-review instead. The actual new-project bootstrap was performed by a gpt-6-luna subagent. No external CLI model request is claimed verified.

README review metadata is private to Git metadata and binds current HEAD + staged tree. Restaging invalidates the review. Default hooks are chained; custom hooksPath is preserved and requires explicit integration or the commit helper. Do not write through existing instruction-file symlinks. The helper stages only the reviewed README; callers stage their own intended code. Push is never inferred from a commit request.

Validation: nine integration tests pass, including preservation of symlinked policies; rerun them after implementation changes. Tests use an explicit fake docs runner, with temporary repos and a local bare remote; they do not call a paid provider. Use the same native inexpensive worker for README review before committing this repo.

Graphify is installed and this project's local graph was built, but should be refreshed after final implementation. Headroom CLI 0.46.0 is installed; its MCP SDK is missing, so the MCP server currently fails to start. Offline repair lacked cached dependencies, and normal repair failed due PyPI DNS. Examples are prepared rather than registering a known-broken server. Do not claim automatic compression is active in a hosted session.
