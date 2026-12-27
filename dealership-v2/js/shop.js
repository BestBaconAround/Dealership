/* Film cards, cars for sale, car details, trade-in, test drives and questions. */
{
let toastT; window.toast = t => { const el = $('#toast'); el.textContent = t; el.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => el.classList.remove('on'), 3400); };
const bar = $('#bar'), solid = () => bar.classList.toggle('solid', scrollY > $('#track').offsetHeight - 90); addEventListener('scroll', solid, { passive: true });
window.shot = (id, n) => `img/stock-${id}-${n}.webp`;
window.full = c => `${title(c)} ${c.trim}`;
const LABEL = { sale: 'For sale', hold: 'On hold', sold: 'Sold' };
window.phone = el => el.addEventListener('input', e => { if (e.inputType === 'deleteContentBackward') return; const d = el.value.replace(/\D/g, '').slice(0, 10); el.value = d.length < 4 ? d : `(${d.slice(0, 3)}) ${d.slice(3, 6)}${d.length > 6 ? '-' + d.slice(6) : ''}`; });

/* ---------- cards over the film: when each one shows, and what it says ---------- */
const TIMES = [['.325 .345 .385 .398', '.425 .44 .475 .487'], ['.59 .61 .65 .662', '.69 .705 .74 .752'], ['.85 .87 .91 .922', '.95 .965 2 3']];
function cards() {
  $('#film-cards').innerHTML = FEATURED.map(([id, inside], i) => { const c = Store.car(id), [a, b] = TIMES[i]; return `<div class="fc r" data-at="${a}"><p class="eye">On the lot, ${i + 1} of 3</p><h2>${esc(full(c))}</h2><p>${esc(c.line)}</p><dl><div><dt>Price</dt><dd>${usd(c.price)}</dd></div><div><dt>Miles</dt><dd>${num(c.miles)}</dd></div><div><dt>0–60</dt><dd>${c.zero}s</dd></div></dl><p class="mono">${c.power} hp, ${c.fuel.toLowerCase()}, ${c.color.toLowerCase()}${c.status === 'sale' ? '' : `. ${LABEL[c.status]}`}</p><a class="pill" href="#${id}">See this car</a></div>
<div class="fc l" data-at="${b}"><p class="eye">Inside the ${esc(c.name)}</p><h2>${c.power} hp. ${c.zero}s to 60.</h2><p>${esc(inside)}</p><button class="pill" data-drive="${id}">Book a drive</button></div>`; }).join('');
}

