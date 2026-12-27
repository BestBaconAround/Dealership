/* The film behind the first part of the page: frame sequences drawn on a canvas and played by scroll position. */
{
const SEQ = { a: 61, b: 49, i: 13, c: 49, j: 13, d: 49, k: 13 };          // frames in each shot, img/<shot><nn>.webp
/* shot, starts, ends (share of the scroll). The picture moves between "from" and "to" and rests outside them. */
const CUT = [['a', 0, .225, .015, .19], ['b', .225, .395, .23, .345], ['i', .395, .49, .395, .49], ['c', .49, .66, .495, .61], ['j', .66, .755, .66, .755], ['d', .755, .92, .76, .87], ['k', .92, 1.01, .92, 1]];
const FADE = .012;                                                       // half a transition
/* where a tall screen looks along the wide picture, start and end of each shot */
const FOCUS = { a: [.5, .64], b: [.52, .42], i: [.36, .42], c: [.5, .42], j: [.42, .48], d: [.5, .45], k: [.34, .4] };
const cv = $('#c'), g = cv.getContext('2d'), stage = $('#stage'), track = $('#track');
const pic = {}, seg = (p, a, b) => clamp((p - a) / (b - a)), ease = t => t * t * (3 - 2 * t);
let VW, VH, tall, dirty = true, cur = 0, last = -1;

/* ---------- loading: a coarse pass of every shot first, then the gaps ---------- */
const file = (k, i) => k + String(i).padStart(2, '0');
const small = Math.min(innerWidth, screen.width || 9999) < 760, order = ['a00', 'a60'];
for (const every of small ? [6, 2] : [6, 2, 1]) for (const k in SEQ) for (let i = 0; i < SEQ[k]; i++) if (i % every === 0 || i === SEQ[k] - 1) order.push(file(k, i));
const todo = [...new Set(order)];
function next() {
  const n = todo.shift(); if (!n) return;
  const i = new Image(); i.src = `img/${n}.webp`;
  i.decode().then(() => { pic[n] = i; dirty = true; }, () => {}).finally(next);
}
for (let i = 0; i < 6; i++) next();

/* ---------- drawing ---------- */
function size() {
  const d = Math.min(devicePixelRatio || 1, 1.5), r = stage.getBoundingClientRect();
  VW = cv.width = r.width * d; VH = cv.height = r.height * d; tall = VW / VH < .85; dirty = true;
}
addEventListener('resize', size); size();
function paint(k, t, alpha, push) {
  const n = SEQ[k], want = Math.round(clamp(t) * (n - 1)); let im;
  for (let d = 0; d < n && !im; d++) im = pic[file(k, want - d)] || pic[file(k, want + d)];   // nearest one that has arrived
  if (!im || alpha <= 0) return;
  const h = (tall ? Math.max(VH * .6, VW * 9 / 16) : Math.max(VH, VW * 9 / 16)) * push, w = h * 16 / 9, f = FOCUS[k][0] + (FOCUS[k][1] - FOCUS[k][0]) * ease(clamp(t));
  g.globalAlpha = alpha; g.drawImage(im, tall ? clamp(VW / 2 - f * w, VW - w, 0) : (VW - w) / 2, tall ? VH * .06 - (push - 1) * h * .5 : (VH - h) / 2, w, h); g.globalAlpha = 1;
}
function draw(p) {
  g.fillStyle = '#030406'; g.fillRect(0, 0, VW, VH);
  const n = CUT.findIndex(c => p < c[2]), at = CUT[n], play = (c, q) => seg(q, c[3], c[4]);
  paint(at[0], play(at, p), 1, 1);
  /* cuts: the next shot arrives through a flare of headlight */
  const near = CUT.findIndex((c, i) => i && Math.abs(p - c[1]) < FADE);
  if (near > 0) {
    const from = CUT[near - 1], to = CUT[near], t = seg(p, to[1] - FADE, to[1] + FADE), fl = Math.sin(Math.PI * t);
    paint(from[0], play(from, p), 1, 1 + t * .10); paint(to[0], play(to, p), ease(t), 1.10 - t * .10);
    const x = VW * (.25 + .5 * t), r = Math.max(VW, VH) * .8, f = g.createRadialGradient(x, VH * .5, 0, x, VH * .5, r);
    f.addColorStop(0, `rgba(255,236,200,${.75 * fl})`); f.addColorStop(.35, `rgba(255,205,140,${.30 * fl})`); f.addColorStop(1, 'rgba(255,190,120,0)');
    g.globalCompositeOperation = 'screen'; g.fillStyle = f; g.fillRect(0, 0, VW, VH); g.globalCompositeOperation = 'source-over';
  }
  if (tall) { const y = VH * .06, h = Math.max(VH * .6, VW * 9 / 16); for (const [a, b, c, d] of [[y - 1, h * .16, 1, 0], [y + h * .72, h * .28 + VH * .06, 0, 1]]) { const f = g.createLinearGradient(0, a, 0, a + (c ? b : h * .28)); f.addColorStop(0, `rgba(3,4,6,${c})`); f.addColorStop(1, `rgba(3,4,6,${d})`); g.fillStyle = f; g.fillRect(0, a, VW, b + 1); } }
}

/* ---------- words and cards on top ---------- */
const items = $$('[data-at]').map(el => ({ el, t: el.dataset.at.split(' ').map(Number) }));
const STOPS = [['The lot', 0], ['First car', .36], ['Cabin', .45], ['Second car', .63], ['Cabin', .715], ['Third car', .89], ['Cabin', 1]];
$('#rail').innerHTML = STOPS.map(([n, go]) => `<li><button data-go="${go}" aria-label="${n}"></button></li>`).join('');
function words(p) {
  for (const { el, t: [a, b, c, d] } of items) { const o = Math.min(seg(p, a, b), 1 - seg(p, c, d)); el.style.opacity = o; el.style.visibility = o ? 'visible' : 'hidden'; el.style.transform = `translateY(${p < b ? (1 - seg(p, a, b)) * 34 : -seg(p, c, d) * 24}px)`; }
  const s = CUT.findIndex(c => p < c[2]); $$('#rail button').forEach((b, i) => b.classList.toggle('on', i === s));
}
const span = () => track.offsetHeight - stage.offsetHeight, target = () => clamp((scrollY - track.offsetTop) / span());
function tick() {
  const t = target(); cur += (t - cur) * (calm ? 1 : .13); if (Math.abs(t - cur) < .00004) cur = t;
  if (scrollY < track.offsetHeight && (cur !== last || dirty)) { draw(cur); words(cur); last = cur; dirty = false; }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

/* ---------- play it like a video; any touch of the page hands control back ---------- */
const btn = $('#play'); let playing = 0;
const stop = () => { if (playing) { cancelAnimationFrame(playing); playing = 0; btn.lastChild.textContent = 'Play the film'; } };
btn.onclick = () => {
  if (playing) return stop();
  const from = scrollY, to = track.offsetTop + span(), len = 26000 * (1 - target()); let t0;
  const go = now => { t0 ??= now; const t = clamp((now - t0) / len); scrollTo(0, from + (to - from) * t); playing = t < 1 ? requestAnimationFrame(go) : 0; };
  playing = requestAnimationFrame(go);
};
for (const e of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(e, x => { if (!btn.contains(x.target)) stop(); }, { passive: true });
document.addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) { e.preventDefault(); scrollTo({ top: track.offsetTop + b.dataset.go * span(), behavior: calm ? 'auto' : 'smooth' }); } });
}
