import React, {useEffect, useId, useRef, useState} from 'react';
import {Link} from 'react-router-dom';
import {useI18n} from '../context/i18n.jsx';
import {methods, calculateRecipe, brewFrame} from '../lib/brew-model.js';
import V60Ritual from '../components/V60Ritual.jsx';
import '../styles/brew-guide.css';

function Kettle({fill}) {
  return <g data-brew="kettle" className="brew-part brew-kettle">
    <path d="M144 128C77 103 74 199 137 186" stroke="color-mix(in srgb, var(--brand-espresso) 35%, var(--brand-sand))" strokeWidth="12"/>
    <path d="M140 108H225L243 200Q180 224 122 200Z" fill={fill} stroke="color-mix(in srgb, var(--brand-copper) 10%, var(--brand-sand))"/>
    <path d="M224 167Q266 165 262 120Q269 105 283 124" stroke="color-mix(in srgb, var(--brand-copper) 35%, var(--brand-sand))" strokeWidth="10" strokeLinecap="round"/>
    <path d="M137 108H225M178 91V105" stroke="var(--brand-sand)" strokeWidth="9" strokeLinecap="round"/>
  </g>;
}

function Cup({fill, small = false}) {
  return <g transform={small ? 'translate(245 195) scale(.65)' : undefined}>
    <ellipse cx="340" cy="508" rx="104" ry="15" fill="color-mix(in srgb, var(--brand-espresso) 25%, var(--brand-sand))"/>
    <path d="M403 431C463 409 462 479 402 475" stroke="color-mix(in srgb, var(--brand-espresso) 20%, var(--brand-sand))" strokeWidth="13"/>
    <path d="M266 431Q266 500 340 500Q414 500 414 431Z" fill={fill}/>
    <ellipse cx="340" cy="431" rx="74" ry="22" fill="color-mix(in srgb, var(--brand-cream) 95%, var(--brand-copper))"/>
    <g data-brew="coffee" className="brew-part brew-coffee"><ellipse cx="340" cy="431" rx="63" ry="15" fill="color-mix(in srgb, var(--brand-espresso) 35%, var(--brand-copper))"/><path d="M298 431Q320 414 340 430T384 429" stroke="color-mix(in srgb, var(--brand-cream) 45%, var(--brand-copper))" strokeWidth="2"/></g>
    <text x="340" y="476" textAnchor="middle" fill="var(--brand-espresso)" fontFamily="var(--font-display)" fontWeight="500" fontSize="10" letterSpacing="3">SUEÑOS</text>
    <g data-brew="steam" className="brew-part brew-steam" stroke="var(--brand-sand)" strokeWidth="2" strokeLinecap="round"><path d="M322 391C304 370 338 358 323 338M345 389C328 367 367 354 347 328M368 393C353 373 383 364 369 344"/></g>
  </g>;
}

