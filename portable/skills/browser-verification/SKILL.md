---
name: browser-verification
description: Test a web project with headless Playwright and Chrome DevTools MCP on this Arch Linux setup. Use to verify UI behavior, responsive layout, console output, screenshots, and actual WebGL hardware rendering.
---

<!-- shared-runtime-guidance -->
## Shared runtime guidance

This skill is available to every agent and provider. Resolve paths relative to this skill directory. Treat provider names in examples as integration context, not an agent identity requirement. Discover actual tools and permissions before acting; map operations to equivalent supported tools without inventing tool names or results. Provider-specific APIs, formats and approval requirements still apply when using that integration. If a required capability is absent, report it and use a supported alternative only when it preserves the requested outcome. Never claim a feature exists merely because this skill is installed.
<!-- /shared-runtime-guidance -->


# Browser verification on Arch

In OpenCode, use Playwright MCP for assertions, input, emulation and screenshots. Use Chrome DevTools MCP for console/network investigation and performance traces. Run `opencode mcp list` from the project if tools are missing.

1. Build the project and serve its preview on loopback. Navigate, then wait for the element or application state you need. Prefer roles, labels and visible text over timing sleeps.
2. Test at representative desktop and mobile sizes (for example 1440×900 and 390×844). For touch/DPR checks use a separate Playwright context with `isMobile`, `hasTouch`, `deviceScaleFactor` and an explicit viewport. Verify keyboard focus, touch activation, overflow, and `reducedMotion: 'reduce'` when there is animation.
3. Capture screenshots with Playwright MCP and a workspace-relative `filename` and `scale: 'css'`. Check `browser_console_messages` with `level: 'warning'` to include warnings and errors. For reproducible automated checks attach console and uncaught-error listeners before navigation.
4. For WebGL, inspect `WEBGL_debug_renderer_info` on the application's actual canvas. Compare it to Chrome's GPU feature status. If WebGL is unavailable or the renderer reports SwiftShader/llvmpipe, report it before continuing. Measure animated frames over a timed window; report viewport, renderer, timing method, and the production bundle size.

The pinned launchers are at `~/.config/opencode/mcp-tools/run`. They use isolated headless profiles and the existing Chrome for Testing binary, with Vulkan/ANGLE GPU flags for this AMD system. If that browser cache changes, update the executable path after checking the replacement. On Arch, use the installed distribution graphics libraries; skip `playwright install-deps`.

Reference: `~/Working-ly/opencode-webgl-demo/scripts/verify.mjs` exercises Playwright MCP and saves four screenshots and `browser-checks.json`. In DevTools MCP, `evaluate_script` on the rendered page can independently inspect the same WebGL renderer.
