import React, {useEffect, useRef, useState} from 'react';
import {useI18n} from './i18n.jsx';
import {methods} from './brew-model.js';
import {createRitualSeeker, ritualProgress, ritualStep} from './v60-scroll.js';
import './v60-ritual.css';

const media = `${import.meta.env.BASE_URL}assets/v60/`;

export default function V60Ritual() {
  const {t} = useI18n();
  const trackRef = useRef(null), stageRef = useRef(null), videoRef = useRef(null);
  const [mode, setMode] = useState('auto');
  const [reduced, setReduced] = useState(false);
  const [failed, setFailed] = useState(false);
  const [step, setStep] = useState(0);
  const still = failed || mode === 'still' || (mode === 'auto' && reduced);

  useEffect(() => {
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const update = () => setReduced(preference.matches);
    update();
    preference.addEventListener('change', update);
    return () => preference.removeEventListener('change', update);
  }, []);

  useEffect(() => {
    const track = trackRef.current, stage = stageRef.current, video = videoRef.current;
    const seeker = createRitualSeeker(video);
    let pending = 0, visible = true, previousStep = -1;
    const draw = () => {
      pending = 0;
      if (still) return;
      const bounds = track.getBoundingClientRect();
      const header = document.querySelector('header')?.getBoundingClientRect().height ?? 68;
      const progress = ritualProgress(bounds.top, header, bounds.height, stage.getBoundingClientRect().height);
      seeker.seek(progress);
      const nextStep = ritualStep(progress);
      if (previousStep !== nextStep) { previousStep = nextStep; setStep(nextStep); }
    };
    const schedule = () => { if (!still && visible && !pending) pending = requestAnimationFrame(draw); };
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      if (visible) schedule();
      else { cancelAnimationFrame(pending); pending = 0; }
    }, {rootMargin: '200px'});
    const resize = new ResizeObserver(schedule);
    observer.observe(track); resize.observe(stage); resize.observe(track);
    window.addEventListener('scroll', schedule, {passive: true});
    window.addEventListener('resize', schedule);
    draw();
    return () => {
      cancelAnimationFrame(pending);
      observer.disconnect(); resize.disconnect(); seeker.dispose();
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
    };
  }, [still]);

  const toggle = () => {
    if (failed) { setFailed(false); setMode('animate'); videoRef.current?.load(); }
    else setMode(still ? 'animate' : 'still');
  };

  return <section className="v60-ritual" data-static={String(still)} aria-label={t('Preparación V60 paso a paso', 'V60 step-by-step preparation')}>
    <div className="v60-toolbar">
      <span>{t(...methods.v60.name)} <span aria-hidden="true">·</span> SUEÑOS COFFEE</span>
      <button type="button" className="journey-toggle" aria-pressed={still} onClick={toggle}>
        {failed ? t('REINTENTAR ANIMACIÓN', 'RETRY ANIMATION') : still ? t('ACTIVAR ANIMACIÓN', 'ENABLE MOTION') : t('DESACTIVAR ANIMACIÓN', 'DISABLE MOTION')}
      </button>
    </div>
    <div className="v60-track" ref={trackRef}>
      <div className="v60-stage" ref={stageRef}>
        <div className="v60-film" aria-hidden="true">
          <video ref={videoRef} src={`${media}v60-suenos.mp4`} poster={`${media}v60-inicio.webp`} muted playsInline preload="auto" tabIndex={-1} disablePictureInPicture disableRemotePlayback hidden={still} onError={() => setFailed(true)}/>
          {still && <img className="v60-poster" src={`${media}v60-poster.webp`} alt="" width="768" height="768"/>}
        </div>
        <div className="v60-notes">
          {methods.v60.steps.map((instruction, i) => <article className={`v60-step${!still && step !== i ? ' is-inactive' : ''}`} key={i} aria-current={!still && step === i ? 'step' : undefined}>
            <span className="v60-step-number">0{i + 1} <span aria-hidden="true">/ 04</span></span>
            <h2>{t(instruction[0], instruction[1])}</h2>
            <p>{t(instruction[2], instruction[3])}</p>
          </article>)}
          {!still && <span className="v60-scroll-cue" aria-hidden="true">{t('SIGUE CON EL SCROLL', 'CONTINUE SCROLLING')} <span>↓</span></span>}
        </div>
      </div>
    </div>
  </section>;
}