function BrewScene({method}) {
  const id = useId().replace(/:/g,'');
  const metal = `url(#${id}-metal)`, ceramic = `url(#${id}-ceramic)`;
  return <svg viewBox="0 0 600 600" className="brew-art" aria-hidden="true" focusable="false" fill="none">
    <defs>
      <linearGradient id={`${id}-metal`} x1="150" y1="120" x2="390" y2="400" gradientUnits="userSpaceOnUse"><stop stopColor="color-mix(in srgb, var(--brand-cream) 70%, var(--brand-copper))"/><stop offset=".5" stopColor="color-mix(in srgb, var(--brand-espresso) 45%, var(--brand-sand))"/><stop offset="1" stopColor="color-mix(in srgb, var(--brand-espresso) 75%, var(--brand-sand))"/></linearGradient>
      <linearGradient id={`${id}-ceramic`} x1="270" y1="430" x2="420" y2="505" gradientUnits="userSpaceOnUse"><stop stopColor="var(--brand-cream)"/><stop offset="1" stopColor="color-mix(in srgb, var(--brand-espresso) 30%, var(--brand-sand))"/></linearGradient>
      <clipPath id={`${id}-glass`}><rect x="230" y="245" width="142" height="225" rx="18"/></clipPath>
    </defs>
    <circle cx="300" cy="305" r="238" stroke="var(--brand-sand)" strokeOpacity=".13"/>
    <circle cx="300" cy="305" r="215" stroke="var(--brand-sand)" strokeOpacity=".06"/>
    <ellipse cx="310" cy="537" rx="167" ry="14" fill="var(--brand-espresso)"/>
    {method === 'v60' && <>
      <Kettle fill={metal}/>
      <g data-brew="stream" className="brew-part brew-pour"><path d="M283 127Q315 163 340 246" stroke="var(--brand-sand)" strokeWidth="4" strokeLinecap="round"/></g>
      <path d="M408 255C467 236 457 300 398 300" stroke="var(--brand-copper)" strokeWidth="10"/>
      <path d="M248 250H432L360 363H320Z" fill={metal} stroke="color-mix(in srgb, var(--brand-cream) 40%, var(--brand-copper))"/>
      <path d="M270 264 325 351M300 266 334 353M332 266 342 353M365 266 351 350M401 261 360 349" stroke="color-mix(in srgb, var(--brand-cream) 55%, var(--brand-copper))" strokeOpacity=".35" strokeWidth="3"/>
      <ellipse cx="340" cy="250" rx="92" ry="20" fill="color-mix(in srgb, var(--brand-copper) 15%, var(--brand-sand))"/><ellipse cx="340" cy="250" rx="78" ry="13" fill="color-mix(in srgb, var(--brand-espresso) 60%, var(--brand-copper))"/>
      <g data-brew="bloom" className="brew-part brew-bloom"><ellipse cx="340" cy="249" rx="61" ry="10" fill="color-mix(in srgb, var(--brand-cream) 5%, var(--brand-copper))"/><ellipse cx="325" cy="247" rx="17" ry="4" stroke="color-mix(in srgb, var(--brand-copper) 35%, var(--brand-sand))"/></g>
      <path d="M306 365H373" stroke="var(--brand-copper)" strokeWidth="6" strokeLinecap="round"/>
      <g data-brew="drip" className="brew-part brew-drip"><path d="M340 368V424" stroke="color-mix(in srgb, var(--brand-copper) 90%, var(--brand-sand))" strokeWidth="4" strokeLinecap="round"/></g>
      <Cup fill={ceramic}/>
    </>}
    {method === 'french' && <>
      <Kettle fill={metal}/>
      <g data-brew="stream" className="brew-part brew-pour"><path d="M283 127Q306 161 305 272" stroke="var(--brand-sand)" strokeWidth="4" strokeLinecap="round"/></g>
      <path d="M381 268C461 235 464 419 380 403" stroke="color-mix(in srgb, var(--brand-espresso) 40%, var(--brand-sand))" strokeWidth="15"/>
      <rect x="222" y="236" width="158" height="241" rx="20" fill="color-mix(in srgb, var(--brand-cream) 95%, var(--brand-espresso))" fillOpacity=".08" stroke="color-mix(in srgb, var(--brand-espresso) 20%, var(--brand-sand))" strokeWidth="3"/>
      <g clipPath={`url(#${id}-glass)`}>
        <g data-brew="water" className="brew-part brew-water"><rect x="230" y="268" width="142" height="204" fill="color-mix(in srgb, var(--brand-espresso) 30%, var(--brand-copper))"/><ellipse cx="301" cy="268" rx="71" ry="8" fill="color-mix(in srgb, var(--brand-copper) 65%, var(--brand-sand))"/></g>
        <g data-brew="grounds" className="brew-part brew-grounds">{Array.from({length:20},(_,i)=><circle key={i} cx={244+(i*31)%116} cy={419+(i*13)%36} r={2+i%3} fill="color-mix(in srgb, var(--brand-espresso) 80%, var(--brand-copper))"/>)}</g>
      </g>
      <path d="M238 253V446" stroke="var(--brand-cream)" strokeOpacity=".3" strokeWidth="5"/>
      <g data-brew="plunger" className="brew-part"><path d="M301 128V319" stroke="var(--brand-sand)" strokeWidth="5"/><ellipse cx="301" cy="321" rx="73" ry="10" fill={metal}/><rect x="277" y="116" width="48" height="15" rx="7" fill="var(--brand-copper)"/></g>
      <path d="M223 235Q300 210 381 235" stroke="color-mix(in srgb, var(--brand-espresso) 40%, var(--brand-sand))" strokeWidth="12"/><rect x="220" y="472" width="162" height="16" rx="6" fill={metal}/>
      <g data-brew="serve" className="brew-part brew-serve"><Cup fill={ceramic} small/></g>
    </>}
    {method === 'espresso' && <>
      <path d="M160 157Q160 136 183 136H410Q430 136 430 157V430H160Z" fill="color-mix(in srgb, var(--brand-espresso) 35%, var(--brand-coffee-field))" stroke="color-mix(in srgb, var(--brand-cream) 45%, var(--brand-espresso))"/>
      <path d="M160 168H430V267H160Z" fill={metal}/>
      <circle cx="363" cy="215" r="22" fill="color-mix(in srgb, var(--brand-cream) 55%, var(--brand-sand))"/><path d="M363 215 374 201" stroke="var(--brand-espresso)" strokeWidth="3"/><circle cx="217" cy="215" r="9" stroke="color-mix(in srgb, var(--brand-cream) 75%, var(--brand-copper))" strokeWidth="2"/>
      <path d="M286 267H365V302H286Z" fill="color-mix(in srgb, var(--brand-espresso) 55%, var(--brand-sand))"/><path d="M411 286 423 366" stroke="color-mix(in srgb, var(--brand-espresso) 15%, var(--brand-sand))" strokeWidth="6"/>
      <g data-brew="portafilter" className="brew-part brew-portafilter"><path d="M293 305H366L355 329H305Z" fill={metal}/><path d="M294 315H218" stroke="var(--brand-espresso)" strokeWidth="15" strokeLinecap="round"/><ellipse cx="329" cy="305" rx="37" ry="8" fill="color-mix(in srgb, var(--brand-espresso) 50%, var(--brand-copper))"/></g>
      <g data-brew="tamper" className="brew-part"><path d="M330 216V250" stroke="color-mix(in srgb, var(--brand-copper) 35%, var(--brand-sand))" strokeWidth="12"/><ellipse cx="330" cy="254" rx="30" ry="8" fill="color-mix(in srgb, var(--brand-cream) 65%, var(--brand-copper))"/><rect x="314" y="201" width="32" height="21" rx="8" fill="var(--brand-espresso)"/></g>
      <g data-brew="stream" className="brew-part brew-espresso-stream"><path d="M321 330Q317 365 323 412M338 330Q342 365 336 412" stroke="color-mix(in srgb, var(--brand-cream) 15%, var(--brand-copper))" strokeWidth="3" strokeLinecap="round"/></g>
      <Cup fill={ceramic}/>
      <path d="M159 511H433V525H159Z" fill={metal}/>
      <path d="M184 515H407" stroke="color-mix(in srgb, var(--brand-copper) 30%, var(--brand-coffee-field))" strokeDasharray="3 8" strokeWidth="3"/>
    </>}
  </svg>;
}

