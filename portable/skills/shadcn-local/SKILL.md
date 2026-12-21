---
name: shadcn-local
description: Look up and add shadcn/ui components with the pinned OpenCode shadcn MCP and CLI. Use for component discovery, composition, styling, or reviewing registry changes.
---

# shadcn/ui on this setup

1. Look for `components.json` and the project's existing UI directory. Reuse the installed components, primitive library, aliases and semantic theme tokens.
2. Use the `shadcn` MCP to search or view official registry items, for example `view_items_in_registries` with `items: ['@shadcn/button']`. Start with the official registry. Confirm the origin and contents before adding from a project-specific registry.
3. Preview the files and dependency changes from the project root. The machine's pinned CLI is available locally:

   ```bash
   shadcn_cli="$HOME/.config/opencode/mcp-tools/node_modules/.bin/shadcn"
   "$shadcn_cli" add button --dry-run
   ```

4. Apply the reviewed component when requested. Check the local diff and lockfile, then verify the component's behavior, focus, and responsive layout. Provide an accessible name for icon-only buttons and a title for dialogs. Keep existing styles and use the real paths from `components.json`.

Use Context7 for the current component and CLI documentation. Registry additions become project source; inspect updates before replacing customized components.
