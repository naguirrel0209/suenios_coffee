import React, {useEffect, useId, useRef, useState} from 'react';
import {Link} from 'react-router-dom';
import {clamp, journeyFrame, particleFrame} from '../lib/coffee-motion.js';
import {useI18n} from '../context/i18n.jsx';
import '../styles/coffee-journey.css';

const chapters = [
  {number: '01', label: 'ROOTED IN GUATEMALA', title: <>Every ritual begins with <em>origin.</em></>, copy: 'From the volcanic landscapes of Acatenango to the coffee in your hands. A place, a tradition, a story worth knowing.', to: '/origins', link: 'DISCOVER OUR ORIGINS'},
  {number: '02', label: 'THE ART OF PREPARATION', title: <>A little care. A world of <em>character.</em></>, copy: 'Grind, pour, pause. Take your time with the small details that turn a daily habit into something meaningful.', to: '/brew-guide', link: 'FIND YOUR BREW RITUAL'},
  {number: '03', label: 'A MOMENT WITH INTENTION', title: <>From a single bean to your <em>everyday.</em></>, copy: 'Thoughtfully selected coffee. An invitation to slow down. Rooted in Guatemala, shared with intention.', to: '/shop', link: 'EXPLORE OUR COFFEE'},
];
const spanishChapters = [
  {number:'01',label:'CON RAÍCES EN GUATEMALA',title:<>Todo ritual comienza con un <em>origen.</em></>,copy:'Del paisaje volcánico de Acatenango al café en tus manos. Un lugar, una tradición y una historia que vale la pena conocer.',to:'/origins',link:'DESCUBRE NUESTRO ORIGEN'},
  {number:'02',label:'EL ARTE DE LA PREPARACIÓN',title:<>Un poco de cuidado. Un mundo de <em>carácter.</em></>,copy:'Muele, vierte, haz una pausa. Dedica tiempo a los detalles que convierten un hábito diario en un momento significativo.',to:'/brew-guide',link:'ENCUENTRA TU RITUAL'},
  {number:'03',label:'UN MOMENTO CON INTENCIÓN',title:<>De un solo grano a tu <em>día a día.</em></>,copy:'Café seleccionado con cuidado. Una invitación a bajar el ritmo. Con raíces en Guatemala, compartido con intención.',to:'/shop',link:'EXPLORA NUESTRO CAFÉ'},
];

