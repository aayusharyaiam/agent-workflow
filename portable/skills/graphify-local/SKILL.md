---
name: graphify-local
description: Build and query local Graphify code graphs for navigation, dependency mapping, and how modules connect. Use when asked to graph an existing project without sending source outside the machine.
---

# Graphify on this machine

Use the packaged `graphifyy` 0.9.127 virtual environment. Pick an explicitly approved source directory or copy only the selected tracked source into a scratch directory. Keep config, `.env*`, `.secrets`, credentials, symlinks, binaries, datasets and dependency trees out of the input. For a repository with mixed files, prefer an allowlist copy to scanning its root.

```bash
/home/aayusharya/.config/opencode/skill-bundles/graphify-local/build-graph ./src ./artifacts/graph
```

The helper runs `extract --code-only` and `cluster-only --no-label` behind `bubblewrap` with networking disabled. It writes `graphify-out/graph.json`, `GRAPH_REPORT.md`, and `graph.html` below the output directory. Open the HTML alongside its local `vis-network.min.js` file. Use a separate output directory per project so caches and old edges stay with their source.

For focused traversal of an existing graph, from a directory containing only the intended output:

```bash
env -i PATH=/usr/bin:/bin HOME=/tmp GRAPHIFY_BACKEND=none \
  /home/aayusharya/.local/share/opencode/graphify-0.9.127/bin/graphify \
  query 'How does StudyScene get rendered?' --seed StudyScene --depth 2 \
  --graph ./graphify-out/graph.json
```

Read `GRAPH_REPORT.md` for the broad architecture. Confirm important edges at the cited `file:line` in the original code: AST graphs miss runtime links and some framework conventions. Graphify's general installer adds a reminder hook and can add project instructions; this setup uses this OpenCode skill for opt-in runs.
