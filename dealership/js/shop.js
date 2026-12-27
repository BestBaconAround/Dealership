/* Cars for sale, car details and payments, trade-in, test drives, questions. */
{
let toastT; window.toast = t => { const el = $('#toast'); el.textContent = t; el.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => el.classList.remove('on'), 3400); };
const bar = $('#bar'), solid = () => bar.classList.toggle('solid', scrollY > $('#track').offsetHeight - 90); addEventListener('scroll', solid, { passive: true }); solid();
const shot = (id, n) => `img/stock-${id}-${n}.webp`;
const LABEL = { sale: 'For sale', hold: 'On hold', sold: 'Sold' };

/* ---------- list ---------- */
const f = { body: '', mode: 'price', max: { price: 1e9, month: 1e9 } };
const monthly = c => Math.round(payment(c.price).monthly);
$('#body').innerHTML = [['', 'All'], ...Object.entries(BODIES)].map(([k, n]) => `<button type="button" data-body="${k}">${n}</button>`).join('');
const heart = c => { const on = Store.s.saved.includes(c.id); return `<button class="heart" data-save="${c.id}" aria-pressed="${on}" aria-label="Save ${esc(title(c))} ${c.trim}"><svg viewBox="0 0 24 24"><path d="M12 20.5S3.5 15.6 3.5 9.4A4.6 4.6 0 0 1 12 7a4.6 4.6 0 0 1 8.5 2.4c0 6.2-8.5 11.1-8.5 11.1z"/></svg></button>`; };
function list() {
  const all = Store.cars(), key = f.mode === 'price' ? c => c.price : monthly, step = f.mode === 'price' ? 1000 : 25;
  const lo = Math.ceil(Math.min(...all.map(key)) / step) * step, hi = Math.ceil(Math.max(...all.map(key)) / step) * step, r = $('#max');
  r.min = lo; r.max = hi; r.step = step; r.value = Math.min(f.max[f.mode], hi);
  $('#maxl').textContent = +r.value >= hi ? 'Any budget' : `Up to ${usd(r.value)}${f.mode === 'month' ? ' a month' : ''}`; r.setAttribute('aria-valuetext', $('#maxl').textContent);
  const sort = { new: (a, b) => b.year - a.year || a.miles - b.miles, low: (a, b) => a.price - b.price, high: (a, b) => b.price - a.price, miles: (a, b) => a.miles - b.miles }[$('#sort').value];
  const show = all.filter(c => (!f.body || c.body === f.body) && (!$('#fuel').value || c.fuel === $('#fuel').value) && (key(c) <= +r.value || +r.value >= hi) && (!$('#saved').checked || Store.s.saved.includes(c.id))).sort(sort).sort((a, b) => (a.status === 'sold') - (b.status === 'sold'));
  $$('#body button').forEach(b => { b.classList.toggle('on', b.dataset.body === f.body); b.setAttribute('aria-pressed', b.dataset.body === f.body); });
  $$('[data-mode]').forEach(b => { b.classList.toggle('on', b.dataset.mode === f.mode); b.setAttribute('aria-pressed', b.dataset.mode === f.mode); });
  $('#count').textContent = `${show.length} of ${all.length} cars` + (Store.s.trade ? `, monthly figures include your ${usd(Store.s.trade)} trade-in` : '');
  $('#grid').innerHTML = show.map(c => {
    const p = [usd(c.price), usd(monthly(c)) + ' a month']; if (f.mode === 'month') p.reverse();
    return `<article class="car ${c.status}" style="--acc:${PAINTS[c.paint].accent}"><a href="#${c.id}"><figure><img src="${shot(c.id, 1)}" alt="${PAINTS[c.paint].name} ${esc(title(c))}, front" loading="lazy"><img src="${shot(c.id, 2)}" alt="" loading="lazy">${c.status === 'sale' ? '' : `<span class="tagx">${LABEL[c.status]}</span>`}</figure><h3>${esc(title(c))} ${c.trim}</h3><span class="p">${p[0]}</span><small>${num(c.miles)} mi, ${c.fuel.toLowerCase()}, ${BODIES[c.body].toLowerCase()}</small><small>${p[1]}</small></a>${heart(c)}</article>`;
  }).join('') || `<div class="none"><b>No cars fit all of that.</b><br><button class="ghost" id="clear">Clear filters</button></div>`;
}
function clear() { f.body = ''; f.max = { price: 1e9, month: 1e9 }; $('#fuel').value = ''; $('#saved').checked = false; list(); }
$('#filters').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if ('body' in b.dataset) f.body = b.dataset.body; if (b.dataset.mode) f.mode = b.dataset.mode; list(); });
$('#max').oninput = e => { f.max[f.mode] = +e.target.value; list(); }; for (const id of ['#fuel', '#sort', '#saved']) $(id).onchange = list;
const toggleSave = id => { const s = Store.s.saved, i = s.indexOf(id); i < 0 ? s.push(id) : s.splice(i, 1); Store.commit(); };
$('#grid').addEventListener('click', e => { const h = e.target.closest('[data-save]'); if (h) { const id = h.dataset.save; toggleSave(id); $(`#grid [data-save="${id}"]`)?.focus(); } if (e.target.id === 'clear') clear(); });

