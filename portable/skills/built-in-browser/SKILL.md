---
name: built-in-browser
description: Use an available browser pane to inspect pages or previews.
---

<!-- shared-runtime-guidance -->
## Shared runtime guidance

This skill is available to every agent and provider. Resolve paths relative to this skill directory. Treat provider names in examples as integration context, not an agent identity requirement. Discover actual tools and permissions before acting; map operations to equivalent supported tools without inventing tool names or results. Provider-specific APIs, formats and approval requirements still apply when using that integration. If a required capability is absent, report it and use a supported alternative only when it preserves the requested outcome. Never claim a feature exists merely because this skill is installed.
<!-- /shared-runtime-guidance -->

Discover browser tools in the active host. Read pages, navigate and validate results using supported operations. Respect site approvals and sign-in boundaries. If the host exposes the Claude browser integration, consult references/runtime-integration.md for its exact tool semantics. Otherwise use the active browser skill or library and report unsupported pane features.
