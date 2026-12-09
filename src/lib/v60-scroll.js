export const V60_FPS = 24;
export const V60_FRAMES = 384;
const clamp = value => Number.isFinite(value) ? Math.min(1, Math.max(0, value)) : 0;

export function ritualProgress(top, header, height, stageHeight) {
  return clamp((header - top) / Math.max(1, height - stageHeight));
}

export function ritualFrame(progress) {
  return Math.round(clamp(progress) * (V60_FRAMES - 1));
}

export function ritualStep(progress) {
  return Math.floor(ritualFrame(progress) / 96);
}

export function ritualTextMotion(progress, index, viewportHeight, stageHeight, textHeight) {
  const y = (index - clamp(progress) * 4) * viewportHeight * .8 - textHeight / 2;
  const center = stageHeight * .5 + y + textHeight / 2;
  const edge = Math.max(1, stageHeight * .18);
  return {y, opacity: clamp(Math.min(center / edge, (stageHeight - center) / edge))};
}

// The decoder finishes its current seek, then catches up to the latest scroll.
// No playback, timer or animation loop continues when scrolling stops.
export function createRitualSeeker(video) {
  let targetFrame = 0, disposed = false;
  const flush = () => {
    if (disposed || video.readyState < 1 || video.seeking) return;
    const duration = Number.isFinite(video.duration) ? video.duration : 0;
    if (duration <= 0) return;
    const last = Math.min(V60_FRAMES - 1, Math.max(0, Math.ceil(duration * V60_FPS) - 1));
    const time = Math.min(targetFrame, last) / V60_FPS;
    if (Math.abs(video.currentTime - time) >= 1 / (V60_FPS * 2)) video.currentTime = time;
  };
  const pause = () => video.pause();
  video.addEventListener('loadedmetadata', flush);
  video.addEventListener('loadeddata', flush);
  video.addEventListener('seeked', flush);
  video.addEventListener('play', pause);
  video.pause();
  return {
    seek(progress) { targetFrame = ritualFrame(progress); flush(); },
    dispose() {
      disposed = true;
      video.removeEventListener('loadedmetadata', flush);
      video.removeEventListener('loadeddata', flush);
      video.removeEventListener('seeked', flush);
      video.removeEventListener('play', pause);
      video.pause();
    },
  };
}
