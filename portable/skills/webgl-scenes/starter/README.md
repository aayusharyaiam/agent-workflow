# 3D starter

Copy this directory into a new project. Run `npm ci`, then `npm run dev`. To check the production build, run `npm run build` and `npm run preview`.

Scroll to drive a GLSL uniform and a mesh rotation using GSAP ScrollTrigger. Use the checkboxes to try Drei orbit controls, postprocessing bloom and a Rapier rigid body. Turn off orbit controls to resume native touch scrolling over the canvas. Reduced motion preserves the starting composition and removes the extra scroll distance.

## Load and optimize a local model

With a source GLB you have permission to use, run the pinned CLI against two distinct paths:

```bash
npx --yes --package=@gltf-transform/cli@4.5.1 gltf-transform inspect input.glb
mkdir -p public
npx --yes --package=@gltf-transform/cli@4.5.1 gltf-transform optimize input.glb public/model.glb \
  --compress meshopt --texture-compress webp
```

Inspect the optimized file, compare its material appearance and animations, and serve both model and decoders locally where needed. With the meshopt output above, add the following inside the R3F scene under `<Suspense fallback={null}>`:

```jsx
import { useGLTF } from '@react-three/drei';

function Model() {
  const { scene } = useGLTF(`${import.meta.env.BASE_URL}model.glb`, false, true);
  return <primitive object={scene} />;
}
```

If a project uses Draco instead, use the matching decoder and set its local path explicitly. Keep the original GLB for comparison and avoid manual disposal of cached assets that other views still use.

## Plain Three.js entry point

To use Three.js without React, change the script in `index.html` to `/src/plain.js` and give `#root` a height (e.g. `min-height: 24rem`). A static scene needs only a render at startup and on resize:

```js
import { BoxGeometry, Mesh, MeshStandardMaterial, PerspectiveCamera, Scene, WebGLRenderer } from 'three';
import { DirectionalLight, HemisphereLight } from 'three';

const host = document.querySelector('#root');
const renderer = new WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
host.append(renderer.domElement);
const scene = new Scene();
const camera = new PerspectiveCamera(42, 1, 0.1, 30);
camera.position.set(2, 2, 4);
camera.lookAt(0, 0, 0);
const cube = new Mesh(new BoxGeometry(), new MeshStandardMaterial({ color: 0x5ed3b4 }));
const key = new DirectionalLight(0xffffff, 2);
key.position.set(2, 4, 3);
scene.add(cube, key, new HemisphereLight(0xffffff, 0x283034, 1));

const resize = new ResizeObserver(([{ contentRect: { width, height } }]) => {
  if (width === 0 || height === 0) return;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height, false);
  renderer.domElement.style.width = '100%';
  renderer.domElement.style.height = '100%';
  renderer.render(scene, camera);
});
resize.observe(host);

if (import.meta.hot) import.meta.hot.dispose(() => {
  resize.disconnect();
  cube.geometry.dispose();
  cube.material.dispose();
  renderer.dispose();
  renderer.domElement.remove();
});
```
