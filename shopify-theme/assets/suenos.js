/* Sueños Coffee: comportamiento del tema sin dependencias.
   Las funciones de movimiento son las mismas de src/coffee-motion.js, src/brew-model.js y src/v60-scroll.js. */
(() => {
  'use strict';
  const theme = window.SuenosTheme || {routes: {}, strings: {}};
  const strings = theme.strings || {};
  const reducedQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  const compactQuery = window.matchMedia('(max-width: 700px)');
  const desktopQuery = window.matchMedia('(min-width: 1001px)');
  const headerHeight = fallback => document.querySelector('header')?.getBoundingClientRect().height ?? fallback;

  /* ---------- Movimiento (src/coffee-motion.js) ---------- */
  const clamp = value => Math.min(1, Math.max(0, value));
  const ease = (p, from, to) => {const t = clamp((p - from) / (to - from)); return t * t * (3 - 2 * t);};

  function journeyFrame(progress, compact = false) {
    const p = clamp(progress);
    const opening = ease(p, .12, .34), beanExit = ease(p, .3, .52), brewing = ease(p, .35, .55), finish = ease(p, .7, .94);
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

  function particleFrame(progress, index) {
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

  /* ---------- Preparación (src/brew-model.js) ---------- */
  function calculateRecipe(ratio, value) {
    if (String(value).trim() === '') return null;
    const dose = Number(value);
    if (!Number.isFinite(dose) || dose < 1 || dose > 100) return null;
    return {dose, output: Math.round(dose * ratio * 10) / 10};
  }

  function brewFrame(method, progress) {
    const p = clamp(progress);
    const pouring = ease(p, .18, .4) * (1 - ease(p, .64, .82));
    const cup = ease(p, .55, .95);
    if (method === 'french') return {
      kettle: {transform: `translate(${-34 * (1 - ease(p, .1, .25))}px, 0px) rotate(${22 * pouring}deg)`, opacity: 1 - ease(p, .42, .58)},
      water: {transform: `scaleY(${ease(p, .22, .47)})`, opacity: .65},
      stream: {transform: `scaleY(${ease(p, .12, .26) * (1 - ease(p, .4, .56))})`, opacity: ease(p, .12, .26) * (1 - ease(p, .4, .56))},
      plunger: {transform: `translate(0px, ${118 * ease(p, .57, .86)}px)`},
      grounds: {transform: `translate(0px, ${-45 * Math.sin(p * Math.PI) + 20 * ease(p, .6, .9)}px)`, opacity: .75},
      serve: {transform: `translate(0px, ${22 * (1 - cup)}px)`, opacity: cup},
      steam: {opacity: ease(p, .82, 1)},
    };
    if (method === 'espresso') return {
      portafilter: {transform: `translate(${-85 * (1 - ease(p, .28, .48))}px, ${36 * (1 - ease(p, .28, .48))}px) rotate(${-16 * (1 - ease(p, .28, .48))}deg)`},
      tamper: {transform: `translate(0px, ${45 * ease(p, .08, .2) - 75 * ease(p, .22, .38)}px)`, opacity: 1 - ease(p, .28, .4)},
      stream: {transform: `scaleY(${ease(p, .48, .61)})`, opacity: ease(p, .48, .56) * (1 - ease(p, .86, .95))},
      coffee: {transform: `scaleY(${.1 + .9 * cup})`, opacity: cup},
      steam: {opacity: ease(p, .84, 1)},
    };
    return {};
  }

  /* ---------- V60 (src/v60-scroll.js) ---------- */
  const V60_FPS = 24, V60_FRAMES = 384;
  const clampFinite = value => Number.isFinite(value) ? Math.min(1, Math.max(0, value)) : 0;
  const ritualProgress = (top, header, height, stageHeight) => clampFinite((header - top) / Math.max(1, height - stageHeight));
  const ritualFrame = progress => Math.round(clampFinite(progress) * (V60_FRAMES - 1));
  const ritualStep = progress => Math.floor(ritualFrame(progress) / 96);
  function ritualTextMotion(progress, index, viewportHeight, stageHeight, textHeight) {
    const y = (index - clampFinite(progress) * 4) * viewportHeight * .8 - textHeight / 2;
    const center = stageHeight * .5 + y + textHeight / 2;
    const edge = Math.max(1, stageHeight * .18);
    return {y, opacity: clampFinite(Math.min(center / edge, (stageHeight - center) / edge))};
  }
  function createRitualSeeker(video, frames = V60_FRAMES, fps = V60_FPS) {
    let targetFrame = 0, disposed = false;
    const flush = () => {
      if (disposed || video.readyState < 1 || video.seeking) return;
      const duration = Number.isFinite(video.duration) ? video.duration : 0;
      if (duration <= 0) return;
      const last = Math.min(frames - 1, Math.max(0, Math.ceil(duration * fps) - 1));
      const time = Math.min(targetFrame, last) / fps;
      if (Math.abs(video.currentTime - time) >= 1 / (fps * 2)) video.currentTime = time;
    };
    // iOS Safari ignora preload y no descarga el video hasta que se reproduce:
    // se inicia un instante (silenciado) y se pausa para poder recorrerlo con el scroll.
    let priming = false;
    const pause = () => {if (!priming) video.pause();};
    const prime = () => {
      if (disposed || priming || !video.currentSrc || video.readyState >= 2) return;
      priming = true;
      const done = () => {priming = false; video.pause(); flush();};
      const attempt = video.play();
      if (attempt && attempt.then) attempt.then(done, () => {priming = false;}); else done();
    };
    video.addEventListener('loadedmetadata', flush);
    video.addEventListener('loadeddata', flush);
    video.addEventListener('seeked', flush);
    video.addEventListener('play', pause);
    ['touchend', 'pointerdown', 'keydown'].forEach(type => window.addEventListener(type, prime, {passive: true}));
    video.pause();
    return {prime, seek(progress) {targetFrame = Math.round(clampFinite(progress) * (frames - 1)); flush(); prime();}};
  }

  /* ---------- Utilidades ---------- */
  const setMotionLabel = (button, paused) => {
    if (!button) return;
    button.textContent = paused ? strings.motionOn : strings.motionOff;
    button.setAttribute('aria-pressed', String(paused));
  };

  function formatMoney(cents) {
    const format = theme.moneyFormat || '${{amount}}';
    const value = Number(cents) / 100;
    const withDelimiters = (number, decimals, thousands, decimal) => {
      const [whole, fraction] = number.toFixed(decimals).split('.');
      return whole.replace(/\B(?=(\d{3})+(?!\d))/g, thousands) + (fraction ? decimal + fraction : '');
    };
    return format.replace(/\{\{\s*(\w+)\s*\}\}/, (_, key) => {
      switch (key) {
        case 'amount_no_decimals': return withDelimiters(value, 0, ',', '.');
        case 'amount_with_comma_separator': return withDelimiters(value, 2, '.', ',');
        case 'amount_no_decimals_with_comma_separator': return withDelimiters(value, 0, '.', ',');
        case 'amount_with_apostrophe_separator': return withDelimiters(value, 2, "'", '.');
        default: return withDelimiters(value, 2, ',', '.');
      }
    });
  }

  /* ---------- Menú móvil ---------- */
  function initMenu() {
    const toggle = document.querySelector('[data-menu-toggle]');
    const menu = document.getElementById('mobile-menu');
    if (!toggle || !menu) return;
    const set = open => {
      menu.hidden = !open;
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? strings.menuClose : strings.menuOpen);
      toggle.textContent = open ? '×' : '☰';
    };
    toggle.addEventListener('click', () => set(menu.hidden));
    menu.addEventListener('click', event => {if (event.target.closest('a')) set(false);});
    document.addEventListener('keydown', event => {if (event.key === 'Escape' && !menu.hidden) set(false);});
  }

  /* ---------- Carrito ---------- */
  const cart = {
    drawer: null, panel: null, trigger: null, previousOverflow: '', inertNodes: [],
    init() {
      this.drawer = document.querySelector('[data-cart-drawer]');
      if (!this.drawer) return;
      this.panel = this.drawer.querySelector('[data-cart-panel]');
      document.addEventListener('click', event => {
        const opener = event.target.closest('[data-cart-open]');
        if (opener) {event.preventDefault(); this.trigger = opener; this.open();}
        if (event.target.closest('[data-cart-close]')) this.close();
      });
      this.drawer.addEventListener('mousedown', event => {if (event.target === this.drawer) this.close();});
      document.addEventListener('keydown', event => {
        if (this.drawer.hidden) return;
        if (event.key === 'Escape') this.close();
        if (event.key !== 'Tab') return;
        const nodes = [...this.panel.querySelectorAll('a[href],button:not([disabled]),input')];
        const first = nodes[0], last = nodes[nodes.length - 1];
        if (event.shiftKey && document.activeElement === first) {event.preventDefault(); last.focus();}
        else if (!event.shiftKey && document.activeElement === last) {event.preventDefault(); first.focus();}
      });
      document.addEventListener('click', event => {
        const button = event.target.closest('[data-cart-line]');
        if (button) this.change(Number(button.dataset.cartLine), Math.max(0, Math.min(99, Number(button.dataset.quantity))));
      });
    },
    open() {
      if (!this.drawer || !this.drawer.hidden) return;
      this.drawer.hidden = false;
      this.previousOverflow = document.body.style.overflow;
      document.body.style.overflow = 'hidden';
      this.inertNodes = [document.querySelector('main'), ...document.querySelectorAll('.shopify-section-group-header-group, .shopify-section-group-footer-group')].filter(Boolean);
      this.inertNodes.forEach(node => {node.inert = true;});
      this.panel.querySelector('button')?.focus();
    },
    close() {
      if (!this.drawer || this.drawer.hidden) return;
      this.drawer.hidden = true;
      document.body.style.overflow = this.previousOverflow;
      this.inertNodes.forEach(node => {node.inert = false;});
      (this.trigger || document.querySelector('[data-cart-open]'))?.focus();
    },
    async refresh() {
      const url = `${theme.routes.root.replace(/\/$/, '')}/?sections=cart-drawer`;
      const response = await fetch(url, {headers: {Accept: 'application/json'}});
      const data = await response.json();
      const html = new DOMParser().parseFromString(data['cart-drawer'], 'text/html');
      const fresh = html.querySelector('[data-cart-contents]');
      if (!fresh) return;
      document.querySelectorAll('[data-cart-contents]').forEach(node => node.replaceWith(fresh.cloneNode(true)));
      const count = fresh.dataset.itemCount;
      document.querySelectorAll('[data-cart-count]').forEach(node => {node.textContent = count;});
    },
    async change(line, quantity) {
      const response = await fetch(theme.routes.cartChange, {
        method: 'POST', headers: {'Content-Type': 'application/json', Accept: 'application/json'},
        body: JSON.stringify({line, quantity}),
      });
      if (!response.ok) return;
      await this.refresh();
      if (!this.drawer.hidden) this.panel.querySelector('[data-cart-line], [data-cart-close]')?.focus();
    },
  };

  /* ---------- Formularios de compra ---------- */
  function initPurchaseForms() {
    document.querySelectorAll('[data-purchase-form]').forEach(form => {
      const quantity = form.querySelector('input[name="quantity"]');
      const submit = form.querySelector('[data-purchase-submit]');
      const total = form.querySelector('[data-purchase-total]');
      const error = form.querySelector('[data-purchase-error]');
      const variantSelect = form.querySelector('[data-variant-select]');
      const plans = [...form.querySelectorAll('[data-plan-option]')];
      const priceLabel = form.querySelector('[data-purchase-price]');
      const subscriptionNote = form.querySelector('[data-subscription-note]');
      const basePrice = () => Number(variantSelect?.selectedOptions[0]?.dataset.price ?? form.dataset.price);
      const selectedPlan = () => plans.find(input => input.checked);
      const price = () => {
        const base = basePrice(), plan = selectedPlan();
        if (!plan || !plan.value) return base;
        const value = Number(plan.dataset.adjustValue) || 0;
        switch (plan.dataset.adjustType) {
          case 'percentage': return Math.round(base * (100 - value) / 100);
          case 'fixed_amount': return Math.max(0, base - value);
          case 'price': return value;
          default: return base;
        }
      };
      const format = form.querySelector("[data-grind-format]"), method = form.querySelector("[data-grind-method]"), methodField = form.querySelector("[data-grind-method-field]"), grind = form.querySelector("[data-grind-value]");
      const ground = () => format?.value === "ground";
      const valid = () => quantity.value !== '' && Number.isInteger(Number(quantity.value)) && Number(quantity.value) >= 1 && Number(quantity.value) <= 99 && (!ground() || Boolean(method?.value)) && !variantSelect?.selectedOptions[0]?.disabled;
      const update = () => {
        if (priceLabel) priceLabel.textContent = formatMoney(price());
        if (subscriptionNote) subscriptionNote.hidden = !selectedPlan()?.value;
        if (!submit) return;
        submit.disabled = !valid();
        if (total) total.textContent = quantity.validity.valid ? formatMoney(Number(quantity.value) * price()) : '—';
      };
      variantSelect?.addEventListener('change', update);
      plans.forEach(input => input.addEventListener('change', update));
      const sync = () => {
        if (format && method && methodField && grind) {
          methodField.hidden = !ground();
          method.required = ground();
          grind.value = ground() ? (method.value ? grind.dataset.ground + " · " + method.value : grind.dataset.ground) : grind.dataset.whole;
        }
        update();
      };
      format?.addEventListener("change", sync);
      method?.addEventListener("change", sync);
      quantity.addEventListener("input", update);
      sync();
      update();
      form.addEventListener('submit', async event => {
        event.preventDefault();
        if (!valid() || !submit) return;
        error.hidden = true;
        submit.disabled = true;
        try {
          const body = new FormData(form);
          if (!body.get('selling_plan')) body.delete('selling_plan');
          const response = await fetch(theme.routes.cartAdd, {method: 'POST', headers: {Accept: 'application/json'}, body});
          if (!response.ok) {
            const data = await response.json().catch(() => ({}));
            throw new Error(data.description || strings.addError);
          }
          await cart.refresh();
          cart.trigger = submit;
          cart.open();
        } catch (failure) {
          error.textContent = failure.message || strings.addError;
          error.hidden = false;
        } finally {
          update();
        }
      });
    });
  }

  /* ---------- Escena del grano a la taza ---------- */
  function initJourney(root) {
    const toggle = root.querySelector('[data-motion-toggle]');
    const parts = [...root.querySelectorAll('[data-motion]')];
    const particles = [...root.querySelectorAll('[data-particle]')];
    const copies = [...root.querySelectorAll('.journey-chapter')];
    let frame = 0, visible = true, paused = false;
    const apply = (node, values) => Object.assign(node.style, values);
    const draw = () => {
      frame = 0;
      const isStatic = paused || reducedQuery.matches;
      root.dataset.static = String(isStatic);
      const rect = isStatic ? null : root.getBoundingClientRect();
      const viewport = document.documentElement.clientHeight;
      const header = headerHeight(compactQuery.matches ? 68 : 92);
      const progress = isStatic ? 1 : clamp((header - rect.top) / Math.max(1, rect.height - viewport + header));
      const values = journeyFrame(progress, compactQuery.matches);
      parts.forEach(node => apply(node, values[node.dataset.motion]));
      particles.forEach((node, i) => apply(node, isStatic ? {opacity: 0} : particleFrame(progress, i)));
      // En teléfono el capítulo actual queda fijo bajo la escena, como en los métodos.
      const current = Math.round(progress * (copies.length - 1));
      copies.forEach((node, i) => {
        node.classList.toggle('is-active', i === current);
        if (compactQuery.matches) {node.style.removeProperty('opacity'); node.style.removeProperty('transform'); return;}
        const distance = Math.abs(progress - i / 2);
        apply(node, isStatic ? {opacity: 1, transform: 'none'} : {opacity: 1 - clamp((distance - .12) / .48) * .58, transform: `translateY(${Math.min(distance, .5) * 18}px)`});
      });
    };
    const schedule = () => {if (visible && !frame) frame = requestAnimationFrame(draw);};
    new IntersectionObserver(([entry]) => {visible = entry.isIntersecting; if (visible) schedule(); else {cancelAnimationFrame(frame); frame = 0;}}, {rootMargin: '100px'}).observe(root);
    new ResizeObserver(schedule).observe(root);
    window.addEventListener('scroll', () => {if (!paused && !reducedQuery.matches) schedule();}, {passive: true});
    window.addEventListener('resize', schedule);
    reducedQuery.addEventListener('change', schedule);
    compactQuery.addEventListener('change', schedule);
    toggle?.addEventListener('click', () => {paused = !paused; setMotionLabel(toggle, paused); schedule();});
    draw();
  }

  /* ---------- Recorridos SVG de prensa francesa y espresso ---------- */
  function createWalkthrough(root) {
    const method = root.dataset.brewWalkthrough;
    const toggle = root.querySelector('[data-motion-toggle]');
    const parts = [...root.querySelectorAll('[data-brew]')];
    // En teléfono el paso actual queda fijo bajo el video, como en el V60.
    const steps = [...root.querySelectorAll('.brew-instruction')];
    // Prensa francesa: video que avanza con el scroll; se carga al abrir el método.
    const film = root.querySelector('[data-brew-film]');
    const filmVideo = film?.querySelector('[data-brew-film-video]');
    const filmPoster = film?.querySelector('[data-brew-film-poster]');
    const seeker = filmVideo ? createRitualSeeker(filmVideo, Number(film.dataset.frames) || 576, Number(film.dataset.fps) || 24) : null;
    let filmFailed = false;
    filmVideo?.addEventListener('error', () => {filmFailed = true; schedule();});
    let pending = 0, visible = true, paused = false;
    const active = () => !root.closest('[hidden]');
    const draw = () => {
      pending = 0;
      if (!active()) return;
      const staticMode = paused || reducedQuery.matches;
      root.dataset.static = String(staticMode);
      const bounds = staticMode ? null : root.getBoundingClientRect();
      const header = headerHeight(compactQuery.matches ? 68 : 92);
      const progress = staticMode ? 1 : Math.max(0, Math.min(1, (header - bounds.top) / Math.max(1, bounds.height - document.documentElement.clientHeight + header)));
      if (seeker) {
        const still = staticMode || filmFailed;
        filmVideo.hidden = still && Boolean(filmPoster);
        if (filmPoster) filmPoster.hidden = !still;
        if (!still) {
          if (!filmVideo.getAttribute('src')) {filmVideo.src = film.dataset.src; seeker.prime();}
          seeker.seek(progress);
        }
      }
      const current = Math.min(steps.length - 1, Math.floor(progress * steps.length));
      steps.forEach((step, i) => step.classList.toggle('is-active', i === current));
      const values = brewFrame(method, progress);
      parts.forEach(node => {
        const value = values[node.dataset.brew];
        if (value) Object.assign(node.style, value);
        else if (node.dataset.brew === 'coffee') Object.assign(node.style, {opacity: staticMode ? 1 : progress, transform: 'none'});
      });
    };
    const schedule = () => {if (visible && !pending && active()) pending = requestAnimationFrame(draw);};
    new IntersectionObserver(([entry]) => {visible = entry.isIntersecting; if (visible) schedule(); else {cancelAnimationFrame(pending); pending = 0;}}, {rootMargin: '100px'}).observe(root);
    new ResizeObserver(schedule).observe(root);
    window.addEventListener('scroll', () => {if (!paused && !reducedQuery.matches) schedule();}, {passive: true});
    window.addEventListener('resize', schedule);
    reducedQuery.addEventListener('change', schedule);
    compactQuery.addEventListener('change', schedule);
    toggle?.addEventListener('click', () => {paused = !paused; setMotionLabel(toggle, paused); schedule();});
    return {reset() {paused = false; setMotionLabel(toggle, false); schedule();}};
  }

  /* ---------- Ritual V60 con video ---------- */
  function createV60(root) {
    const track = root.querySelector('[data-v60-track]');
    const stage = root.querySelector('[data-v60-stage]');
    const video = root.querySelector('[data-v60-video]');
    const poster = root.querySelector('[data-v60-poster]');
    const toggle = root.querySelector('[data-v60-toggle]');
    const cue = root.querySelector('[data-v60-cue]');
    const cards = [...root.querySelectorAll('[data-v60-step]')];
    const sources = {mobile: root.dataset.srcMobile || '', desktop: root.dataset.srcDesktop || ''};
    const hasVideo = Boolean(sources.mobile || sources.desktop);
    let mode = 'auto', failed = !hasVideo, pending = 0, visible = true, step = -1, currentSrc = '';
    const seeker = createRitualSeeker(video);
    const active = () => !root.closest('[hidden]');
    const isStill = () => failed || mode === 'still' || (mode === 'auto' && reducedQuery.matches);
    const pickSource = () => {
      const wide = desktopQuery.matches && sources.desktop;
      const src = wide ? sources.desktop : (sources.mobile || sources.desktop);
      if (src && src !== currentSrc) {
        currentSrc = src;
        video.poster = wide ? root.dataset.posterDesktop : root.dataset.posterMobile;
        video.src = src;
        seeker.prime();
      }
    };
    const setStep = next => {
      step = next;
      cards.forEach((card, i) => {
        card.classList.toggle('is-inactive', !isStill() && i !== next);
        if (!isStill() && i === next) card.setAttribute('aria-current', 'step'); else card.removeAttribute('aria-current');
      });
    };
    const render = () => {
      const still = isStill();
      root.dataset.static = String(still);
      video.hidden = still;
      poster.hidden = !still;
      if (cue) cue.hidden = still;
      if (toggle) {
        toggle.hidden = !hasVideo;
        toggle.textContent = failed ? strings.motionRetry : still ? strings.motionOn : strings.motionOff;
        toggle.setAttribute('aria-pressed', String(still));
      }
      if (still) cards.forEach(card => {card.style.removeProperty('--v60-text-y'); card.style.removeProperty('--v60-text-opacity');});
      else pickSource();
      setStep(Math.max(0, step));
      schedule();
    };
    const draw = () => {
      pending = 0;
      if (isStill() || !active()) return;
      const bounds = track.getBoundingClientRect();
      const header = headerHeight(68);
      const stageHeight = stage.getBoundingClientRect().height;
      const progress = ritualProgress(bounds.top, header, bounds.height, stageHeight);
      seeker.seek(progress);
      if (desktopQuery.matches) {
        const heights = cards.map(card => card.offsetHeight);
        cards.forEach((card, i) => {
          const motion = ritualTextMotion(progress, i, window.innerHeight, stageHeight, heights[i]);
          card.style.setProperty('--v60-text-y', `${motion.y}px`);
          card.style.setProperty('--v60-text-opacity', String(motion.opacity));
        });
      }
      const next = ritualStep(progress);
      if (next !== step) setStep(next);
    };
    const schedule = () => {if (!isStill() && visible && !pending && active()) pending = requestAnimationFrame(draw);};
    video.addEventListener('error', () => {failed = true; render();});
    toggle?.addEventListener('click', () => {
      if (failed) {failed = false; mode = 'animate'; currentSrc = ''; render(); video.load();}
      else {mode = isStill() ? 'animate' : 'still'; render();}
    });
    new IntersectionObserver(([entry]) => {visible = entry.isIntersecting; if (visible) schedule(); else {cancelAnimationFrame(pending); pending = 0;}}, {rootMargin: '200px'}).observe(track);
    const resize = new ResizeObserver(schedule);
    resize.observe(stage); resize.observe(track);
    window.addEventListener('scroll', schedule, {passive: true});
    window.addEventListener('resize', schedule);
    reducedQuery.addEventListener('change', render);
    desktopQuery.addEventListener('change', () => {cards.forEach(card => {card.style.removeProperty('--v60-text-y'); card.style.removeProperty('--v60-text-opacity');}); render();});
    render();
    return {reset: render};
  }

  /* ---------- Guía de preparación: pestañas y calculadora ---------- */
  function initBrewGuide(root) {
    const tabs = [...root.querySelectorAll('[data-brew-tab]')];
    const ids = tabs.map(tab => tab.dataset.brewTab);
    const panels = Object.fromEntries([...root.querySelectorAll('[data-brew-panel]')].map(panel => [panel.dataset.brewPanel, panel]));
    const visuals = Object.fromEntries([...root.querySelectorAll('[data-brew-visual]')].map(node => [node.dataset.brewVisual, node]));
    const controllers = {};
    const v60 = root.querySelector('[data-v60-ritual]');
    if (v60) controllers.v60 = createV60(v60);
    root.querySelectorAll('[data-brew-walkthrough]').forEach(node => {controllers[node.dataset.brewWalkthrough] = createWalkthrough(node);});

    const format = value => new Intl.NumberFormat(document.documentElement.lang || 'es', {maximumFractionDigits: 1}).format(value);
    Object.values(panels).forEach(panel => {
      const input = panel.querySelector('[data-brew-dose]');
      const hint = panel.querySelector(`#${input.getAttribute('aria-describedby')}`);
      const ratio = Number(panel.dataset.ratio);
      const update = () => {
        const result = calculateRecipe(ratio, input.value);
        input.setAttribute('aria-invalid', String(!result));
        hint.textContent = result ? hint.dataset.valid : hint.dataset.invalid;
        panel.querySelector('[data-brew-out="dose"]').textContent = result ? format(result.dose) : '—';
        panel.querySelector('[data-brew-out="output"]').textContent = result ? format(result.output) : '—';
      };
      input.addEventListener('input', update);
      panel.resetDose = () => {input.value = panel.dataset.dose; update();};
      update();
    });

    const choose = (id, focus = false) => {
      tabs.forEach(tab => {
        const selected = tab.dataset.brewTab === id;
        tab.setAttribute('aria-selected', String(selected));
        tab.tabIndex = selected ? 0 : -1;
        tab.classList.toggle('selected', selected);
        tab.querySelector('[data-state-selected]').hidden = !selected;
        tab.querySelector('[data-state-explore]').hidden = selected;
        if (selected && focus) tab.focus();
      });
      Object.entries(panels).forEach(([key, panel]) => {panel.hidden = key !== id; if (key === id) panel.resetDose();});
      Object.entries(visuals).forEach(([key, node]) => {node.hidden = key !== id;});
      controllers[id]?.reset();
    };
    tabs.forEach((tab, i) => {
      tab.addEventListener('click', () => choose(tab.dataset.brewTab));
      tab.addEventListener('keydown', event => {
        if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
        event.preventDefault();
        const next = event.key === 'Home' ? 0 : event.key === 'End' ? ids.length - 1 : (i + (event.key === 'ArrowRight' ? 1 : -1) + ids.length) % ids.length;
        choose(ids[next], true);
      });
    });
  }

  /* ---------- Galería del producto ---------- */
  function initGallery(root) {
    const main = root.querySelector('.detail-image img');
    const thumbs = [...root.querySelectorAll('[data-gallery-thumb]')];
    if (!main) return;
    thumbs.forEach(thumb => thumb.addEventListener('click', () => {
      main.src = thumb.dataset.src;
      main.srcset = thumb.dataset.srcset;
      thumbs.forEach(other => {
        const selected = other === thumb;
        other.classList.toggle('selected', selected);
        other.setAttribute('aria-pressed', String(selected));
      });
    }));
  }

  /* ---------- Contacto: mensaje preparado, sin envío de datos ---------- */
  function initContact(root) {
    const form = root.querySelector('form');
    const subject = root.querySelector('[data-contact-subject]');
    const result = root.querySelector('[data-contact-result]');
    const share = root.querySelector('[data-contact-share]');
    const prepared = root.querySelector('[data-contact-prepared]');
    const whatsapp = root.querySelector('[data-contact-whatsapp]');
    const copy = root.querySelector('[data-contact-copy]');
    const storageKey = 'suenos-inquiry';
    const interest = new URLSearchParams(window.location.search).get('interest');
    if (interest && [...subject.options].some(option => option.value === interest)) subject.value = interest;
    const link = text => `https://wa.me/${theme.whatsapp}?text=${encodeURIComponent(text)}`;
    const resetCopy = () => {copy.textContent = strings.copy;};
    const show = text => {prepared.value = text; whatsapp.href = link(text); share.hidden = false; resetCopy();};
    let saved = null;
    try {saved = sessionStorage.getItem(storageKey); sessionStorage.removeItem(storageKey);} catch {}
    if (!result.hidden && saved) {show(saved); result.scrollIntoView({block: 'center'});}
    form.addEventListener('submit', () => {
      const label = subject.options[subject.selectedIndex].text;
      const email = root.querySelector('[data-contact-email]').value;
      let text = root.dataset.template.replace('[name]', root.querySelector('[data-contact-name]').value).replace('[subject]', label).replace('[message]', root.querySelector('[data-contact-message]').value);
      if (email) text += `\n${root.dataset.emailLine.replace('[email]', email)}`;
      root.querySelector('[data-contact-body]').value = text;
      try {sessionStorage.setItem(storageKey, text);} catch {}
    });
    prepared.addEventListener('input', () => {whatsapp.href = link(prepared.value); resetCopy();});
    copy.addEventListener('click', async () => {
      try {await navigator.clipboard.writeText(prepared.value); copy.textContent = strings.copied;}
      catch {resetCopy();}
    });
  }


  const start = () => {
    initMenu();
    cart.init();
    initPurchaseForms();
    document.querySelectorAll('[data-coffee-journey]').forEach(initJourney);
    document.querySelectorAll('[data-brew-guide]').forEach(initBrewGuide);
    document.querySelectorAll('[data-product-gallery]').forEach(initGallery);
    document.querySelectorAll('[data-contact]').forEach(initContact);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