/* ---------- one car ---------- */
const box = $('#detail'), plan = { down: 5000, term: 60, tier: 1 }; let open = null;
function sums() {
  const c = Store.car(open), max = Math.floor(c.price * .8 / 500) * 500, down = Math.min(plan.down, max), m = payment(c.price, { ...plan, down });
  $('#k-mo').textContent = m.loan ? usd(m.monthly) + ' a month' : 'Nothing to borrow'; $('#k-downl').textContent = usd(down);
  $('#k-fine').textContent = `${usd(m.total)} with ${usd(m.tax)} tax and ${usd(DEALER.docFee)} fee` + (Store.s.trade ? `, less your ${usd(Store.s.trade)} trade-in` : '') + `. You borrow ${usd(m.loan)}. Sample rates, not an offer of credit.`;
}
function detail(c) {
  const fresh = !box.open || open !== c.id, at = fresh ? 0 : $('.shots').scrollLeft; open = c.id; box.style.setProperty('--acc', PAINTS[c.paint].accent);
  const max = Math.floor(c.price * .8 / 500) * 500, off = c.status !== 'sale';
  box.innerHTML = `<button class="x" data-close aria-label="Close">×</button>
<div class="gal"><div><div class="shots" tabindex="0" aria-label="Photos">${['front', 'side', 'rear'].map((v, i) => `<img src="${shot(c.id, i + 1)}" alt="${esc(title(c))}, ${v}">`).join('')}</div><div class="arr"><button data-slide="-1" aria-label="Previous photo">←</button><button data-slide="1" aria-label="Next photo">→</button></div></div>
<div class="info"><div><h3>On this car</h3><ul>${c.feats.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div><div><h3>The basics</h3><ul><li>${PAINTS[c.paint].name} paint</li><li>${c.owners === 1 ? 'One owner' : c.owners + ' owners'}</li><li>Tows ${num(c.tow)} lb</li><li>${c.seats} seats</li><li>Automatic</li></ul></div>
<div class="rep"><b>${c.score}<small>/150</small></b><p><strong>Inspection checks passed.</strong> ${esc(c.note)}</p></div></div></div>
<div class="buy"><h2 class="w">${esc(title(c))}</h2><p>${c.trim}, ${BODIES[c.body].toLowerCase()}</p><div class="big">${usd(c.price)}${off ? `<small>${LABEL[c.status]}${c.status === 'hold' ? '. You can still ask to be next in line.' : '.'}</small>` : ''}</div>
<dl class="spec"><div><dt>Miles</dt><dd>${num(c.miles)}</dd></div><div><dt>Power</dt><dd>${c.power} hp</dd></div><div><dt>${c.fuel}</dt><dd>${c.economy}</dd></div></dl>
<div class="calc"><div class="mo"><strong>Your payment</strong><b id="k-mo"></b></div><label>Down payment <span id="k-downl"></span><input type="range" id="k-down" min="0" max="${max}" step="500" value="${Math.min(plan.down, max)}"></label>
<div class="two"><label>Months<select id="k-term">${DEALER.terms.map(t => `<option ${t === plan.term ? 'selected' : ''}>${t}</option>`).join('')}</select></label><label>Credit<select id="k-tier">${DEALER.rates.map((r, i) => `<option value="${i}" ${i === plan.tier ? 'selected' : ''}>${r[0]}, ${r[1]}%</option>`).join('')}</select></label></div><p class="fine" id="k-fine"></p></div>
<div class="act"><button class="go" data-drive="${c.id}" ${off ? 'disabled' : ''}>Test drive</button><button class="ghost" data-hold="${c.id}" ${c.status === 'sold' ? 'disabled' : ''}>${off ? 'Ask about it' : 'Hold it for 48 hours'}</button></div></div>`;
  $('#k-down').oninput = e => { plan.down = +e.target.value; sums(); }; $('#k-term').onchange = e => { plan.term = +e.target.value; sums(); }; $('#k-tier').onchange = e => { plan.tier = +e.target.value; sums(); };
  sums(); if (!box.open) box.showModal(); $('.shots').scrollLeft = at; if (fresh) box.scrollTop = 0;
}
box.addEventListener('click', e => {
  const s = e.target.closest('[data-slide]'), h = e.target.closest('[data-hold]');
  if (s) { const w = $('.shots'), n = Math.round(w.scrollLeft / w.clientWidth) + +s.dataset.slide; w.scrollTo({ left: (n + 3) % 3 * w.clientWidth, behavior: calm ? 'auto' : 'smooth' }); }
  if (h) { const c = Store.car(h.dataset.hold); if (c.status === 'sale') drive(c.id, 'Hold'); else ask(c); }
});
function ask(c) { box.close(); $('#q-text').value = `Is the ${title(c)} ${c.trim} in ${PAINTS[c.paint].name} still on hold? I'd like to be next in line.`; $('#visit').scrollIntoView(); $('#q-name').focus({ preventScroll: true }); }
/* each car has its own link, e.g. #f3-ember */
const plain = () => { try { history.replaceState(null, '', location.pathname + location.search); } catch { location.hash = 'cars'; } };
const route = () => { const c = Store.car(location.hash.slice(1)); if (c) detail(c); else if (box.open) box.close(); };
addEventListener('hashchange', route); box.addEventListener('close', () => { if (Store.car(location.hash.slice(1))) plain(); });

