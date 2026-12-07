import React, {useEffect, useId, useRef, useState} from 'react';
import {useI18n} from './i18n.jsx';
import {methods} from './brew-model.js';
import {createScrollSeeker, sectionProgress} from './video-scroll.js';
import './french-press-video.css';

const VIDEO = '/video/prensa-francesa-preview.mp4';
const FIRST = '/video/prensa-francesa-inicio.webp';
const STILL = '/video/prensa-francesa-servida.webp';
const chapters = [
  ['Baja el émbolo', 'Lower the plunger', 'Presiona despacio, sin forzarlo.', 'Press slowly, without forcing it.'],
  ['Sirve con intención', 'Pour with intention', 'Inclina la prensa y vierte el café en la taza.', 'Tilt the press and pour the coffee into the cup.'],
  ['Disfruta tu taza', 'Enjoy your cup', 'Vuelve a colocar la prensa vertical. Tu café está servido.', 'Return the press upright. Your coffee is ready.'],
];

export default function FrenchPressVideo() {
  const {t} = useI18n();
  const recipeId = useId();
  const timelineRef = useRef(null);
  const stageRef = useRef(null);
  const videoRef = useRef(null);
  const [reduced, setReduced] = useState(null);
  const [paused, setPaused] = useState(false);
  const [failed, setFailed] = useState(false);
  const staticMode = reduced !== false || paused || failed;

  useEffect(() => {
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const update = () => setReduced(preference.matches);
    update();
    preference.addEventListener('change', update);
    return () => preference.removeEventListener('change', update);
  }, []);

  useEffect(() => {
    if (staticMode) return;
    const timeline = timelineRef.current, stage = stageRef.current, video = videoRef.current;
    const seeker = createScrollSeeker(video);
    const chapterNodes = [...stage.querySelectorAll('[data-press-chapter]')];
    let pending = 0;
    const draw = () => {
      pending = 0;
      const bounds = timeline.getBoundingClientRect();
      const stickyTop = parseFloat(getComputedStyle(stage).top) || 0;
      const progress = sectionProgress(bounds.top, stickyTop, bounds.height, stage.getBoundingClientRect().height);
      timeline.dataset.progress = progress.toFixed(4);
      stage.style.setProperty('--press-progress', progress);
      const chapter = progress < .32 ? 0 : progress < .76 ? 1 : 2;
      chapterNodes.forEach((node, index) => {
        if (index === chapter) node.setAttribute('aria-current', 'step');
        else node.removeAttribute('aria-current');
      });
      seeker.seek(progress);
    };
    const schedule = () => {if (!pending) pending = requestAnimationFrame(draw);};
    const resize = new ResizeObserver(schedule);
    resize.observe(timeline); resize.observe(stage);
    video.addEventListener('loadedmetadata', schedule);
    video.addEventListener('loadeddata', schedule);
    window.addEventListener('scroll', schedule, {passive: true});
    window.addEventListener('resize', schedule);
    draw();
    return () => {
      cancelAnimationFrame(pending);
      resize.disconnect();
      video.removeEventListener('loadedmetadata', schedule);
      video.removeEventListener('loadeddata', schedule);
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
      seeker.dispose();
    };
  }, [staticMode]);

  return <section id="prensa-francesa" className="french-press-walkthrough" data-static={staticMode} aria-label={t('Prensa francesa: del émbolo a la taza', 'French press: from plunger to cup')}>
    <div className="brew-walk-toolbar">
      <span className="eyebrow light">{t('PRENSA FRANCESA · SIGUE EL RITUAL', 'FRENCH PRESS · FOLLOW THE RITUAL')}</span>
      <div className="press-tools"><a href={`#${recipeId}`}>{t('Ir a la receta', 'Skip to recipe')}</a><button className="journey-toggle" type="button" disabled={reduced === true || failed} aria-pressed={staticMode} onClick={() => setPaused(value => !value)}>{reduced === true || failed ? t('IMAGEN FIJA', 'STILL IMAGE') : paused ? t('ACTIVAR ANIMACIÓN', 'ENABLE MOTION') : t('DESACTIVAR ANIMACIÓN', 'DISABLE MOTION')}</button></div>
    </div>
    <div ref={timelineRef} className="press-timeline">
      <div ref={stageRef} className="press-stage">
        <div className="press-media">
          {staticMode ? <img src={STILL} width="1280" height="720" alt={t('Prensa francesa de vidrio y cobre junto a una taza de café servida', 'Glass and copper French press beside a freshly served cup of coffee')}/> : <video ref={videoRef} src={VIDEO} poster={FIRST} width="1280" height="720" preload="auto" muted playsInline onError={() => setFailed(true)} aria-label={t('El émbolo baja y la prensa vierte café en la taza; avanza o retrocede al desplazarte', 'The plunger lowers and the press pours coffee into the cup; scroll down or up to move through the video')}/>}
        </div>
        <div className="press-narrative"><span className="eyebrow light">{t('DEL ÉMBOLO A LA TAZA', 'FROM PLUNGER TO CUP')}</span><ol className="press-chapters">{chapters.map(([es,en,copyEs,copyEn], index) => <li data-press-chapter key={en} aria-current={staticMode && index === 2 ? 'step' : undefined}><h2>{t(es,en)}</h2><p>{t(copyEs,copyEn)}</p></li>)}</ol><p className="press-scroll-hint">{staticMode ? t('Un momento para disfrutar.', 'A moment to enjoy.') : t('Baja para avanzar. Sube para volver.', 'Scroll down to advance. Scroll up to go back.')}</p><div className="press-progress" aria-hidden="true"/></div>
      </div>
    </div>
    <div id={recipeId} className="press-recipe"><h2>{t('Tu receta, paso a paso', 'Your recipe, step by step')}</h2><ol>{methods.french.steps.map(([es,en,copyEs,copyEn]) => <li key={en}><h3>{t(es,en)}</h3><p>{t(copyEs,copyEn)}</p></li>)}</ol></div>
  </section>;
}
