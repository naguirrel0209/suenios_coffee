if (!customElements.get('suenos-hero-video')) {
  customElements.define('suenos-hero-video', class extends HTMLElement {
    connectedCallback() {
      this.video = this.querySelector('video');
      this.still = this.querySelector('.hero-video-still');
      if (!this.video || !this.still) return;
      this.motion = matchMedia('(prefers-reduced-motion: reduce)');
      this.video.muted = true;
      this.failed = false;
      this.updateMotion = () => {
        const fixed = this.motion.matches || this.failed;
        this.classList.toggle('is-still', fixed);
        this.video.hidden = fixed;
        this.still.setAttribute('aria-hidden', String(!fixed));
        if (fixed) this.video.pause();
        else if (!document.hidden) this.video.play().catch(() => {});
      };
      this.onVisibility = () => {
        if (document.hidden) {
          this.resumeWhenVisible = !this.video.paused;
          this.video.pause();
        } else if (this.resumeWhenVisible && !this.motion.matches && !this.failed) {
          this.video.play().catch(() => {});
        }
      };
      this.onError = () => { this.failed = true; this.updateMotion(); };
      this.onPlay = () => { if (this.motion.matches) this.video.pause(); };
      // En ahorro de batería el iPhone bloquea la reproducción automática: se reintenta al primer toque.
      this.onTouch = () => { if (this.video.paused && !this.motion.matches && !this.failed && !document.hidden) this.video.play().catch(() => {}); };
      window.addEventListener("touchstart", this.onTouch, {passive: true});
      window.addEventListener("pointerdown", this.onTouch, {passive: true});
      this.motion.addEventListener('change', this.updateMotion);
      document.addEventListener('visibilitychange', this.onVisibility);
      this.video.addEventListener('error', this.onError);
      this.video.addEventListener('play', this.onPlay);
      this.updateMotion();
    }
    disconnectedCallback() {
      this.video?.pause();
      this.motion?.removeEventListener('change', this.updateMotion);
      document.removeEventListener('visibilitychange', this.onVisibility);
      this.video?.removeEventListener('error', this.onError);
      this.video?.removeEventListener('play', this.onPlay);
      window.removeEventListener("touchstart", this.onTouch);
      window.removeEventListener("pointerdown", this.onTouch);
    }
  });
}
