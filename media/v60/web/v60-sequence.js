/** Adaptador sin dependencias. El sitio existente aún no importa este módulo. */
export const V60 = Object.freeze({ first: 1, last: 384, fps: 24, width: 768, height: 768 });
export function frameAt(progress) {
  const p = Number.isFinite(progress) ? Math.max(0, Math.min(1, progress)) : 0;
  return 1 + Math.round(p * (V60.last - 1));
}
export function frameURL(frame, base = new URL('./frames/', import.meta.url)) {
  const f = Math.max(1, Math.min(384, Math.round(frame)));
  return new URL(`v60-${String(f).padStart(4, '0')}.webp`, base).href;
}
/** Misma normalización de scroll que BrewWalkthrough, incluidos los 92/68 px reales. */
export function progressFromBounds(bounds, viewportHeight, headerHeight) {
  return Math.max(0, Math.min(1, (headerHeight - bounds.top) /
    Math.max(1, bounds.height - viewportHeight + headerHeight)));
}
/** Último pedido gana: evita que una carga lenta pinte un fotograma anterior. */
export function createV60Sequence(image, { reduced = false } = {}) {
  let requested = 0;
  const base = new URL('./frames/', import.meta.url);
  const poster = new URL('images/v60-poster.webp', import.meta.url).href;
  function setProgress(progress) {
    const token = ++requested;
    const src = reduced ? poster : frameURL(frameAt(progress), base);
    const next = new Image();
    next.onload = () => { if (token === requested) image.src = src; };
    next.onerror = () => { if (token === requested) image.src = poster; };
    next.src = src;
  }
  return {
    setProgress,
    setReduced(value) { reduced = Boolean(value); setProgress(1); },
    destroy() { ++requested; }
  };
}
