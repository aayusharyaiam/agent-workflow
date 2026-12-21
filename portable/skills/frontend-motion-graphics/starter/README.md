# 2D graphics starters

Copy this directory into a new project. Run `npm ci`, then `npm run dev`, and choose an example from the navigation. Run `npm run build` for a production version and `npm run preview` to serve it locally.

- Canvas 2D draws on resize with a capped pixel ratio. SVG + D3 draws a bar chart and an HTML data table.
- Motion handles a React state transition; GSAP runs a short user-triggered timeline on a separate element. Try enabling reduced motion.
- dotLottie plays a small bundled JSON animation once and loads the player WASM from the app. Reduced motion shows the still frame.
- PixiJS displays a static scene graph; Phaser displays a scene using its fit-to-parent scaling. Engine libraries load only after their example is selected.
- Tailwind styles the responsive layout, while links and buttons remain standard HTML controls. A graphics canvas has a nearby description so the point of the example stays clear if the renderer fails.
