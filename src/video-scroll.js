export const PRESS_FPS = 24;

export function sectionProgress(top, stickyTop, sectionHeight, stageHeight) {
  const travel = Math.max(1, sectionHeight - stageHeight);
  return Math.min(1, Math.max(0, (stickyTop - top) / travel));
}

export function videoTime(progress, duration, fps = PRESS_FPS) {
  if (!Number.isFinite(duration) || duration <= 0) return 0;
  const lastFrame = Math.max(0, Math.ceil(duration * fps) - 1);
  return Math.round(Math.min(1, Math.max(0, progress)) * lastFrame) / fps;
}

// Only one seek at a time: a scroll burst updates the destination instead of
// repeatedly interrupting the decoder. A completed seek catches up to the latest
// destination without playback or a continuous animation loop.
export function createScrollSeeker(video, fps = PRESS_FPS) {
  let target = 0;
  let disposed = false;
  const flush = () => {
    if (disposed || video.readyState < 1 || video.seeking) return;
    if (Math.abs(video.currentTime - target) >= 1 / (fps * 2)) video.currentTime = target;
  };
  const pause = () => video.pause();
  video.addEventListener('seeked', flush);
  video.addEventListener('play', pause);
  video.pause();
  return {
    seek(progress) {target = videoTime(progress, video.duration, fps); flush();},
    dispose() {
      disposed = true;
      video.removeEventListener('seeked', flush);
      video.removeEventListener('play', pause);
      video.pause();
    },
  };
}
