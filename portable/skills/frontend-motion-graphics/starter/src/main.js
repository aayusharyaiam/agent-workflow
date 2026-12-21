import './style.css';

const examples = {
  canvas: ['Canvas 2D', () => import('./canvas.js')],
  chart: ['SVG chart with D3', () => import('./chart.js')],
  motion: ['React Motion and GSAP', () => import('./motion.jsx')],
  lottie: ['dotLottie', () => import('./lottie.js')],
  pixi: ['PixiJS', () => import('./pixi.js')],
  phaser: ['Phaser', () => import('./phaser.js')],
};

const requested = new URLSearchParams(location.search).get('view');
const view = Object.hasOwn(examples, requested) ? requested : 'canvas';
const [title, load] = examples[view];
document.querySelector(`[data-view="${view}"]`).setAttribute('aria-current', 'page');
document.querySelector('#example-title').textContent = title;
const host = document.querySelector('#study');

try {
  const { mount } = await load();
  const cleanup = await mount(host);
  if (import.meta.hot && cleanup) import.meta.hot.dispose(cleanup);
} catch (error) {
  const message = document.createElement('p');
  message.setAttribute('role', 'status');
  message.textContent = `${title} could not start in this browser.`;
  host.replaceChildren(message);
  console.error(error);
}
