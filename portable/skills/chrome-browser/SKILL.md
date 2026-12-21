---
name: chrome-browser
description: Automate a connected browser extension using available tools.
---

<!-- shared-runtime-guidance -->
## Shared runtime guidance

This skill is available to every agent and provider. Resolve paths relative to this skill directory. Treat provider names in examples as integration context, not an agent identity requirement. Discover actual tools and permissions before acting; map operations to equivalent supported tools without inventing tool names or results. Provider-specific APIs, formats and approval requirements still apply when using that integration. If a required capability is absent, report it and use a supported alternative only when it preserves the requested outcome. Never claim a feature exists merely because this skill is installed.
<!-- /shared-runtime-guidance -->

Discover connected browser tools first. Respect existing tabs, permissions and sign-ins. Use the active integration documentation for navigation, screenshots and interaction. For the Claude in Chrome integration only, consult references/runtime-integration.md. If no extension is connected, report that and use another authorized browser capability.