function BrewWalkthrough({method}) {
  const {t} = useI18n();
  const rootRef = useRef(null);
  const [paused, setPaused] = useState(false);
  useEffect(() => {
    const root = rootRef.current;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const compact = window.matchMedia('(max-width: 700px)');
    const parts = [...root.querySelectorAll('[data-brew]')];
    let pending = 0, visible = true;
    const draw = () => {
      pending = 0;
      const staticMode = paused || reduced.matches;
      root.dataset.static = String(staticMode);
      const bounds = staticMode ? null : root.getBoundingClientRect();
      const header = root.ownerDocument.querySelector('header')?.getBoundingClientRect().height ?? (compact.matches ? 68 : 92);
      const progress = staticMode ? 1 : Math.max(0, Math.min(1, (header-bounds.top)/Math.max(1,bounds.height-document.documentElement.clientHeight+header)));
      const values = brewFrame(method,progress);
      parts.forEach(node => {
        const value = values[node.dataset.brew];
        if(value) Object.assign(node.style,value);
        else if(node.dataset.brew === 'coffee') Object.assign(node.style,{opacity:staticMode?1:progress,transform:'none'});
      });
    };
    const schedule = () => {if(visible&&!pending) pending=requestAnimationFrame(draw);};
    const onScroll = () => {if(!paused&&!reduced.matches) schedule();};
    const observer = new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;if(visible)schedule();else{cancelAnimationFrame(pending);pending=0;}},{rootMargin:'100px'});
    const resize = new ResizeObserver(schedule);
    observer.observe(root);resize.observe(root);
    window.addEventListener('scroll',onScroll,{passive:true});window.addEventListener('resize',schedule);
    reduced.addEventListener('change',schedule);compact.addEventListener('change',schedule);
    draw();
    return()=>{cancelAnimationFrame(pending);observer.disconnect();resize.disconnect();window.removeEventListener('scroll',onScroll);window.removeEventListener('resize',schedule);reduced.removeEventListener('change',schedule);compact.removeEventListener('change',schedule);};
  },[method,paused]);
  return <section ref={rootRef} className={`brew-walkthrough brew-${method}`} aria-label={t('Preparación paso a paso','Step-by-step preparation')}>
    <div className="brew-walk-toolbar"><span className="eyebrow light">{t('SIGUE EL RITUAL CON EL SCROLL','SCROLL THROUGH THE RITUAL')}</span><button className="journey-toggle" type="button" aria-pressed={paused} onClick={()=>setPaused(!paused)}>{paused?t('ACTIVAR ANIMACIÓN','ENABLE MOTION'):t('DESACTIVAR ANIMACIÓN','DISABLE MOTION')}</button></div>
    <div className="brew-walk-layout">
      <div className="brew-visual"><BrewScene method={method}/><span className="eyebrow light">{t(...methods[method].name)} · SUEÑOS COFFEE</span></div>
      <div className="brew-instructions">{methods[method].steps.map((step,i)=><article className="brew-instruction" key={i}><span className="journey-number">0{i+1}</span><h2>{t(step[0],step[1])}</h2><p>{t(step[2],step[3])}</p></article>)}</div>
    </div>
  </section>;
}

