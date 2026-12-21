export function mount(host) {
  const canvas = document.createElement('canvas');
  const caption = document.createElement('p');
  caption.textContent = 'Mint circle at the center of a grid.';
  canvas.setAttribute('aria-hidden', 'true');
  canvas.className = 'aspect-video w-full rounded-md';
  const context = canvas.getContext('2d');
  if (!context) throw new Error('Canvas 2D unavailable');
  host.append(canvas, caption);

  const resize = new ResizeObserver(([{ contentRect: { width, height } }]) => {
    if (width === 0 || height === 0) return;
    const ratio = Math.min(devicePixelRatio, 2);
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    context.fillStyle = '#172b39';
    context.fillRect(0, 0, width, height);
    context.strokeStyle = '#345060';
    context.beginPath();
    for (let x = 16; x < width; x += 24) {
      context.moveTo(x, 0);
      context.lineTo(x, height);
    }
    for (let y = 16; y < height; y += 24) {
      context.moveTo(0, y);
      context.lineTo(width, y);
    }
    context.stroke();
    context.beginPath();
    context.arc(width / 2, height / 2, height / 5, 0, 2 * Math.PI);
    context.fillStyle = '#6ee7b7';
    context.fill();
  });
  resize.observe(canvas);
  return () => resize.disconnect();
}