/* every dialog: the cross and a click on the backdrop both close it */
$$('dialog').forEach(d => { let down; d.addEventListener('pointerdown', e => down = e.target === d); d.addEventListener('click', e => { const r = d.getBoundingClientRect(), outside = e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom; if (e.target.closest('[data-close]') || (e.target === d && down && outside)) d.close(); }); });

/* ---------- test drives and holds share one form ---------- */
const dr = $('#drive'), pick = {}; let kind = 'Test drive', days = [];
function nextDays() {
  const out = []; for (let i = 1; out.length < 4; i++) { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + i); if (DEALER.hours[d.getDay()]) out.push({ d, key: d.toDateString(), day: d.toLocaleDateString('en-US', { weekday: 'long' }), short: d.toLocaleDateString('en-US', { weekday: 'short' }), date: d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) }); } return out;
}
const taken = (h, i) => { const k = days[i]?.key; return Store.leads().some(l => l.slot === `${k} ${h}` && l.car === pick.car && l.st !== 'Closed'); };
function slots() {
  const [a, b] = pick.day == null ? [10, 17] : DEALER.hours[days[pick.day].d.getDay()], all = []; for (let h = a + 1; h < b; h += b - a > 8 ? 2 : 1) all.push(h);
  if (pick.hour && (!all.includes(pick.hour) || taken(pick.hour, pick.day))) pick.hour = null;
  $('#d-days').innerHTML = days.map((d, i) => `<button type="button" data-day="${i}" aria-pressed="${pick.day === i}" class="${pick.day === i ? 'on' : ''}">${d.short}<small>${d.date}</small></button>`).join('');
  $('#d-hours').innerHTML = all.slice(0, 8).map(h => `<button type="button" data-hour="${h}" aria-pressed="${pick.hour === h}" class="${pick.hour === h ? 'on' : ''}" ${taken(h, pick.day) ? 'disabled' : ''}>${clock(h).replace(':00', '')}</button>`).join('');
  const c = Store.car(pick.car); $('#d-pic').style.backgroundImage = `url(${shot(c.id, 1)})`; dr.style.setProperty('--acc', PAINTS[c.paint].accent);
}
function drive(id, k = 'Test drive') {
  const cars = Store.cars().filter(c => c.status === 'sale'); if (!cars.length) return toast('Every car is on hold or sold right now');
  kind = k; days = nextDays(); pick.car = cars.some(c => c.id === id) ? id : cars[0].id; pick.day ??= null;
  $('#d-car').innerHTML = cars.map(c => `<option value="${c.id}" ${c.id === pick.car ? 'selected' : ''}>${esc(title(c))} ${c.trim}, ${PAINTS[c.paint].name}</option>`).join('');
  const hold = k === 'Hold'; $('#df .w').textContent = hold ? 'Hold it for 48 hours' : 'Take it for a drive'; $('#df .go').textContent = hold ? 'Hold this car' : 'Book the drive'; $$('#df fieldset').forEach(x => x.hidden = hold);
  $('#df .fine').textContent = hold ? 'No deposit. Demo: nothing is sent.' : 'Bring a driving license. Demo: nothing is sent.'; dr.setAttribute('aria-label', $('#df .w').textContent);
  $('#d-err').textContent = ''; $('#df').hidden = false; $('#d-done').hidden = true; slots(); if (box.open) box.close(); dr.showModal();
}
$('#d-car').onchange = e => { pick.car = e.target.value; slots(); };
$('#df').addEventListener('click', e => { const b = e.target.closest('[data-day],[data-hour]'); if (!b) return; const q = b.dataset.day ? `[data-day="${b.dataset.day}"]` : `[data-hour="${b.dataset.hour}"]`; if (b.dataset.day) pick.day = +b.dataset.day; else pick.hour = +b.dataset.hour; slots(); $('#df ' + q)?.focus(); });
$('#d-phone').oninput = e => { if (e.inputType === 'deleteContentBackward') return; const d = e.target.value.replace(/\D/g, '').slice(0, 10); e.target.value = d.length < 4 ? d : `(${d.slice(0, 3)}) ${d.slice(3, 6)}${d.length > 6 ? '-' + d.slice(6) : ''}`; };
$('#df').onsubmit = e => {
  e.preventDefault(); const hold = kind === 'Hold', n = $('#d-name').value.trim(), ph = $('#d-phone').value, c = Store.car(pick.car);
  const miss = !hold && pick.day == null ? 'Pick a day.' : !hold && !pick.hour ? 'Pick a time.' : !n ? 'Add your name.' : ph.replace(/\D/g, '').length < 10 ? 'Add a 10-digit phone number.' : '';
  $('#d-err').textContent = miss; if (miss) return;
  const day = days[pick.day], when = hold ? '48 hours' : `${day.day}, ${clock(pick.hour)}`, first = esc(n.split(' ')[0]);
  Store.addLead({ n, contact: ph, kind, car: c.id, what: hold ? 'Held for 48 hours' : `${day.day}, ${day.date}, ${clock(pick.hour)}`, st: 'Booked', slot: hold ? '' : `${day.key} ${pick.hour}` });
  if (hold) Store.setCar(c.id, { status: 'hold' });
  $('#df').hidden = true; const d = $('#d-done'); d.hidden = false;
  d.innerHTML = `<h2 class="w">${hold ? `It's yours to think about, ${first}.` : `See you ${day.day}, ${first}.`}</h2><p>${hold ? 'Nobody else can buy the' : `${clock(pick.hour)}, in the`} ${esc(title(c))} ${c.trim} in ${PAINTS[c.paint].name}.</p><p class="fine">Sample of the text a customer would get:</p><div class="sms">Hi ${first}, ${hold ? `the ${esc(title(c))} is on hold for you for 48 hours.` : `your ${esc(title(c))} will be warmed up for ${when}.`} Reply here with any questions. ${DEALER.name}</div><button class="go" data-close>Done</button>`;
  pick.day = pick.hour = null; $('#d-name').value = $('#d-phone').value = '';
};
document.addEventListener('click', e => { const b = e.target.closest('[data-drive]'); if (b) drive(b.dataset.drive); });

