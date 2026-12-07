// Voice-synced scenes with motion. window.SPEC: [[sceneId, onScreenText]];
// window.TIMING: [{id, start, dur}] from the recorded voice. A scene lives from its
// line's start to the next line's start; [data-w=n] lands on on-screen word n,
// spread over the spoken line. Motion: scenes slide in, headlines rise word by word,
// pictures and windows get a slow camera push and drift.
(function () {
  const X = HTMLExplainer;
  const timing = Object.fromEntries(window.TIMING.map((s) => [s.id, s]));
  const lastLine = window.TIMING[window.TIMING.length - 1];
  const END = lastLine.start + lastLine.dur + 2.2;
  const all = [];
  const plan = window.SPEC.map(([id, text], i) => {
    const tm = timing[id];
    const raw = X.draft(text, 2.6, 0);
    const span = raw[raw.length - 1][2] || 1;
    const k = (tm.dur * 0.92) / span;                // on-screen words spread over the spoken line
    const w = raw.map(([word, a, b]) => [word, tm.start + a * k, tm.start + b * k]);
    all.push(...w);
    const next = window.TIMING[i + 1];
    return { id, w, from: i === 0 ? 0 : tm.start - 0.45, to: next ? next.start - 0.45 : END };
  });
  window.WORDS = all;
  window.SFX = plan.slice(1).map((p) => [p.from, 'whoosh-short_1', -20]);
  const at = (w, n) => w[(n < 0 ? w.length + n : n)][1];
  const scenes = plan.map((p, i) => ({
    id: p.id, from: p.from, to: p.to,
    draw(t) {
      const el = document.getElementById(p.id);
      const first = i === 0;
      const card = el.querySelector('.card');
      // scene entrance: slide from the right, ease out; exit: drift left
      const inP = first ? 1 : X.expo(t, p.from, p.from + 0.7);
      const outP = X.ease(t, p.to - 0.35, p.to);
      card.style.translate = `${((1 - inP) * 90 - outP * 50).toFixed(1)}px 0`;
      card.style.opacity = (Math.min(1, inP * 1.4) * (1 - outP)).toFixed(3);
      // the ground breathes
      // headline words rise one after another
      el.querySelectorAll('h1, h2').forEach((h) => {
        const words = X.split(h);
        const base = first ? -1 : Math.min(h.dataset.w !== undefined ? at(p.w, +h.dataset.w) - 0.1 : 1e9, p.from + 0.25);
        words.forEach((s, j) => {
          const a = base + j * 0.07;
          const q = first && base < 0 ? 1 : X.expo(t, a, a + 0.55);
          s.style.display = 'inline-block';
          s.style.opacity = Math.min(1, q * 1.3).toFixed(3);
          s.style.translate = `0 ${((1 - q) * 38).toFixed(1)}px`;
        });
      });
      el.querySelectorAll('[data-w]:not(h1):not(h2)').forEach((e) => {
        const n = +e.dataset.w, d = +(e.dataset.delay || 0);
        X.show(e, t, first && n === 0 ? -1 : at(p.w, n) - 0.1 + d);
      });
      el.querySelectorAll('[data-ring]').forEach((e) => X.ring(e, t, at(p.w, +e.dataset.ring)));
      // camera: push in (scale up to 1, never above) and drift
      el.querySelectorAll('.drift, .shot, .win.ed, .cam').forEach((e) => {
        const q = X.ease(t, p.from, p.to + 0.4);
        e.style.scale = (0.94 + 0.06 * q).toFixed(4);
        e.style.transform = `translate(${(-36 * q).toFixed(1)}px, -50%)`;
      });
      ['sel0', 'sel1', 'sel2'].forEach((s, k2) => {
        const e = el.querySelector('#' + s); if (!e) return;
        const on = t >= at(p.w, 2) + (2 - k2) * 0.5 && t < at(p.w, 5) + k2 * 0.45;
        e.style.background = on ? 'rgba(232,176,75,.28)' : 'none'; e.style.borderRadius = '4px';
      });
    },
  }));
  X.film({ words: all, end: END, shape: '16:9', scenes });
})();