/* ---------- list ---------- */
const f = { body: '', max: 1e9 };
$('#body').innerHTML = [['', 'All'], ...Object.entries(BODIES)].map(([k, n]) => `<button type="button" data-body="${k}">${n}</button>`).join('');
const heart = c => `<button class="heart" data-save="${c.id}" aria-pressed="${Store.s.saved.includes(c.id)}" aria-label="Save ${esc(full(c))}"><svg viewBox="0 0 24 24"><path d="M12 20.5S3.5 15.6 3.5 9.4A4.6 4.6 0 0 1 12 7a4.6 4.6 0 0 1 8.5 2.4c0 6.2-8.5 11.1-8.5 11.1z"/></svg></button>`;
function list() {
  const all = Store.cars(), hi = Math.ceil(Math.max(...all.map(c => c.price)) / 1000) * 1000, r = $('#max');
  r.min = Math.ceil(Math.min(...all.map(c => c.price)) / 1000) * 1000; r.max = hi; r.value = Math.min(f.max, hi); $('#maxl').textContent = +r.value >= hi ? 'Any' : 'Up to ' + usd(r.value);
  const sort = { new: (a, b) => b.year - a.year || a.miles - b.miles, low: (a, b) => a.price - b.price, high: (a, b) => b.price - a.price, miles: (a, b) => a.miles - b.miles }[$('#sort').value];
  const show = all.filter(c => (!f.body || c.body === f.body) && (!$('#fuel').value || c.fuel === $('#fuel').value) && (c.price <= +r.value || +r.value >= hi) && (!$('#saved').checked || Store.s.saved.includes(c.id))).sort(sort).sort((a, b) => (a.status === 'sold') - (b.status === 'sold'));
  $$('#body button').forEach(b => { const on = b.dataset.body === f.body; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  $('#filters').hidden = all.length < 6;   // a short list needs no filters
  $('#count').textContent = `${show.length === all.length ? '' : show.length + ' of '}${all.length} cars`;
  $('#grid').innerHTML = show.map(c => `<article class="car ${c.status}"><a href="#${c.id}"><figure><img src="${shot(c.id, 1)}" alt="${c.color} ${esc(title(c))}, front" loading="lazy"><img src="${shot(c.id, 2)}" alt="" loading="lazy">${c.status === 'sale' ? '' : `<span class="tagx">${LABEL[c.status]}</span>`}</figure><div><h3>${esc(full(c))}</h3><p><b>${usd(c.price)}</b> or ${usd(payment(c.price).monthly)} a month</p><p>${num(c.miles)} mi, ${c.fuel.toLowerCase()}, ${BODIES[c.body].toLowerCase()}</p></div></a>${heart(c)}</article>`).join('')
    || `<div class="none"><b>No cars fit all of that.</b><br><button class="ghost" id="clear">Clear filters</button></div>`;
}
$('#body').onclick = e => { const b = e.target.closest('button'); if (b) { f.body = b.dataset.body; list(); } };
$('#max').oninput = e => { f.max = +e.target.value >= +e.target.max ? 1e9 : +e.target.value; list(); }; for (const id of ['#fuel', '#sort', '#saved']) $(id).onchange = list;
$('#grid').addEventListener('click', e => {
  const h = e.target.closest('[data-save]');
  if (h) { const id = h.dataset.save, s = Store.s.saved, i = s.indexOf(id); i < 0 ? s.push(id) : s.splice(i, 1); Store.commit(); $(`#grid [data-save="${id}"]`)?.focus(); }
  if (e.target.id === 'clear') { f.body = ''; f.max = 1e9; $('#fuel').value = ''; $('#saved').checked = false; list(); }
});

/* ---------- one car ---------- */
const box = $('#detail'); let open = null;
function detail(c) {
  const fresh = !box.open || open !== c.id, keep = q => fresh ? 0 : $(q)?.[q === '.shots' ? 'scrollLeft' : 'scrollTop'] || 0, at = [keep('.shots'), keep('.buy'), keep('.mini'), box.scrollTop]; open = c.id;
  const off = c.status !== 'sale', b = build(c), m = payment(c.price + b.total);
  box.innerHTML = `<button class="x" data-close aria-label="Close">×</button>
<div class="gal"><div class="shots" tabindex="0" aria-label="Photos">${['front', 'side', 'rear'].map((v, i) => `<img src="${shot(c.id, i + 1)}" alt="${esc(title(c))}, ${v}">`).join('')}</div><div class="arr"><button data-slide="-1" aria-label="Previous photo">←</button><button data-slide="1" aria-label="Next photo">→</button></div>
<div class="info"><div><h3>On this car</h3><ul>${c.feats.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div><div><h3>The basics</h3><ul><li>${c.color} paint</li><li>${c.owners === 1 ? 'One owner' : c.owners + ' owners'}</li><li>${c.tow ? `Tows up to ${num(c.tow)} lb` : 'Not rated for towing'}</li><li>${c.seats} seats</li><li>${c.fuel}, ${c.economy}</li></ul></div><p class="rep"><b>${c.score} of 150 inspection checks passed.</b> ${esc(c.note)}</p></div></div>
<div class="buy"><h2>${esc(full(c))}</h2><p>${esc(c.line)}</p><div class="big">${usd(c.price)}${off ? `<small>${LABEL[c.status]}${c.status === 'hold' ? '. You can still ask to be next in line.' : '.'}</small>` : ''}</div>
<dl class="spec"><div><dt>Miles</dt><dd>${num(c.miles)}</dd></div><div><dt>Power</dt><dd>${c.power} hp</dd></div><div><dt>0–60</dt><dd>${c.zero}s</dd></div><div><dt>¼ mile</dt><dd>${c.quarter}s</dd></div></dl>
<h3>Add upgrades</h3><div class="mini">${fits(c).map(u => `<button data-up="${u.id}" aria-pressed="${b.has(u.id)}"><i></i><span>${esc(u.name)}</span><em>${usd(u.price)}</em></button>`).join('')}</div>
<div class="with"><span>${b.picked.length ? `With ${b.picked.length} upgrade${b.picked.length > 1 ? 's' : ''}` : 'As it stands'}</span><b>${usd(m.monthly)} a month</b></div>
<p class="fine">${b.off ? `${usd(c.price + b.total)} after ${usd(b.off)} off your upgrades. ` : b.picked.length ? `${usd(c.price + b.total)} in all. Pick ${BUNDLE.count} and upgrades are ${BUNDLE.off * 100}% off. ` : ''}$2,000 down, 60 months, sample ${DEALER.rates[1][1]}% APR, with tax and fees.</p>
<div class="act"><button class="go" data-drive="${c.id}" ${off ? 'disabled' : ''}>Test drive</button><button class="ghost" data-hold="${c.id}" ${c.status === 'sold' ? 'disabled' : ''}>${off ? 'Ask about it' : 'Hold it for 48 hours'}</button></div></div>`;
  if (!box.open) box.showModal(); $('.shots').scrollLeft = at[0]; $('.buy').scrollTop = at[1]; $('.mini').scrollTop = at[2]; box.scrollTop = at[3];
}
box.addEventListener('click', e => {
  const s = e.target.closest('[data-slide]'), h = e.target.closest('[data-hold]'), u = e.target.closest('[data-up]');
  if (s) { const w = $('.shots'), n = Math.round(w.scrollLeft / w.clientWidth) + +s.dataset.slide; w.scrollTo({ left: (n + 3) % 3 * w.clientWidth, behavior: calm ? 'auto' : 'smooth' }); }
  if (u) { Store.toggleUpgrade(open, u.dataset.up); $(`.mini [data-up="${u.dataset.up}"]`).focus({ preventScroll: true }); }
  if (h) { const c = Store.car(h.dataset.hold); if (c.status === 'sale') drive(c.id, 'Hold'); else { box.close(); question(`Is the ${full(c)} in ${c.color} still on hold? I'd like to be next in line.`); } }
});
window.question = (text, kind) => { $('#q-text').value = text; $('#qf').dataset.kind = kind || ''; $('#visit').scrollIntoView(); $('#q-name').focus({ preventScroll: true }); };
/* each car has its own link, e.g. #f3-ember */
const plain = () => { try { history.replaceState(null, '', location.pathname + location.search); } catch { location.hash = 'cars'; } };
const route = () => { const c = Store.car(location.hash.slice(1)); if (c) detail(c); else if (box.open) box.close(); };
addEventListener('hashchange', route); box.addEventListener('close', () => { if (Store.car(location.hash.slice(1))) plain(); });
/* every dialog: the cross and a click on the backdrop both close it */
$$('dialog').forEach(d => { let down; d.addEventListener('pointerdown', e => down = e.target === d); d.addEventListener('click', e => { const r = d.getBoundingClientRect(), outside = e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom; if (e.target.closest('[data-close]') || (e.target === d && down && outside)) d.close(); }); });

/* ---------- test drives, holds and builds share one form ---------- */
const dr = $('#drive'), pick = { day: null }; let kind = 'Test drive', days = [];
const FORM = { 'Test drive': ['Book a drive', 'Book the drive', 'Bring a driving license. Demo: nothing is sent.'], Hold: ['Hold it for 48 hours', 'Hold this car', 'No deposit. Demo: nothing is sent.'], Build: ['Ask for this build', 'Send my build', 'We reply with a fitting date. Demo: nothing is sent.'] };
function nextDays() {
  const out = []; for (let i = 1; out.length < 4; i++) { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + i); if (DEALER.hours[d.getDay()]) out.push({ d, key: d.toDateString(), day: d.toLocaleDateString('en-US', { weekday: 'long' }), short: d.toLocaleDateString('en-US', { weekday: 'short' }), date: d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) }); } return out;
}
const taken = (h, i) => { const k = days[i]?.key; return Store.leads().some(l => l.slot === `${k} ${h}` && l.car === pick.car && l.st !== 'Closed'); };
function slots() {
  const [a, b] = pick.day == null ? [10, 17] : DEALER.hours[days[pick.day].d.getDay()], all = []; for (let h = a + 1; h < b; h += b - a > 8 ? 2 : 1) all.push(h);
  if (pick.hour && (!all.includes(pick.hour) || taken(pick.hour, pick.day))) pick.hour = null;
  $('#d-days').innerHTML = days.map((d, i) => `<button type="button" data-day="${i}" aria-pressed="${pick.day === i}" class="${pick.day === i ? 'on' : ''}">${d.short}<small>${d.date}</small></button>`).join('');
  $('#d-hours').innerHTML = all.slice(0, 8).map(h => `<button type="button" data-hour="${h}" aria-pressed="${pick.hour === h}" class="${pick.hour === h ? 'on' : ''}" ${taken(h, pick.day) ? 'disabled' : ''}>${clock(h).replace(':00', '')}</button>`).join('');
  const c = Store.car(pick.car), b2 = build(c); $('#d-pic').src = shot(c.id, 1); $('#d-ups').textContent = b2.picked.length ? `Your upgrades: ${b2.picked.map(u => u.name).join(', ')}. ${usd(b2.total)}` : '';
}
window.drive = (id, k = 'Test drive') => {
  const cars = Store.cars().filter(c => c.status === 'sale'); if (!cars.length) return toast('Every car is on hold or sold right now');
  kind = k; days = nextDays(); pick.car = cars.some(c => c.id === id) ? id : cars[0].id;
  $('#d-car').innerHTML = cars.map(c => `<option value="${c.id}" ${c.id === pick.car ? 'selected' : ''}>${esc(full(c))}, ${c.color}</option>`).join('');
  $('#df h2').textContent = FORM[k][0]; $('#df .go').textContent = FORM[k][1]; $('#df .fine').textContent = FORM[k][2]; dr.setAttribute('aria-label', FORM[k][0]); $$('#df fieldset').forEach(x => x.hidden = k !== 'Test drive');
  $('#d-err').textContent = ''; $('#df').hidden = false; $('#d-done').hidden = true; slots(); if (box.open) box.close(); dr.showModal();
};
$('#d-car').onchange = e => { pick.car = e.target.value; slots(); }; phone($('#d-phone'));
$('#df').addEventListener('click', e => { const b = e.target.closest('[data-day],[data-hour]'); if (!b) return; const q = b.dataset.day ? `[data-day="${b.dataset.day}"]` : `[data-hour="${b.dataset.hour}"]`; if (b.dataset.day) pick.day = +b.dataset.day; else pick.hour = +b.dataset.hour; slots(); $('#df ' + q)?.focus(); });
$('#df').onsubmit = e => {
  e.preventDefault(); const test = kind === 'Test drive', hold = kind === 'Hold', n = $('#d-name').value.trim(), ph = $('#d-phone').value, c = Store.car(pick.car), b = build(c);
  const miss = test && pick.day == null ? 'Pick a day.' : test && !pick.hour ? 'Pick a time.' : !n ? 'Add your name.' : ph.replace(/\D/g, '').length < 10 ? 'Add a 10-digit phone number.' : '';
  $('#d-err').textContent = miss; if (miss) return;
  const day = days[pick.day], first = esc(n.split(' ')[0]), car = esc(full(c)), when = test ? `${day.day}, ${day.date}, ${clock(pick.hour)}` : '';
  Store.addLead({ n, contact: ph, kind, car: c.id, ups: b.picked.map(u => u.id), what: test ? when : hold ? 'Held for 48 hours' : `Wants a price for ${b.picked.length} upgrade${b.picked.length === 1 ? '' : 's'}`, st: kind === 'Build' ? 'New' : 'Booked', slot: test ? `${day.key} ${pick.hour}` : '' });
  if (hold) Store.setCar(c.id, { status: 'hold' });
  $('#df').hidden = true; const d = $('#d-done'); d.hidden = false;
  const [head, line, sms] = test ? [`See you ${day.day}, ${first}.`, `${clock(pick.hour)}, in the ${car}.`, `your ${car} will be warmed up for ${day.day}, ${clock(pick.hour)}.`] : hold ? [`It’s yours to think about, ${first}.`, `Nobody else can buy the ${car} for 48 hours.`, `the ${car} is on hold for you for 48 hours.`] : [`Good taste, ${first}.`, `Your ${car} with ${b.picked.length} upgrade${b.picked.length === 1 ? '' : 's'} comes to ${usd(c.price + b.total)} before tax and fees.`, `we have your ${car} build. We’ll call with a fitting date.`];
  d.innerHTML = `<h2>${head}</h2><p>${line}</p><p class="fine">Sample of the text a customer would get:</p><div class="sms">Hi ${first}, ${sms} Reply here with any questions. ${DEALER.name}</div>${test && !b.picked.length ? `<p class="fine">Upgrades can be fitted before you collect it.</p><button class="ghost" data-build="${c.id}">See upgrades for this car</button>` : ''}<button class="go" data-close>Done</button>`;
  pick.day = pick.hour = null; $('#d-name').value = $('#d-phone').value = '';
};
document.addEventListener('click', e => { const b = e.target.closest('[data-drive]'); if (b) drive(b.dataset.drive); });

