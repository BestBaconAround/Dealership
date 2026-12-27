/* The showroom film: stills and frame sequences drawn on a canvas, played by scroll position. */
{
const SEQ = { a: 61, o: 81, l: 67 }, STEP = { a: 3, o: 2, l: 3 };   // frames per sequence; every STEP-th one is a true render, the rest are in-betweens
const cv = $('#c'), g = cv.getContext('2d'), stage = $('#stage'), track = $('#track'), root = document.documentElement;
const pic = {}, seg = (p, a, b) => clamp((p - a) / (b - a)), ease = t => t * t * (3 - 2 * t);
let VW, VH, tall, dirty = true, cur = 0, last = -1, rest = true, focus = .5, box = {};

/* ---------- loading: stills first, then a coarse pass of every sequence, then the gaps ---------- */
const file = (k, i) => k + String(i).padStart(2, '0');
const small = Math.min(innerWidth, screen.width || 9999) < 760, queue = [['night', 'day-civic'], ['day-sienna', 'day-f150'], ['lineup']];
for (const every of small ? [6, 2] : [6, 2, 1]) for (const k in SEQ) queue.push(Array.from({ length: SEQ[k] }, (_, i) => i).filter(i => i % every === 0 || i === SEQ[k] - 1).map(i => file(k, i)));
const todo = [...new Set(queue.flat())];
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
/* Wide screens fill the frame. Tall ones show the picture as a band and pan along it, so the car is never cropped to a door. */
function place() {
  const h = tall ? Math.max(VH * .5, VW * 9 / 16) : Math.max(VH, VW * 9 / 16), w = h * 16 / 9;
  box = { w, h, x: tall ? clamp(VW / 2 - focus * w, VW - w, 0) : (VW - w) / 2, y: tall ? VH * .13 : (VH - h) / 2 };
}
function still(n, al = 1) {
  const i = pic[n]; if (!i || al <= 0) return !!i;
  g.globalAlpha = al; g.drawImage(i, box.x, box.y, box.w, box.h); g.globalAlpha = 1; return true;
}
function frame(k, t) {
  const n = SEQ[k]; let i = Math.round(clamp(t) * (n - 1));
  if (rest && i < n - 1) i = Math.min(n - 1, Math.round(i / STEP[k]) * STEP[k]);
  for (let d = 0; d < n; d++) for (const j of [i - d, i + d]) if (pic[file(k, j)]) return still(file(k, j));   // nearest one that has arrived
}
const accent = id => CARS.find(c => c.id === id).accent, SUNSET = '#ff9d66';
const rnd = i => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
/* the next car arrives behind a leaning tube of light */
function swap(from, to, p, now) {
  still('day-' + from); if (p <= 0) return; if (p >= 1) return still('day-' + to);
  const L = tall ? 0 : box.x, W = tall ? VW : box.w, lean = box.h * .16, x = L - lean + p * (W + 2 * lean), top = box.y, bot = box.y + box.h;
  g.save(); g.beginPath(); g.moveTo(L - lean * 3, top); g.lineTo(x + lean / 2, top); g.lineTo(x - lean / 2, bot); g.lineTo(L - lean * 3, bot); g.clip(); still('day-' + to); g.restore();
  g.save(); g.beginPath(); g.rect(0, top, VW, box.h); g.clip(); g.globalCompositeOperation = 'screen'; g.translate(x, top + box.h / 2); g.rotate(Math.atan2(lean, box.h));
  const glow = g.createLinearGradient(-W * .09, 0, W * .03, 0); glow.addColorStop(0, '#fff0'); glow.addColorStop(.72, accent(to) + '66'); glow.addColorStop(1, '#fff0');
  g.fillStyle = glow; g.fillRect(-W * .09, -box.h, W * .12, box.h * 2);
  g.fillStyle = accent(to);
  for (let i = 0; i < 150; i++) {
    const age = (rnd(i) + now * .00035 * (.6 + rnd(i + 9))) % 1, y = (rnd(i + 40) - .5) * box.h * 1.1;
    g.globalAlpha = (1 - age) * .55; g.beginPath(); g.arc(-age * W * .075, y + age * box.h * .03, W * .0013 * (.4 + rnd(i + 7)), 0, 7); g.fill();
  }
  g.globalAlpha = 1; g.shadowColor = accent(to); g.shadowBlur = W * .012; g.fillStyle = '#fff'; g.fillRect(-W * .0014, -box.h, W * .0028, box.h * 2);
  g.restore();
}
/* where a tall screen looks along the wide picture */
const along = (p, pts) => { for (let i = 1; i < pts.length; i++) if (p <= pts[i][0]) { const [a, b] = [pts[i - 1], pts[i]]; return a[1] + (b[1] - a[1]) * ease(seg(p, a[0], b[0])); } return pts.at(-1)[1]; };
const FOCUS = [[0, .47], [.45, .47], [.58, .5], [.70, .5], [.76, .28], [.815, .72], [.85, .5], [.89, .45], [.94, .2], [1, .82]];
function draw(p, now) {
  g.fillStyle = '#07080a'; g.fillRect(0, 0, VW, VH); focus = along(p, FOCUS); place();
  if (p < .10) { still('night'); still('day-civic', pic.night ? ease(seg(p, .02, .08)) : 1); }
  else if (p < .27) swap('civic', 'sienna', seg(p, .115, .24), now);
  else if (p < .44) swap('sienna', 'f150', seg(p, .28, .405), now);
  else if (p < .60) p < .45 ? still('day-f150') : frame('a', seg(p, .45, .58));
  else if (p < .845) frame('o', seg(p, .61, .77));
  else if (p < .875) { const t = seg(p, .845, .875); frame(t < .5 ? 'o' : 'l', t < .5 ? 1 : 0); g.globalAlpha = 1 - Math.abs(t * 2 - 1); g.fillStyle = '#07080a'; g.fillRect(0, 0, VW, VH); g.globalAlpha = 1; }
  else { frame('l', seg(p, .875, .97)); still('lineup', ease(seg(p, .965, .985))); }
  if (tall) for (const [y, a, b] of [[box.y - 1, 1, 0], [box.y + box.h * .8 + 1, 0, 1]]) {
    const f = g.createLinearGradient(0, y, 0, y + box.h * .2); f.addColorStop(0, `rgba(7,8,10,${a})`); f.addColorStop(1, `rgba(7,8,10,${b})`); g.fillStyle = f; g.fillRect(0, y, VW, box.h * .2 + 1);
  }
}

/* ---------- words on top ---------- */
const caps = $$('.cap'), TIMES = [[-1, -.5, .07, .10], [.10, .13, .39, .43], [.53, .565, .60, .635], [.735, .765, .82, .845], [.90, .94, 2, 3]];
const STOPS = [['Showroom', 0, 0], ['The cars', .33, .105], ['Up close', .585, .44], ['Inspection', .80, .66], ['Line-up', 1, .855]];
$('#rail').innerHTML = STOPS.map(([n, go]) => `<li><button data-go="${go}">${n}</button></li>`).join('');
$('#picks').innerHTML = [['civic', .108], ['sienna', .26], ['f150', .425]].map(([k, go]) => `<button data-go="${go}" data-car="${k}">${CARS.find(c => c.id === k).short}</button>`).join('');
const pins = $$('.pin'); let step = -1, shown = '';
function words(p) {
  caps.forEach((c, i) => { const [a, b, d, e] = TIMES[i], o = Math.min(seg(p, a, b), 1 - seg(p, d, e)); c.style.opacity = o; c.style.visibility = o ? 'visible' : 'hidden'; c.style.transform = `translateY(${p < b ? (1 - seg(p, a, b)) * 46 : -seg(p, d, e) * 30}px)`; });
  const s = STOPS.findLastIndex(x => p >= x[2]); if (s !== step) { step = s; $$('#rail button').forEach((b, i) => b.classList.toggle('on', i === s)); }
  const c = p < .18 ? 'civic' : p < .345 ? 'sienna' : p < .86 ? 'f150' : 'all';
  if (c !== shown) { shown = c; root.style.setProperty('--acc', c === 'all' ? SUNSET : accent(c)); $$('#picks button').forEach(b => b.classList.toggle('on', b.dataset.car === c)); }
  const d = cv.width / stage.clientWidth;
  pins.forEach((el, i) => {
    const o = seg(p, .765 + i * .008, .78 + i * .008) * (1 - seg(p, .825, .842)), x = (box.x + el.dataset.x * box.w) / d, y = (box.y + el.dataset.y * box.h) / d;
    el.style.opacity = o; el.style.visibility = o ? 'visible' : 'hidden'; el.style.transform = `translate(${x}px,${y}px)`;
  });
}
const span = () => track.offsetHeight - stage.offsetHeight, target = () => clamp((scrollY - track.offsetTop) / span());
function tick(now) {
  const t = target(); cur += (t - cur) * (calm ? 1 : .14); if (Math.abs(t - cur) < .00004) cur = t;
  const r = cur === t; if (r !== rest) { rest = r; dirty = true; }
  const live = !calm && (cur > .115 && cur < .24 || cur > .28 && cur < .405);
  if (scrollY < track.offsetHeight && (cur !== last || dirty || live)) { draw(cur, now); words(cur); last = cur; dirty = false; }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
document.addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) { e.preventDefault(); scrollTo({ top: track.offsetTop + b.dataset.go * span(), behavior: calm ? 'auto' : 'smooth' }); } });
}
