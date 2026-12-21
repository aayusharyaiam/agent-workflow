import React, { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import { Bloom, EffectComposer } from '@react-three/postprocessing';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import './style.css';

gsap.registerPlugin(ScrollTrigger);

const viewingCamera = { position: [4, 2.4, 6], fov: 42 };
const dpr = [1, 1.5];
const FallingBox = lazy(() => import('./FallingBox.jsx'));
const vertexShader = `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;
const fragmentShader = `
  uniform float uProgress;
  varying vec2 vUv;
  void main() {
    float stripe = 0.5 + 0.5 * sin((vUv.x - uProgress) * 48.0);
    vec3 color = mix(vec3(0.03, 0.20, 0.28), vec3(0.23, 0.82, 0.68), stripe);
    gl_FragColor = vec4(color, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

function ScrollKnot({ track }) {
  const knot = useRef(null);
  const [uniforms] = useState(() => ({ uProgress: { value: 0 } }));
  const invalidate = useThree((state) => state.invalidate);

  useEffect(() => {
    const media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.to(uniforms.uProgress, {
        value: 1,
        ease: 'none',
        onUpdate: invalidate,
        scrollTrigger: { trigger: track.current, start: 'top top', end: 'bottom bottom', scrub: true },
      });
      return () => {
        uniforms.uProgress.value = 0;
        invalidate();
      };
    });
    return () => media.revert();
  }, [invalidate, track, uniforms]);

  useFrame(() => { knot.current.rotation.y = uniforms.uProgress.value * Math.PI; });

  return (
    <mesh ref={knot}>
      <torusKnotGeometry args={[0.9, 0.25, 128, 16]} />
      <shaderMaterial uniforms={uniforms} vertexShader={vertexShader} fragmentShader={fragmentShader} />
    </mesh>
  );
}

function App() {
  const track = useRef(null);
  const [physics, setPhysics] = useState(false);
  const [bloom, setBloom] = useState(false);
  const [orbit, setOrbit] = useState(false);

  return (
    <main>
      <h1>WebGL scene starter</h1>
      <p>Scroll to turn a striped torus knot. Try the controls to compare rendering and interaction.</p>
      <div className="controls">
        <label><input type="checkbox" checked={orbit} onChange={(event) => setOrbit(event.target.checked)} /> Drag to orbit</label>
        <label><input type="checkbox" checked={bloom} onChange={(event) => setBloom(event.target.checked)} /> Bloom</label>
        <label><input type="checkbox" checked={physics} onChange={(event) => setPhysics(event.target.checked)} /> Physics drop</label>
      </div>
      <section className="track" ref={track} aria-label="Scroll-controlled knot and optional falling box">
        <div className="stage">
          <Canvas camera={viewingCamera} dpr={dpr} frameloop={physics ? 'always' : 'demand'}
            fallback={<p role="status">This scene needs WebGL 2.</p>}>
            <color attach="background" args={['#132b36']} />
            <ambientLight intensity={0.8} />
            <directionalLight position={[3, 6, 4]} intensity={2.2} />
            <ScrollKnot track={track} />
            <mesh position={[-1.8, 0.3, 0]}>
              <sphereGeometry args={[0.22, 24, 16]} />
              <meshStandardMaterial color="#88f4cf" emissive="#6cf5c4" emissiveIntensity={3} toneMapped={false} />
            </mesh>
            {orbit && <OrbitControls enablePan={false} enableZoom={false} />}
            {physics && <Suspense fallback={null}><FallingBox /></Suspense>}
            {bloom && <EffectComposer multisampling={0}><Bloom intensity={0.65} luminanceThreshold={1} mipmapBlur /></EffectComposer>}
          </Canvas>
        </div>
      </section>
      <p>The scroll timeline is disabled when reduced motion is enabled. Orbit and the physics drop are opt-in.</p>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
