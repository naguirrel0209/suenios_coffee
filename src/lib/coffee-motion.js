// A reversible, deterministic timeline. All distances use the SVG's own coordinates.
export const clamp = value => Math.min(1, Math.max(0, value));
const ease = (p, from, to) => {
  const t = clamp((p - from) / (to - from));
  return t * t * (3 - 2 * t);
};

export function journeyFrame(progress, compact = false) {
  const p = clamp(progress);
  const opening = ease(p, .12, .34);
  const beanExit = ease(p, .3, .52);
  const brewing = ease(p, .35, .55);
  const finish = ease(p, .7, .94);
  const spread = compact ? 62 : 94;
  return {
    bean: {transform: `translate(0px, ${-70 * opening}px) rotate(${-12 + 12 * opening}deg) scale(${1 - .22 * beanExit})`, opacity: 1 - beanExit},
    left: {transform: `translate(${-spread * opening}px, 0px) rotate(${-24 * opening}deg)`},
    right: {transform: `translate(${spread * opening}px, 0px) rotate(${24 * opening}deg)`},
    dripper: {transform: `translate(0px, ${60 * (1 - brewing) - 110 * finish}px) scale(${.86 + .14 * brewing})`, opacity: brewing * (1 - finish)},
    stream: {transform: `scaleY(${ease(p, .43, .56)})`, opacity: ease(p, .43, .5) * (1 - ease(p, .76, .86))},
    cup: {transform: `translate(0px, ${45 * (1 - brewing) - 108 * finish}px) scale(${.84 + .16 * finish})`, opacity: ease(p, .39, .55)},
    coffee: {transform: `scale(${.65 + .35 * ease(p, .5, .87)})`, opacity: ease(p, .5, .75)},
    steam: {transform: `translate(0px, ${14 * (1 - finish)}px)`, opacity: finish * .7},
    shadow: {transform: `scaleX(${1 - .28 * opening + .28 * finish})`, opacity: .28 + .3 * finish},
    originLabel: {opacity: 1 - ease(p, .23, .38)},
    brewLabel: {opacity: ease(p, .29, .43) * (1 - ease(p, .68, .8))},
    cupLabel: {opacity: ease(p, .76, .9)},
    progress: {transform: `scaleX(${p})`},
  };
}

// No randomness during render or hydration; the same grain follows the same path backwards.
export function particleFrame(progress, index) {
  const start = .16 + (index % 7) * .022;
  const t = clamp((progress - start) / .3);
  const angle = index * 2.399963;
  const radius = 24 + (index % 5) * 14;
  const gathering = ease(t, .25, 1);
  return {
    transform: `translate(${Math.cos(angle) * radius * Math.sin(t * Math.PI) * (1 - gathering * .7)}px, ${-92 + 285 * t}px) rotate(${index * 37 + t * 150}deg) scale(${.5 + Math.sin(t * Math.PI) * .7})`,
    opacity: ease(t, 0, .16) * (1 - ease(t, .72, 1)),
  };
}
