/* The playable parts: find a car, drag race, upgrades and payments. */
{
const options = (el, cars, id) => { el.innerHTML = cars.map(c => `<option value="${c.id}" ${c.id === id ? 'selected' : ''}>${esc(full(c))}, ${c.color}</option>`).join(''); };

/* ---------- find a car: three dials and a roller door ---------- */
const DIALS = [
  ['Budget', [['Any', 0, 1e9], ['Under $15k', 0, 15000], ['$15k to $25k', 15000, 25000], ['Over $25k', 25000, 1e9]], 0],
  ['Body', [['Any', ''], ...Object.entries(BODIES).map(([k, n]) => [n, k])], 0],
  ['Fuel', [['Any', ''], ['Gas', 'Gas'], ['Hybrid', 'Hybrid']], 0],
];
const at = DIALS.map(d => d[2]), touched = new Set(), door = $('#door'), lamps = $('#lamps'), chev = d => `<svg viewBox="0 0 10 16" aria-hidden="true"><path d="${d < 0 ? 'M8 1L2 8l6 7' : 'M2 1l6 7-6 7'}"/></svg>`;
$('#dials').innerHTML = DIALS.map(([n], i) => `<div role="group" aria-label="${n}"><span>${n}</span><button data-dial="${i}" data-by="-1" aria-label="Previous ${n.toLowerCase()}">${chev(-1)}</button><b id="dial${i}" aria-live="polite"></b><button data-dial="${i}" data-by="1" aria-label="Next ${n.toLowerCase()}">${chev(1)}</button></div>`).join('');
function dials() { DIALS.forEach((d, i) => { $('#dial' + i).textContent = d[1][at[i]][0]; lamps.children[i].classList.toggle('on', touched.has(i)); }); }
$('#dials').onclick = e => { const b = e.target.closest('button'); if (!b) return; const i = +b.dataset.dial, n = DIALS[i][1].length; at[i] = (at[i] + +b.dataset.by + n) % n; touched.add(i); door.classList.remove('up'); lamps.classList.remove('ok'); $('#found a')?.setAttribute('inert', ''); dials(); };
let lifting;
$('#lift').onclick = () => {
  const [, lo, hi] = DIALS[0][1][at[0]], body = DIALS[1][1][at[1]][1], fuel = DIALS[2][1][at[2]][1];
  const miss = c => (body && c.body !== body ? 3 : 0) + (fuel && c.fuel !== fuel ? 2 : 0) + (c.price < lo ? 1 + (lo - c.price) / 1e4 : c.price > hi ? 1.5 + (c.price - hi) / 5e3 : 0);
  const best = Store.cars().filter(c => c.status === 'sale').sort((a, b) => miss(a) - miss(b) || a.miles - b.miles)[0];
  if (!best) return toast('Every car is on hold or sold right now');
  const show = () => {
    const exact = !miss(best);
    $('#found').innerHTML = `<img src="${shot(best.id, 1)}" alt=""><a href="#${best.id}"><p class="eye">${exact ? 'Your match' : 'Closest we have'}</p><h3>${esc(full(best))}</h3><p>${usd(best.price)}, ${num(best.miles)} mi, ${best.fuel.toLowerCase()}</p></a>`;
    lamps.classList.add('ok'); lifting = setTimeout(() => door.classList.add('up'), calm ? 0 : 420);
  };
  clearTimeout(lifting); const shut = !door.classList.contains('up'); door.classList.remove('up'); lifting = setTimeout(show, shut || calm ? 0 : 1300);
};
dials();

/* ---------- drag race: runs from each car's own times ---------- */
const lane = [$('#l1'), $('#l2')], pickers = [$('#r1'), $('#r2')], SPEED = 3; let raf = 0, timers = [];
const TRAILER = 3000, tows = c => $('#tow').checked && c.tow >= TRAILER;
/* same power moving more weight: times grow with the cube root of the weight */
const slow = c => tows(c) ? Math.cbrt((c.weight + TRAILER) / c.weight) : 1;
const racer = i => { const c = Store.car(pickers[i].value), k = slow(c); return { c, T: c.quarter * k, zero: c.zero * k }; };
function put(i, x, v) { const run = $('.run', lane[i]), w = lane[i].clientWidth * .94 - 5, car = $('img', run).clientWidth || 160; run.style.transform = `translateX(${8 + x * (w - car - 8)}px)`; run.style.setProperty('--v', v); }
function grid() {
  cancelAnimationFrame(raf); timers.forEach(clearTimeout); timers = []; $('#tree').className = ''; $$('#tree i').forEach(i => i.className = ''); $('#rgo').disabled = false; $('#rw').textContent = ''; $('#rt').textContent = '0.00 s';
  for (const i of [0, 1]) { const { c, T, zero } = racer(i), img = $('img', lane[i]); img.src = `img/race-${c.id}.webp`; img.alt = full(c); img.onload = () => put(i, 0, 0); $('.run', lane[i]).classList.toggle('tow', tows(c)); $('span', lane[i]).textContent = ''; put(i, 0, 0); $('#f' + (i + 1)).innerHTML = `<b>${esc(full(c))}</b>0–60 in ${zero.toFixed(1)}s, quarter mile in ${T.toFixed(1)}s, ${c.power} hp${$('#tow').checked && !tows(c) ? '. Not rated to tow, so it runs without' : ''}`; }
}
pickers.forEach((el, i) => { el.innerHTML = CARS.map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join(''); el.value = ['f150', 'sienna'][i]; }); for (const el of [...pickers, $('#tow')]) el.onchange = grid; addEventListener('resize', () => { if (!$('#rgo').disabled) grid(); });
$('#rf').onsubmit = e => {
  e.preventDefault(); grid(); $('#rgo').disabled = true; const R = [racer(0), racer(1)], lamp = $$('#tree i'), end = Math.max(R[0].T, R[1].T);
  lamp.forEach((l, i) => timers.push(setTimeout(() => l.classList.add('on'), 350 * i)));
  timers.push(setTimeout(() => {
    $('#tree').classList.add('gone'); let t0;
    const step = now => {
      t0 ??= now; const t = calm ? end : Math.min(end, (now - t0) / 1000 * SPEED); $('#rt').textContent = t.toFixed(2) + ' s';
      R.forEach((r, i) => { const u = Math.min(1, t / r.T); put(i, u ** 1.6, u < 1 ? u ** .6 : 0); if (u === 1) $('span', lane[i]).textContent = r.T.toFixed(2) + ' s'; });
      if (t < end) raf = requestAnimationFrame(step);
      else { const d = Math.abs(R[0].T - R[1].T), w = R[0].T < R[1].T ? R[0].c : R[1].c; $('#rw').textContent = d < .005 ? 'Dead heat.' : `${full(w)} by ${d.toFixed(2)} s`; $('#rgo').disabled = false; }
    }; raf = requestAnimationFrame(step);
  }, 1050));
};
grid();

/* ---------- upgrades and payments talk about the same car ---------- */
let mine = 'f150'; const plan = { down: 2000, term: 60, apr: DEALER.rates[1][1] };
$('#u-lead').textContent = `Every one is optional. Pick ${BUNDLE.count} or more and they’re all ${BUNDLE.off * 100}% off.`;
function upgrades(c) {
  const b = build(c), base = payment(c.price, plan).monthly, left = BUNDLE.count - b.picked.length, more = payment(c.price + b.total, plan).monthly - base;
  $('#u-pic').src = shot(c.id, 1); $('#u-pic').alt = `${c.color} ${full(c)}`;
  $('#u-sum').innerHTML = `<div><dt>${esc(full(c))}</dt><dd>${usd(c.price)}</dd></div>${b.picked.map(u => `<div><dt>${esc(u.name)}</dt><dd>${usd(u.price)}</dd></div>`).join('')}${b.off ? `<div class="save"><dt>${BUNDLE.off * 100}% off upgrades</dt><dd>−${usd(b.off)}</dd></div>` : ''}<div class="tot"><dt>Before tax and fees</dt><dd>${usd(c.price + b.total)}</dd></div><div><dt>${b.picked.length ? (left > 0 ? `Add ${left} more for ${BUNDLE.off * 100}% off` : 'Upgrades add') : 'Nothing added yet'}</dt><dd>${more > 0 ? `+${usd(more)} a month` : ''}</dd></div>`;
  const list = fits(c); $('#u-list').innerHTML = [...new Set(list.map(u => u.group))].map(g => `<h3>${g}</h3><div class="ups">${list.filter(u => u.group === g).map(u => `<button class="up" data-up="${u.id}" aria-pressed="${b.has(u.id)}"><i></i><b>${esc(u.name)}</b><em>${usd(u.price)}</em><small>${esc(u.text)}</small><small>+${usd(payment(c.price + u.price, plan).monthly - base)}/mo</small></button>`).join('')}</div>`).join('');
  $('#u-go').disabled = !b.picked.length || c.status !== 'sale'; $('#u-go').textContent = c.status === 'sale' ? 'Ask for this build' : c.status === 'hold' ? 'This car is on hold' : 'This car is sold';
}
$('#p-term').innerHTML = DEALER.terms.map(t => `<button type="button" data-term="${t}">${t} mo</button>`).join('');
function pay(c) {
  const b = build(c), price = c.price + b.total, max = Math.floor(price * .8 / 500) * 500, down = Math.min(plan.down, max), m = payment(price, { ...plan, down });
  $('#p-down').max = max; $('#p-down').value = down; $('#p-downl').textContent = usd(down); $('#p-apr').value = plan.apr; $('#p-aprl').textContent = plan.apr.toFixed(1) + '%';
  $$('#p-term button').forEach(x => { const on = +x.dataset.term === plan.term; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); });
  $('#p-mo').textContent = usd(m.monthly);
  $('#p-fine').innerHTML = [`Car ${usd(c.price)}`, b.picked.length && `${b.picked.length} upgrade${b.picked.length > 1 ? 's' : ''} ${usd(b.total)}`, `Tax ${usd(m.tax)}, fee ${usd(DEALER.docFee)}`, Store.s.trade && `Trade-in −${usd(Store.s.trade)}`, `You borrow ${usd(m.loan)}`].filter(Boolean).join('<br>');
}
function both() { const c = Store.car(mine); options($('#u-car'), Store.cars().filter(x => x.status !== 'sold' || x.id === mine), mine); options($('#p-car'), Store.cars().filter(x => x.status !== 'sold' || x.id === mine), mine); upgrades(c); pay(c); }
for (const id of ['#u-car', '#p-car']) $(id).onchange = e => { mine = e.target.value; both(); };
$('#u-list').onclick = e => { const b = e.target.closest('[data-up]'); if (b) { Store.toggleUpgrade(mine, b.dataset.up); $(`#u-list [data-up="${b.dataset.up}"]`).focus({ preventScroll: true }); } };
$('#u-go').onclick = () => drive(mine, 'Build');
$('#p-down').oninput = e => { plan.down = +e.target.value; both(); }; $('#p-apr').oninput = e => { plan.apr = +e.target.value; both(); }; $('#p-term').onclick = e => { const b = e.target.closest('button'); if (b) { plan.term = +b.dataset.term; both(); } };
phone($('#p-phone'));
$('#pf').onsubmit = e => {
  e.preventDefault(); const c = Store.car(mine), n = $('#p-name').value.trim(), ph = $('#p-phone').value; if (!n) return toast('Add your name'); if (ph.replace(/\D/g, '').length < 10) return toast('Add a 10-digit phone number');
  Store.addLead({ n, contact: ph, kind: 'Payment', car: c.id, ups: build(c).picked.map(u => u.id), what: `${$('#p-mo').textContent} a month, ${$('#p-downl').textContent} down, ${plan.term} months` }); e.target.reset(); both(); toast('Sent. Sign in as the owner to see it arrive');
};
document.addEventListener('click', e => { const b = e.target.closest('[data-build]'); if (b) { $$('dialog[open]').forEach(d => d.close()); mine = b.dataset.build; both(); $('#upgrades').scrollIntoView(); } });
Store.onChange(both); both();
}