function CoffeeScene() {
  const id = useId().replace(/:/g, '');
  return <svg className="journey-art" viewBox="0 0 600 640" fill="none" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id={`${id}-bean`} x1="205" y1="120" x2="360" y2="350" gradientUnits="userSpaceOnUse"><stop stopColor="color-mix(in srgb, var(--brand-cream) 35%, var(--brand-copper))"/><stop offset=".32" stopColor="color-mix(in srgb, var(--brand-espresso) 30%, var(--brand-copper))"/><stop offset=".7" stopColor="color-mix(in srgb, var(--brand-espresso) 75%, var(--brand-copper))"/><stop offset="1" stopColor="color-mix(in srgb, var(--brand-espresso) 90%, var(--brand-copper))"/></linearGradient>
      <linearGradient id={`${id}-ceramic`} x1="205" y1="430" x2="380" y2="540" gradientUnits="userSpaceOnUse"><stop stopColor="var(--brand-cream)"/><stop offset=".48" stopColor="var(--brand-sand)"/><stop offset="1" stopColor="color-mix(in srgb, var(--brand-espresso) 40%, var(--brand-sand))"/></linearGradient>
      <linearGradient id={`${id}-copper`} x1="215" y1="285" x2="380" y2="390" gradientUnits="userSpaceOnUse"><stop stopColor="color-mix(in srgb, var(--brand-cream) 50%, var(--brand-copper))"/><stop offset=".4" stopColor="var(--brand-copper)"/><stop offset="1" stopColor="color-mix(in srgb, var(--brand-espresso) 50%, var(--brand-copper))"/></linearGradient>
      <radialGradient id={`${id}-coffee`}><stop stopColor="color-mix(in srgb, var(--brand-copper) 85%, var(--brand-coffee-field))"/><stop offset=".75" stopColor="color-mix(in srgb, var(--brand-espresso) 60%, var(--brand-copper))"/><stop offset="1" stopColor="color-mix(in srgb, var(--brand-espresso) 85%, var(--brand-copper))"/></radialGradient>
    </defs>
    <g className="journey-topography" stroke="var(--brand-sand)" strokeWidth=".7" opacity=".12">
      <ellipse cx="300" cy="325" rx="245" ry="265"/><ellipse cx="300" cy="325" rx="217" ry="235"/>
      <path d="M36 435 150 327 211 365 330 209 460 377 566 430M60 456 157 361 212 399 330 254 443 401 541 451"/>
    </g>
    <g data-motion="shadow" className="journey-svg-part"><ellipse cx="300" cy="566" rx="139" ry="15" fill="var(--brand-espresso)"/></g>
    <g data-motion="bean" className="journey-svg-part journey-bean">
      <g data-motion="left" className="journey-svg-part journey-bean-half">
        <path d="M299 116C240 101 196 149 197 228C198 302 238 345 290 337C279 307 294 277 282 244C269 209 308 165 299 116Z" fill={`url(#${id}-bean)`} stroke="color-mix(in srgb, var(--brand-copper) 90%, var(--brand-sand))" strokeWidth="1.2"/>
        <path d="M278 135C251 163 261 191 251 218S252 282 270 312M231 156C214 192 218 249 231 274" stroke="color-mix(in srgb, var(--brand-cream) 55%, var(--brand-copper))" strokeOpacity=".25" strokeWidth="2"/>
        <path d="M297 122C292 161 275 196 285 232S277 297 289 331" stroke="color-mix(in srgb, var(--brand-espresso) 95%, var(--brand-copper))" strokeWidth="5"/>
      </g>
      <g data-motion="right" className="journey-svg-part journey-bean-half">
        <path d="M310 118C359 122 398 166 396 232C394 294 350 340 301 338C286 300 308 273 296 237C283 199 322 163 310 118Z" fill={`url(#${id}-bean)`} stroke="color-mix(in srgb, var(--brand-copper) 90%, var(--brand-sand))" strokeWidth="1.2"/>
        <path d="M327 139C363 168 351 202 368 229S352 292 328 315M383 216L371 252M332 168L346 183" stroke="color-mix(in srgb, var(--brand-cream) 55%, var(--brand-copper))" strokeOpacity=".2" strokeWidth="2"/>
        <path d="M310 124C318 164 285 199 296 235S288 299 302 332" stroke="color-mix(in srgb, var(--brand-cream) 50%, var(--brand-copper))" strokeOpacity=".5" strokeWidth="2"/>
      </g>
    </g>
    <g className="journey-particles">{Array.from({length: 28}, (_, i) => <g key={i} data-particle={i} className="journey-svg-part journey-particle"><ellipse cx="300" cy="225" rx={2 + i % 3} ry={3 + i % 4} fill={i % 3 === 0 ? 'color-mix(in srgb, var(--brand-cream) 45%, var(--brand-copper))' : 'color-mix(in srgb, var(--brand-espresso) 30%, var(--brand-copper))'}/></g>)}</g>
    <g data-motion="dripper" className="journey-svg-part journey-dripper">
      <path d="M375 302C431 288 430 347 368 350" stroke="var(--brand-copper)" strokeWidth="10"/>
      <path d="M211 296H389L322 403H278Z" fill={`url(#${id}-copper)`} stroke="color-mix(in srgb, var(--brand-copper) 55%, var(--brand-sand))"/>
      <path d="M231 307 282 389M255 309 291 392M280 310 300 393M307 310 309 391M336 307 317 390M365 305 326 380" stroke="color-mix(in srgb, var(--brand-espresso) 65%, var(--brand-copper))" strokeOpacity=".35" strokeWidth="3"/>
      <ellipse cx="300" cy="296" rx="89" ry="18" fill="color-mix(in srgb, var(--brand-cream) 60%, var(--brand-copper))"/><ellipse cx="300" cy="297" rx="75" ry="12" fill="color-mix(in srgb, var(--brand-espresso) 65%, var(--brand-copper))"/>
      <path d="M263 404H337" stroke="var(--brand-copper)" strokeWidth="7" strokeLinecap="round"/>
    </g>
    <g data-motion="stream" className="journey-svg-part journey-stream"><path d="M299 407C295 428 305 441 300 465" stroke="color-mix(in srgb, var(--brand-copper) 80%, var(--brand-sand))" strokeWidth="4" strokeLinecap="round"/></g>
    <g data-motion="cup" className="journey-svg-part journey-cup">
      <ellipse cx="300" cy="547" rx="127" ry="20" fill="color-mix(in srgb, var(--brand-espresso) 40%, var(--brand-sand))"/><ellipse cx="300" cy="542" rx="127" ry="20" fill="color-mix(in srgb, var(--brand-sand) 95%, var(--brand-coffee-field))"/>
      <path d="M376 467C443 442 444 520 373 518" stroke="color-mix(in srgb, var(--brand-espresso) 20%, var(--brand-sand))" strokeWidth="15"/>
      <path d="M211 465C211 519 239 543 300 543S389 519 389 465Z" fill={`url(#${id}-ceramic)`}/>
      <ellipse cx="300" cy="465" rx="89" ry="27" fill="color-mix(in srgb, var(--brand-cream) 65%, var(--brand-sand))"/>
      <g data-motion="coffee" className="journey-svg-part journey-coffee"><ellipse cx="300" cy="465" rx="77" ry="20" fill={`url(#${id}-coffee)`}/><ellipse cx="300" cy="465" rx="67" ry="15" stroke="color-mix(in srgb, var(--brand-copper) 55%, var(--brand-sand))" strokeOpacity=".45"/><path d="M267 465C282 450 302 479 330 460" stroke="color-mix(in srgb, var(--brand-cream) 50%, var(--brand-copper))" strokeWidth="2" strokeOpacity=".6"/></g>
      <text x="300" y="515" textAnchor="middle" fill="var(--brand-espresso)" fontSize="11" letterSpacing="4" fontFamily="var(--font-display)" fontWeight="500">SUEÑOS</text>
      <g data-motion="steam" className="journey-svg-part journey-steam" stroke="var(--brand-sand)" strokeWidth="2" strokeLinecap="round"><path d="M276 418C253 390 296 381 277 353M303 411C281 381 327 369 307 334M329 417C311 395 348 380 335 358"/></g>
    </g>
  </svg>;
}

