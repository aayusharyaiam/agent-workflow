---
name: frontend-motion-graphics
description: Build responsive, accessible 2D graphics and animation with Canvas 2D, SVG, D3, GSAP, Motion, dotLottie, PixiJS, Phaser, and Tailwind.
---

# 2D graphics and motion

Use [the runnable Vite starter](starter/README.md) to compare the tools before adding a dependency to an app.

| Use | Pitfall to check |
| --- | --- |
| SVG for small vector art; D3 for scales and data-driven charts | Provide the values as text or a table. Use `viewBox` and assign one owner to the SVG DOM. |
| Canvas 2D for custom drawing | Resize the backing store for pixel ratio and preserve the CSS aspect ratio. Keep text and controls in semantic HTML. |
| Motion for React UI state; GSAP for choreography and scroll | Animate transform and opacity when possible. Honor reduced motion and revert on unmount. Avoid two engines writing the same property. |
| dotLottie Web for designer-authored animation | Serve the asset and WASM locally, test the first frame and load errors, and make playback controllable. |
| PixiJS for scene-graph rendering; Phaser for game scenes and input | Pixi v8 initializes asynchronously. Choose one engine per canvas, cap GPU cost, and destroy the app or game when leaving the view. |
| Tailwind for layout and visual styles | Start with narrow screens, use responsive variants progressively, and keep visible focus. Keep class names statically discoverable. |

Use native buttons and links, visible labels and keyboard focus, tap-friendly controls, adequate contrast, and a text alternative for meaningful imagery. Check the narrow viewport and `prefers-reduced-motion` in the browser; stop decorative loops when they are off screen or paused.