/* ---------- trade-in: a simple sample formula ---------- */
const Y = new Date().getFullYear(); $('#t-year').innerHTML = Array.from({ length: 18 }, (_, i) => `<option ${i === 7 ? 'selected' : ''}>${Y - i}</option>`).join('');
function worth() {
  const age = Y - $('#t-year').value, mi = +$('#t-miles').value.replace(/\D/g, ''), v = $('#t-body').value * .87 ** age * clamp(1 - (mi - age * 12000) / 260000, .55, 1.2) * $('#t-cond').value;
  return Math.max(500, Math.round(v / 100) * 100);
}
function trade() { const v = worth(), on = Store.s.trade === v; $('#t-out').innerHTML = `${usd(Math.round(v * .94 / 100) * 100)} to ${usd(Math.round(v * 1.06 / 100) * 100)}<small>Sample estimate. We’d confirm it in person.</small>`; $('#t-use').textContent = on ? 'Remove it again' : 'Take it off my payments'; }
$('#tf').oninput = e => { if (e.target.id === 't-miles') { const d = e.target.value.replace(/\D/g, '').slice(0, 6); e.target.value = d ? num(d) : ''; } trade(); };
$('#tf').onsubmit = e => { e.preventDefault(); const v = worth(), on = Store.s.trade === v; Store.s.trade = on ? 0 : v; Store.commit(); toast(on ? 'Trade-in removed' : `${usd(v)} now comes off every monthly payment`); };
$('#t-send').onclick = () => question(`I'd like a firm offer on my ${$('#t-year').value} ${$('#t-body').selectedOptions[0].text}, ${$('#t-miles').value || 0} miles, condition: ${$('#t-cond').selectedOptions[0].text.toLowerCase()}.`, 'Trade-in');

