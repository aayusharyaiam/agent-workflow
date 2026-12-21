import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { motion, useReducedMotion } from 'motion/react';
import gsap from 'gsap';

function MotionStudy() {
  const [shifted, setShifted] = useState(false);
  const reduce = useReducedMotion();
  const tile = useRef(null);
  const animate = useRef(null);

  useEffect(() => {
    const media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      const element = tile.current;
      const timeline = gsap.timeline({ paused: true });
      timeline.to(element, { x: 80, duration: 0.3 });
      timeline.to(element, { x: 0, duration: 0.4 });
      animate.current = () => timeline.restart();
      return () => { animate.current = null; };
    });
    return () => media.revert();
  }, []);

  return (
    <div className="grid gap-5 sm:grid-cols-2">
      <div className="rounded-md bg-slate-800 p-4">
        <button type="button" aria-pressed={shifted} onClick={() => setShifted(!shifted)}>Shift with Motion</button>
        <motion.div aria-hidden="true" className="mt-4 size-12 rounded-md bg-emerald-300"
          animate={{ x: shifted && !reduce ? 54 : 0, opacity: shifted ? 0.65 : 1 }}
          transition={reduce ? { duration: 0 } : { type: 'spring', duration: 0.45 }} />
      </div>
      <div className="rounded-md bg-slate-800 p-4">
        <button type="button" disabled={reduce} onClick={() => animate.current?.()}>Play GSAP timeline</button>
        <div ref={tile} aria-hidden="true" className="mt-4 size-12 rounded-md bg-sky-300" />
      </div>
    </div>
  );
}

export function mount(host) {
  const root = createRoot(host);
  root.render(<MotionStudy />);
  return () => root.unmount();
}
