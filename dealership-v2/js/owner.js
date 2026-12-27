/* Owner view: leads, test drives and stock. Changes show on the site straight away. */
{
const own = $('#own'), VIEWS = ['Leads', 'Test drives', 'Stock', 'Upgrades'], STATES = ['New', 'Booked', 'Contacted', 'Won', 'Closed']; let view = 'Leads';
const ago = t => { const m = Math.floor((Date.now() - t) / 6e4); return m < 1 ? 'Just now' : m < 60 ? `${m} min ago` : m < 1440 ? `${Math.floor(m / 60)} h ago` : m < 2880 ? 'Yesterday' : `${Math.floor(m / 1440)} days ago`; };
const upValue = l => (l.ups || []).reduce((s, id) => s + (Store.upgrades().find(u => u.id === id)?.price || 0), 0);
const carName = id => { const c = Store.car(id); return c ? `${title(c)} ${c.trim}` : 'No car chosen'; };
function draw() {
  if ($('#dash').hidden) return; const q = $('#o-search').value.toLowerCase(), L = Store.leads(), C = Store.cars(), open = L.filter(l => !['Won', 'Closed'].includes(l.st)), stock = C.filter(c => c.status !== 'sold');
  $('#views').innerHTML = VIEWS.map(v => `<button data-view="${v}" class="${v === view ? 'on' : ''}">${v}${v === 'Leads' && L.some(l => l.st === 'New' || l.fresh) ? `<u>${L.filter(l => l.st === 'New' || l.fresh).length}</u>` : ''}</button>`).join('');
  $('#o-title').textContent = view;
  $('#stats').innerHTML = [[open.length, 'open leads'], [open.filter(l => l.kind === 'Test drive').length, 'test drives booked'], [stock.length, 'cars in stock'], [usd(open.reduce((s, l) => s + upValue(l), 0)), 'upgrades asked for']].map(([b, t]) => `<span><b>${b}</b>${t}</span>`).join('');
  if (view === 'Upgrades') {
    const asked = id => L.filter(l => l.ups?.includes(id)).length;
    $('#o-body').innerHTML = `<table><thead><tr><th>Upgrade<th>Asked for<th>Price<th>On the site</tr></thead><tbody>${Store.upgrades().filter(u => (u.name + u.group).toLowerCase().includes(q)).map(u => `<tr><td><b>${esc(u.name)}</b><small>${u.group}${u.only ? ', fits some cars' : ''}</small></td><td>${asked(u.id)} ${asked(u.id) === 1 ? 'lead' : 'leads'}</td><td><input data-uprice="${u.id}" id="u-${u.id}" inputmode="numeric" value="${usd(u.price)}" aria-label="Price of ${esc(u.name)}"></td><td><select data-uon="${u.id}" id="v-${u.id}" aria-label="Show ${esc(u.name)}"><option value="1" ${u.on ? 'selected' : ''}>Offered</option><option value="" ${u.on ? '' : 'selected'}>Hidden</option></select></td></tr>`).join('')}</tbody></table>`;
    return;
  }
  if (view === 'Stock') {
    $('#o-body').innerHTML = `<table><thead><tr><th>Photo<th>Car<th>Asking price<th>Status</tr></thead><tbody>${C.filter(c => (carName(c.id) + c.color).toLowerCase().includes(q)).map(c => `<tr><td><img src="img/stock-${c.id}-1.webp" alt=""></td><td><b>${esc(carName(c.id))}</b><small>${c.color}, ${num(c.miles)} mi</small></td><td><input data-price="${c.id}" id="p-${c.id}" inputmode="numeric" value="${usd(c.price)}" aria-label="Price of ${esc(carName(c.id))}"></td><td><select data-status="${c.id}" id="s-${c.id}" aria-label="Status of ${esc(carName(c.id))}">${[['sale', 'For sale'], ['hold', 'On hold'], ['sold', 'Sold']].map(([k, n]) => `<option value="${k}" ${k === c.status ? 'selected' : ''}>${n}</option>`).join('')}</select></td></tr>`).join('')}</tbody></table>`;
    return;
  }
  const rows = L.filter(l => (view === 'Leads' || l.kind === 'Test drive') && [l.n, l.kind, l.what, l.src, l.st, carName(l.car)].join(' ').toLowerCase().includes(q));
  $('#o-body').innerHTML = rows.length ? `<table><thead><tr><th>Who<th>Wants<th>Car<th>From<th>Status</tr></thead><tbody>${rows.map(l => `<tr data-lead="${l.id}" tabindex="0" class="${l.fresh ? 'fresh' : ''}"><td><b>${esc(l.n)}</b><small>${ago(l.at)}</small></td><td>${esc(l.kind)}<small>${esc(l.what)}</small></td><td>${esc(carName(l.car))}${l.ups?.length ? `<small>+ ${l.ups.length} upgrade${l.ups.length > 1 ? 's' : ''}, ${usd(upValue(l))}</small>` : ''}</td><td>${esc(l.src)}</td><td class="st ${l.st}">${l.st}</td></tr>`).join('')}</tbody></table>` : '<p>Nothing matches that search.</p>';
}
function lead(id) {
  const l = Store.leads().find(x => x.id === id), c = Store.car(l.car), d = $('#lead');
  d.innerHTML = `<button class="x" data-close aria-label="Close">×</button><form method="dialog"><h2>${esc(l.n)}</h2><p>${esc(l.kind)}, ${ago(l.at).toLowerCase()} from ${esc(l.src)}</p>${c ? `<img src="img/stock-${c.id}-1.webp" alt=""><p><b>${esc(carName(l.car))}</b><br>${usd(c.price)}, ${{ sale: 'for sale', hold: 'on hold', sold: 'sold' }[c.status]}</p>` : ''}<p>${esc(l.what)}</p>${l.ups?.length ? `<p><b>Upgrades, ${usd(upValue(l))} before discount</b><br>${l.ups.map(id => esc(Store.upgrades().find(u => u.id === id)?.name)).join('<br>')}</p>` : ''}<p><b>Contact</b><br>${esc(l.contact || 'Not given')}</p><label>Status<select id="n-st">${STATES.map(s => `<option ${s === l.st ? 'selected' : ''}>${s}</option>`).join('')}</select></label><label>Notes<textarea id="n-note" rows="4">${esc(l.note)}</textarea></label><button class="go">Save</button></form>`;
  $('form', d).onsubmit = () => { const st = $('#n-st').value; Store.setLead(id, { st, note: $('#n-note').value }); if (st === 'Won' && c && c.status !== 'sold') { Store.setCar(c.id, { status: 'sold' }); toast(`${carName(c.id)} marked as sold`); } else toast('Saved'); };
  if (l.fresh) Store.setLead(id, { fresh: 0 }); d.showModal();
}
own.addEventListener('click', e => {
  const v = e.target.closest('[data-view]'), r = e.target.closest('[data-lead]');
  if (v) { view = v.dataset.view; $('#o-search').value = ''; draw(); $(`[data-view="${view}"]`).focus(); } if (r) lead(r.dataset.lead);
  if (e.target.closest('[data-exit]')) { own.hidden = true; $('#dash').hidden = true; $('#login').hidden = false; $('#login').reset(); document.body.classList.remove('locked'); }
  if (e.target.id === 'reset') { Store.reset(); toast('Back to the sample data'); }
});
own.addEventListener('keydown', e => { const r = e.target.closest('[data-lead]'); if (e.key === 'Enter' && r) { e.preventDefault(); lead(r.dataset.lead); } });
own.addEventListener('change', e => {
  const p = e.target.dataset.price, s = e.target.dataset.status;
  if (p) { const n = +e.target.value.replace(/[^\d.]/g, ''); if (n >= 100) { Store.setCar(p, { price: Math.round(n) }); toast('Price updated on the site'); } else { toast('Enter a price of $100 or more'); draw(); } }
  const up = e.target.dataset.uprice, on = e.target.dataset.uon;
  if (up) { const n = +e.target.value.replace(/[^\d.]/g, ''); if (n >= 1) { Store.setUpgrade(up, { price: Math.round(n) }); toast('Upgrade price updated on the site'); } else { toast('Enter a price of $1 or more'); draw(); } }
  if (on) { Store.setUpgrade(on, { on: !!e.target.value }); toast(e.target.value ? 'Now offered on the site' : 'Hidden from the site'); }
  if (s) { Store.setCar(s, { status: e.target.value }); toast('Status updated on the site'); }
});
$('#o-search').oninput = draw; Store.onChange(draw);
const enter = () => { own.hidden = false; document.body.classList.add('locked'); $('#l-user').focus(); }; $('#owner').onclick = enter;
$('#login').onsubmit = e => { e.preventDefault(); $('#login').hidden = true; $('#dash').hidden = false; view = 'Leads'; draw(); };
}