export default function CoffeeJourney() {
  const {t} = useI18n();
  const rootRef = useRef(null);
  const [paused, setPaused] = useState(false);
  useEffect(() => {
    const root = rootRef.current;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const compact = window.matchMedia('(max-width: 700px)');
    const parts = [...root.querySelectorAll('[data-motion]')];
    const particles = [...root.querySelectorAll('[data-particle]')];
    const copies = [...root.querySelectorAll('.journey-chapter')];
    let frame = 0, visible = true;
    const apply = (node, values) => Object.assign(node.style, values);
    const draw = () => {
      frame = 0;
      const isStatic = paused || reduced.matches;
      root.dataset.static = String(isStatic);
      // Read layout once; all subsequent writes affect only transform and opacity.
      const rect = isStatic ? null : root.getBoundingClientRect();
      const viewport = document.documentElement.clientHeight;
      const header = root.ownerDocument.querySelector('header')?.getBoundingClientRect().height ?? (compact.matches ? 68 : 92);
      const progress = isStatic ? 1 : clamp((header - rect.top) / Math.max(1, rect.height - viewport + header));
      const values = journeyFrame(progress, compact.matches);
      parts.forEach(node => apply(node, values[node.dataset.motion]));
      particles.forEach((node, i) => apply(node, isStatic ? {opacity: 0} : particleFrame(progress, i)));
      copies.forEach((node, i) => {
        const distance = Math.abs(progress - i / 2);
        apply(node, isStatic ? {opacity: 1, transform: 'none'} : {opacity: 1 - clamp((distance - .12) / .48) * .58, transform: `translateY(${Math.min(distance, .5) * 18}px)`});
      });
    };
    const schedule = () => {if (visible && !frame) frame = window.requestAnimationFrame(draw);};
    const onScroll = () => {if (!paused && !reduced.matches) schedule();};
    const observer = new IntersectionObserver(([entry]) => {visible = entry.isIntersecting; if (visible) schedule(); else {window.cancelAnimationFrame(frame); frame = 0;}}, {rootMargin: '100px'});
    observer.observe(root);
    const resize = new ResizeObserver(schedule);
    resize.observe(root);
    window.addEventListener('scroll', onScroll, {passive: true});
    window.addEventListener('resize', schedule);
    reduced.addEventListener('change', schedule);
    compact.addEventListener('change', schedule);
    draw();
    return () => {
      window.cancelAnimationFrame(frame);
      observer.disconnect();
      resize.disconnect();
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', schedule);
      reduced.removeEventListener('change', schedule);
      compact.removeEventListener('change', schedule);
    };
  }, [paused]);

  return <section className="coffee-journey" ref={rootRef} aria-label={t('Del origen a tu ritual diario de café','From origin to your daily coffee ritual')}>
    <div className="journey-toolbar"><span className="eyebrow light">{t('EL RITUAL SUEÑOS / DEL GRANO A LA TAZA','THE SUEÑOS RITUAL / FROM BEAN TO CUP')}</span><div><button type="button" className="journey-toggle" aria-pressed={paused} onClick={() => setPaused(value => !value)}>{paused ? t('ACTIVAR ANIMACIÓN','ENABLE MOTION') : t('DESACTIVAR ANIMACIÓN','DISABLE MOTION')}</button><a href="#coffee-collections">{t('EXPLORAR EL MUNDO SUEÑOS','SKIP TO THE SUEÑOS WORLD')} ↓</a></div></div>
    <div className="journey-layout">
      <div className="journey-stage">
        <div className="journey-scene"><CoffeeScene/></div>
        <div className="journey-caption" aria-hidden="true"><span data-motion="originLabel">01 / {t('UN MUNDO DE ORIGEN','A WORLD OF ORIGIN')}</span><span data-motion="brewLabel">02 / {t('EL ARTE DE LA PREPARACIÓN','THE ART OF PREPARATION')}</span><span data-motion="cupLabel">03 / {t('UN MOMENTO QUE VALE LA PENA','A MOMENT WORTH KEEPING')}</span></div>
        <div className="journey-track" aria-hidden="true"><span data-motion="progress"/></div>
      </div>
      <div className="journey-chapters">{t(spanishChapters,chapters).map(chapter => <article className="journey-chapter" key={chapter.number}><span className="journey-number" aria-hidden="true">{chapter.number}</span><span className="eyebrow light">{chapter.label}</span><h2>{chapter.title}</h2><p>{chapter.copy}</p><Link className="text-link" to={chapter.to}>{chapter.link} ↗</Link></article>)}</div>
    </div>
  </section>;
}
