// Adaptador opcional: acepta el progreso normalizado que ya calcula BrewWalkthrough.
export const FPS = 24;
export const FRAME_COUNT = 576;
const clamp = p => Number.isFinite(p) ? Math.min(1, Math.max(0, p)) : 0;
export const frameForProgress = p => 1 + Math.round(clamp(p) * (FRAME_COUNT - 1));
export const stepForProgress = p => Math.floor((frameForProgress(p) - 1) / 144);
export const timeForProgress = p => (frameForProgress(p) - 1) / FPS;

// Solo carga una imagen a la vez; si cambia el scroll, dibuja la petición más reciente.
// `base` apunta a la carpeta web/. El llamador gestiona reduced motion y accesibilidad.
export function createEspressoSequence(canvas, base = './') {
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D no disponible');
  canvas.width = 768; canvas.height = 768;
  let desired = 1, shown = 0, loading = false, disposed = false, failed = false;
  const url = frame => `${base}frames/espresso-${String(frame).padStart(4, '0')}.webp`;
  const draw = () => {
    if (disposed || loading || failed || desired === shown) return;
    const requested = desired, img = new Image();
    loading = true;
    img.onload = () => {
      loading = false;
      if (disposed) return;
      if (requested === desired) { ctx.drawImage(img, 0, 0); shown = requested; }
      draw();
    };
    img.onerror = () => {
      loading = false;
      if (disposed) return;
      failed = true;
      const poster = new Image();
      poster.onload = () => { if (!disposed) ctx.drawImage(poster, 0, 0); };
      poster.src = `${base}images/espresso-poster.webp`;
    };
    img.src = url(requested);
  };
  return {
    seek(progress) { desired = frameForProgress(progress); draw(); },
    still() { desired = FRAME_COUNT; draw(); },
    dispose() { disposed = true; },
  };
}

// Alternativa MP4: adaptar el controlador de V60 con estos límites (576 / 24).
export function createEspressoVideoSeeker(video) {
  let desired = 0, disposed = false;
  const flush = () => {
    if (disposed || video.readyState < 1 || video.seeking || !Number.isFinite(video.duration)) return;
    const last = Math.max(0, Math.min((FRAME_COUNT - 1) / FPS, video.duration - 1 / FPS));
    const time = Math.min(desired, last);
    if (Math.abs(video.currentTime - time) >= 1 / (FPS * 2)) video.currentTime = time;
  };
  const pause = () => video.pause();
  for (const event of ['loadedmetadata', 'loadeddata', 'seeked']) video.addEventListener(event, flush);
  video.addEventListener('play', pause); video.pause();
  return {
    seek(progress) { desired = timeForProgress(progress); flush(); },
    dispose() {
      disposed = true;
      for (const event of ['loadedmetadata', 'loadeddata', 'seeked']) video.removeEventListener(event, flush);
      video.removeEventListener('play', pause); video.pause();
    },
  };
}
