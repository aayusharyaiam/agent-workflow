import { Application, Graphics } from 'pixi.js';

export async function mount(host) {
  const app = new Application();
  await app.init({ width: 640, height: 360, background: '#172b39', antialias: true, autoStart: false });
  const shapes = new Graphics()
    .circle(290, 180, 84).fill(0x33899f)
    .circle(350, 180, 84).stroke({ width: 6, color: 0x6ee7b7 });
  app.stage.addChild(shapes);
  app.canvas.setAttribute('aria-hidden', 'true');
  app.canvas.className = 'h-auto w-full rounded-md';
  const caption = document.createElement('p');
  caption.textContent = 'Two overlapping circles rendered in PixiJS.';
  host.append(app.canvas, caption);
  app.render();
  return () => app.destroy({ removeView: true }, { children: true });
}
