import { DotLottie } from '@lottiefiles/dotlottie-web';
import playerWasm from '@lottiefiles/dotlottie-web/dotlottie-player.wasm?url';
import slide from './slide.json';

export function mount(host) {
  const canvas = document.createElement('canvas');
  canvas.width = 640;
  canvas.height = 360;
  canvas.className = 'mb-3 w-full rounded-md bg-slate-800';
  canvas.setAttribute('aria-hidden', 'true');
  const play = document.createElement('button');
  play.type = 'button';
  play.textContent = 'Slide the circle once';
  play.disabled = true;
  const status = document.createElement('p');
  status.textContent = 'Loading animation…';
  status.setAttribute('role', 'status');
  host.append(canvas, play, status);

  DotLottie.setWasmUrl(playerWasm);
  const player = new DotLottie({ canvas, data: JSON.stringify(slide), autoplay: false, loop: false });
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  let loaded = false;
  const update = () => {
    if (media.matches && loaded) player.stop();
    play.disabled = !loaded || media.matches;
    if (loaded) status.textContent = media.matches ? 'Showing a still frame for reduced motion.' : '';
  };

  player.addEventListener('load', () => {
    loaded = true;
    update();
  });
  player.addEventListener('loadError', () => { status.textContent = 'The animation could not be loaded.'; });
  play.addEventListener('click', () => {
    player.stop();
    player.play();
  });
  media.addEventListener('change', update);
  return () => {
    media.removeEventListener('change', update);
    player.destroy();
  };
}
