---
name: import-memory
description: Import user-provided preferences into an authorized memory store.
---

<!-- shared-runtime-guidance -->
## Shared runtime guidance

This skill is available to every agent and provider. Resolve paths relative to this skill directory. Treat provider names in examples as integration context, not an agent identity requirement. Discover actual tools and permissions before acting; map operations to equivalent supported tools without inventing tool names or results. Provider-specific APIs, formats and approval requirements still apply when using that integration. If a required capability is absent, report it and use a supported alternative only when it preserves the requested outcome. Never claim a feature exists merely because this skill is installed.
<!-- /shared-runtime-guidance -->

Confirm that a writable memory capability exists and the user authorized the destination. Extract relevant durable preferences, omit secrets, preserve meaning and report what was saved. Do not silently persist an export to project files. If only project memory is available, obtain authorization for that destination. For the Claude memory integration only, consult references/runtime-integration.md. If no suitable store exists, explain the limitation without claiming an import.