/* ---------- trade-in: a simple sample formula ---------- */
const Y = new Date().getFullYear(); $('#t-year').innerHTML = Array.from({ length: 18 }, (_, i) => `<option ${i === 7 ? 'selected' : ''}>${Y - i}</option>`).join('');
function worth() {
  const age = Y - $('#t-year').value, mi = +$('#t-miles').value.replace(/\D/g, ''), v = $('#t-body').value * .87 ** age * clamp(1 - (mi - age * 12000) / 260000, .55, 1.2) * $('#t-cond').value;
  return Math.max(500, Math.round(v / 100) * 100);
}
function trade() { const v = worth(), on = Store.s.trade === v; $('#t-out').innerHTML = `${usd(Math.round(v * .94 / 100) * 100)} to ${usd(Math.round(v * 1.06 / 100) * 100)}<small>Sample estimate. We'd confirm it in person in about 20 minutes.</small>`; $('#t-use').textContent = on ? 'Remove it from the price' : 'Take it off the price'; }
$('#tf').oninput = e => { if (e.target.id === 't-miles') { const d = e.target.value.replace(/\D/g, '').slice(0, 6); e.target.value = d ? num(d) : ''; } trade(); };
$('#tf').onsubmit = e => { e.preventDefault(); const v = worth(), on = Store.s.trade === v; Store.s.trade = on ? 0 : v; Store.commit(); toast(on ? 'Trade-in removed' : `${usd(v)} now comes off every monthly payment`); };
$('#t-send').onclick = () => { $('#q-text').value = `I'd like a firm offer on my ${$('#t-year').value} ${$('#t-body').selectedOptions[0].text}, ${$('#t-miles').value || 0} miles, condition: ${$('#t-cond').selectedOptions[0].text.toLowerCase()}.`; $('#qf').dataset.kind = 'Trade-in'; $('#visit').scrollIntoView(); $('#q-name').focus({ preventScroll: true }); };

