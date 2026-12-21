import Phaser from 'phaser';

class MarkerScene extends Phaser.Scene {
  create() {
    this.game.canvas.setAttribute('aria-hidden', 'true');
    this.add.rectangle(320, 180, 232, 140, 0x346076);
    this.add.circle(320, 180, 45, 0x6ee7b7);
  }
}

export function mount(host) {
  const stage = document.createElement('div');
  stage.className = 'aspect-video w-full overflow-hidden rounded-md';
  const caption = document.createElement('p');
  caption.textContent = 'A mint marker centered in a Phaser scene.';
  host.append(stage, caption);
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent: stage,
    backgroundColor: '#172b39',
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH, width: 640, height: 360 },
    scene: MarkerScene,
  });
  return () => game.destroy(true);
}