/* ---------- visit ---------- */
const now = new Date(), hrs = DEALER.hours[now.getDay()], isOpen = hrs && now.getHours() >= hrs[0] && now.getHours() < hrs[1], WD = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const nextOpen = () => { if (hrs && now.getHours() < hrs[0]) return `today at ${clock(hrs[0])}`; for (let i = 1; i < 8; i++) { const d = (now.getDay() + i) % 7; if (DEALER.hours[d]) return `${i === 1 ? 'tomorrow' : WD[d]} at ${clock(DEALER.hours[d][0])}`; } };
const state = isOpen ? `Open until ${clock(hrs[1])}` : `Opens ${nextOpen()}`;
$('#open').textContent = state; $('#open').classList.toggle('yes', !!isOpen); $('#hero-eye').textContent = `${DEALER.address[1]}. ${state}`;
$('#addr').innerHTML = [...DEALER.address, DEALER.phone, DEALER.email].map(esc).join('<br>');
$('#hours tbody').innerHTML = [1, 2, 3, 4, 5, 6, 0].map(d => `<tr class="${d === now.getDay() ? 'now' : ''}"><td>${WD[d]}</td><td>${DEALER.hours[d] ? DEALER.hours[d].map(clock).join(' to ') : 'Closed'}</td></tr>`).join('');
$('#qf').onsubmit = e => { e.preventDefault(); const n = $('#q-name').value.trim(), what = $('#q-text').value.trim(), contact = $('#q-contact').value.trim(); if (!n || !what || !contact) return toast('Fill in all three boxes first'); Store.addLead({ n, contact, what, kind: e.target.dataset.kind || 'Question' }); delete e.target.dataset.kind; e.target.reset(); toast('Sent. Sign in as the owner to see it arrive'); };

cards(); solid();
const refresh = () => { list(); trade(); if (box.open) detail(Store.car(open)); };
Store.onChange(refresh); refresh(); route();
}