export default function BrewGuide() {
  const {t,language} = useI18n();
  const [method,setMethod] = useState('v60');
  const [dose,setDose] = useState(String(methods.v60.dose));
  const tabRefs = useRef({});
  const ids = Object.keys(methods);
  const data = methods[method];
  const result = calculateRecipe(method,dose);
  const choose = id => {setMethod(id);setDose(String(methods[id].dose));};
  const formatted = value => new Intl.NumberFormat(language,{maximumFractionDigits:1}).format(value);
  return <>
    <div className="intro"><span className="eyebrow">{t('EL ARTE DE LA PREPARACIÓN','THE ART OF PREPARATION')}</span><h1>{t(<>Tu ritual diario, <em>con intención.</em></>,<>Your daily ritual, <em>with intention.</em></>)}</h1><p>{t("Preparar buen café también se aprende. Elige tu método, ajusta tu receta y descubre cada paso con explicaciones sencillas. El mejor punto de partida es tu curiosidad.","Brewing good coffee is a skill you can learn. Choose your method, adjust your recipe and explore each step with simple explanations. Curiosity is the best place to start.")}</p></div>
    <section className="section brew-settings">
      <div className="method-grid" role="tablist" aria-label={t('Método de preparación','Brew method')}>{ids.map((id,i)=><button type="button" role="tab" id={`tab-${id}`} aria-selected={method===id} aria-controls="brew-panel" tabIndex={method===id?0:-1} key={id} ref={node=>{tabRefs.current[id]=node;}} className={method===id?'selected':''} onClick={()=>choose(id)} onKeyDown={event=>{
        if(!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
        event.preventDefault();const next=event.key==='Home'?0:event.key==='End'?ids.length-1:(i+(event.key==='ArrowRight'?1:-1)+ids.length)%ids.length;choose(ids[next]);tabRefs.current[ids[next]]?.focus();
      }}><span>0{i+1} / {t('MÉTODO','METHOD')}</span><strong>{t(...methods[id].name)}</strong><small>{method===id?t('SELECCIONADO','SELECTED'):t('EXPLORAR','EXPLORE')} ↗</small></button>)}</div>
      <div id="brew-panel" role="tabpanel" aria-labelledby={`tab-${method}`}>
        <div className="brew-calculator">
          <div><span className="eyebrow">{t('TU RECETA, A TU MEDIDA','YOUR RECIPE, YOUR WAY')}</span><h2>{t(...data.name)}</h2><p>{t(...data.grind)}</p></div>
          <div><label htmlFor="coffee-dose">{t('Cantidad de café (g)','Coffee dose (g)')}</label><input id="coffee-dose" type="number" inputMode="decimal" min="1" max="100" step="0.1" value={dose} aria-invalid={!result} aria-describedby="dose-hint" onChange={event=>setDose(event.target.value)}/><p id="dose-hint">{result?t('De 1 a 100 g. La receta se ajusta automáticamente.','From 1 to 100 g. Your recipe updates automatically.'):t('Ingresa una cantidad válida entre 1 y 100 g.','Enter a valid dose between 1 and 100 g.')}</p></div>
        </div>
        <div className="brew-results" aria-live="polite" aria-atomic="true"><div><strong>{result?formatted(result.dose):'—'} <small>g</small></strong><span>{t('CAFÉ','COFFEE')}</span></div><div><strong>{result?formatted(result.output):'—'} <small>g</small></strong><span>{method==='espresso'?t('ESPRESSO EN TAZA','ESPRESSO YIELD'):t('AGUA','WATER')}</span></div><div><strong>{t(...data.time)}</strong><span>{t('TIEMPO ORIENTATIVO','STARTING TIME')}</span></div></div>
        <p className="brew-note">{method==='espresso'?t('Proporción inicial 1:2: el resultado indica espresso en taza, no el agua del depósito. Ajusta a tu máquina y a tu lote.','Starting ratio 1:2: the result is espresso in the cup, not water for the tank. Adjust for your machine and lot.'):t('Proporción inicial 1:16. Ajusta molienda, temperatura y extracción según tu lote y tu gusto.','Starting ratio 1:16. Adjust grind, temperature and extraction to your lot and taste.')}</p>
      </div>
    </section>
    {method === 'v60' ? <V60Ritual/> : <BrewWalkthrough key={method} method={method}/>}
    <section className="closing"><h2>{t(<>El café que acompaña tu <em>ritual.</em></>,<>Coffee to accompany your <em>ritual.</em></>)}</h2><Link className="button dark" to="/shop">{t('EXPLORAR NUESTRO CAFÉ','EXPLORE OUR COFFEE')} ↗</Link></section>
  </>;
}
