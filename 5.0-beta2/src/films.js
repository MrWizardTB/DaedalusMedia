// Shared scene logic: each scene's on-screen words make a draft clock (2.1 words/s
// for reading, not speech). [data-w=n] lands on the scene's nth word (negative: from
// the end), [data-ring=n] rings on that word, .drift pans a screenshot slowly.
(function () {
  const X = HTMLExplainer;
  const all = [], starts = [];
  let t0 = 0.12;
  for (const [id, text] of window.SPEC) {
    const w = X.draft(text, 2.1, t0);
    starts.push([id, w]);
    all.push(...w);
    t0 = w[w.length - 1][2] + 1.3; // hold each scene to read it
  }
  window.WORDS = all;
  const at = (w, n) => w[(n < 0 ? w.length + n : n)][1];
  const scenes = starts.map(([id, w], i) => ({
    id, from: i === 0 ? 0 : w[0][1] - 0.35,
    draw(t) {
      const el = document.getElementById(id);
      const first = i === 0;
      el.querySelectorAll('[data-w]').forEach((e) => {
        const n = +e.dataset.w, d = +(e.dataset.delay || 0);
        const a = first && n === 0 ? -1 : at(w, n) - 0.1 + d; // first frame is the cover
        X.show(e, t, a);
      });
      el.querySelectorAll('[data-ring]').forEach((e) => X.ring(e, t, at(w, +e.dataset.ring)));
      el.querySelectorAll('.drift').forEach((e) => {
        const p = X.ease(t, w[0][1] - 0.35, w[w.length - 1][2] + 1.3);
        e.style.transform = `translate(${(-40 * p).toFixed(2)}px, -50%)`;
      });
      ['sel0', 'sel1', 'sel2'].forEach((s, k) => {
        const e = el.querySelector('#' + s); if (!e) return;
        const on = t >= at(w, 2) + (2 - k) * 0.5 && t < at(w, 5) + k * 0.45;
        e.style.background = on ? 'rgba(232,176,75,.28)' : 'none';
        e.style.borderRadius = '4px';
      });
    },
  }));
  const end = all[all.length - 1][2] + 2.4;
  X.film({ words: all, end, shape: '16:9', scenes });
})();