/* ---------- visit ---------- */
const now = new Date(), hrs = DEALER.hours[now.getDay()], isOpen = hrs && now.getHours() >= hrs[0] && now.getHours() < hrs[1], WD = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const nextOpen = () => { if (hrs && now.getHours() < hrs[0]) return `today at ${clock(hrs[0])}`; for (let i = 1; i < 8; i++) { const d = (now.getDay() + i) % 7; if (DEALER.hours[d]) return `${i === 1 ? 'tomorrow' : WD[d]} at ${clock(DEALER.hours[d][0])}`; } };
$('#open').textContent = isOpen ? `Open now until ${clock(hrs[1])}` : `Closed now. Opens ${nextOpen()}`; $('#open').classList.toggle('yes', !!isOpen);
$('#addr').innerHTML = [...DEALER.address, DEALER.phone, DEALER.email].map(esc).join('<br>');
$('#hours tbody').innerHTML = [1, 2, 3, 4, 5, 6, 0].map(d => `<tr class="${d === now.getDay() ? 'now' : ''}"><td>${WD[d]}</td><td>${DEALER.hours[d] ? DEALER.hours[d].map(clock).join(' to ') : 'Closed'}</td></tr>`).join('');
$('#qf').onsubmit = e => { e.preventDefault(); const n = $('#q-name').value.trim(), what = $('#q-text').value.trim(), contact = $('#q-contact').value.trim(); if (!n || !what || !contact) return toast('Fill in all three boxes first'); Store.addLead({ n, contact, what, kind: e.target.dataset.kind || 'Question' }); delete e.target.dataset.kind; e.target.reset(); toast('Sent. Sign in as the owner to see it arrive'); };

const refresh = () => { list(); trade(); if (box.open) detail(Store.car(open)); };
Store.onChange(refresh); refresh(); route();
}
