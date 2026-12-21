---
name: webgl-scenes
description: Build and debug Three.js and React Three Fiber scenes with Drei, GLSL, postprocessing, Rapier physics, glTF assets, and scroll-driven 3D.
---

<!-- shared-runtime-guidance -->
## Shared runtime guidance

This skill is available to every agent and provider. Resolve paths relative to this skill directory. Treat provider names in examples as integration context, not an agent identity requirement. Discover actual tools and permissions before acting; map operations to equivalent supported tools without inventing tool names or results. Provider-specific APIs, formats and approval requirements still apply when using that integration. If a required capability is absent, report it and use a supported alternative only when it preserves the requested outcome. Never claim a feature exists merely because this skill is installed.
<!-- /shared-runtime-guidance -->


# WebGL scenes

- Start from [the Vite starter](starter/README.md) or `~/Working-ly/opencode-webgl-demo`. Build camera, lights and geometry first; add loaded assets and effects after verifying the baseline renderer and frame time.
- In Three.js, match the camera aspect to the canvas, clamp device pixel ratio, and dispose of resources you create. In R3F, use refs and frame delta for per-frame updates. Use demand rendering for idle scenes and `invalidate()` when a control changes the scene.
- Use Drei for camera controls and glTF loading. Keep controls and scene content inside `Canvas`, provide a meaningful DOM fallback, and keep the normal page scroll usable. A canvas needs a sized parent.
- Start postprocessing with one modest effect. Compare GPU cost at mobile resolution; additional render targets and MSAA scale with pixel count. Verify tone mapping and color space with and without the composer.
- Use fixed-step Rapier simulation, simple colliders and separate collision geometry. Set transforms through the physics API for simulated objects. Keep the Three.js, R3F, Drei, Rapier and postprocessing versions on compatible peer ranges.
- Use a uniform for changing GLSL values. Avoid recreating a material each frame; check shader compile logs and distinguish linear light from display colors. Optimize a copy of each GLB, then test its materials, animation clips and decoder availability in the real app.
- Use one scroll timeline to own animation progress. Prefer native document scroll, use GSAP ScrollTrigger for code-driven timelines, and clean up on unmount. Provide a still composition for reduced motion. GSAP replaces the code-driven portion of Theatre; it does not provide Theatre Studio's visual keyframe editor.
