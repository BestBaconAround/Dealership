/* Everything about the business lives here. All of it is made up: swap in the real thing and the site follows. */
const DEALER = {
  name: 'Boxwell',
  tag: 'Four-wheel-drive dealer',
  phone: '(555) 555-0142',
  email: 'hello@boxwell.example',
  address: ['1200 Sample Avenue', 'Springfield'],
  // opening hours by weekday, Sunday first; null means closed
  hours: [null, [9, 19], [9, 19], [9, 19], [9, 19], [9, 19], [10, 17]],
  docFee: 399,
  salesTax: 0.07,
  rates: [['Excellent', 6.4], ['Good', 8.9], ['Fair', 12.9], ['Rebuilding', 17.9]], // sample APRs
  terms: [36, 48, 60, 72],
};

const PAINTS = {
  obsidian: { name: 'Obsidian', hex: '#15161a', accent: '#c4d2de' },
  chalk: { name: 'Chalk', hex: '#dcd8cc', accent: '#f1e7cd' },
  forest: { name: 'Forest', hex: '#1d5a40', accent: '#8fe0b4' },
  sand: { name: 'Sand', hex: '#b39a72', accent: '#eccb93' },
  ember: { name: 'Ember', hex: '#b4461c', accent: '#ff9d66' },
  slate: { name: 'Slate', hex: '#3b586c', accent: '#9fd0ee' },
  oxide: { name: 'Oxide', hex: '#6d1a1a', accent: '#ff9a92' },
  steel: { name: 'Steel', hex: '#777b80', accent: '#d5dbe2' },
};

const BODIES = { suv: 'Five-door', short: 'Three-door', truck: 'Pickup' };

/* Photos: img/stock-<id>-1.webp (front), -2 (side), -3 (rear). status: sale | hold | sold */
const CARS = [
  { id: 'f5-forest', name: 'Fell 5', trim: 'Trail', year: 2024, body: 'suv', paint: 'forest', miles: 11840, price: 58900, fuel: 'Hybrid', power: 362, economy: '27 mpg', tow: 7000, seats: 5, owners: 1, score: 148,
    feats: ['Locking rear differential', 'Heated front seats', '360° camera', 'Tow hitch and wiring', 'Wireless phone charging'], note: 'Small stone chip on the left mirror, touched in.' },
  { id: 'truck-sand', name: 'Fell Truck', trim: 'Work', year: 2023, body: 'truck', paint: 'sand', miles: 24310, price: 46500, fuel: 'Gas', power: 310, economy: '20 mpg', tow: 8500, seats: 5, owners: 1, score: 146,
    feats: ['Double cab', 'Steel sport bar', 'Bed liner', 'Trailer brake controller', 'Rubber floor mats'], note: 'Light scuffs inside the bed, as you would expect.' },
  { id: 'f3-ember', name: 'Fell 3', trim: 'Summit', year: 2025, body: 'short', paint: 'ember', miles: 3120, price: 52400, fuel: 'Gas', power: 310, economy: '22 mpg', tow: 5000, seats: 4, owners: 1, score: 150,
    feats: ['Roof rack and light bar', 'Front and rear lockers', 'Leather seats', 'Heated steering wheel', 'Factory warranty to 2028'], note: 'No marks found.' },
  { id: 'f5-obsidian', name: 'Fell 5', trim: 'Night', year: 2025, body: 'suv', paint: 'obsidian', miles: 5460, price: 67800, fuel: 'Electric', power: 480, economy: '318 mi range', tow: 6000, seats: 5, owners: 1, score: 150,
    feats: ['Dual-motor all-wheel drive', 'Air suspension', 'Ventilated front seats', 'Premium audio', 'Home charger included'], note: 'No marks found.' },
  { id: 'f3-chalk', name: 'Fell 3', trim: 'Trail', year: 2022, body: 'short', paint: 'chalk', miles: 31750, price: 36900, fuel: 'Gas', power: 285, economy: '21 mpg', tow: 5000, seats: 4, owners: 2, score: 145,
    feats: ['Locking rear differential', 'Cloth seats', 'Apple CarPlay and Android Auto', 'All-terrain tires', 'Rear camera'], note: 'Two parking marks on the right door, not repaired.' },
  { id: 'truck-steel', name: 'Fell Truck', trim: 'Expedition', year: 2024, body: 'truck', paint: 'steel', miles: 14900, price: 57200, fuel: 'Hybrid', power: 385, economy: '24 mpg', tow: 9000, seats: 5, owners: 1, score: 149,
    feats: ['Roof rack and light bar', 'Double cab', 'Onboard 2.4 kW power outlets', '360° camera', 'Heated front and rear seats'], note: 'Faint scratch on the tailgate.' },
  { id: 'f5-oxide', name: 'Fell 5', trim: 'Trail', year: 2021, body: 'suv', paint: 'oxide', miles: 48200, price: 38400, fuel: 'Gas', power: 310, economy: '19 mpg', tow: 7000, seats: 5, owners: 2, score: 143,
    feats: ['Sunroof', 'Heated front seats', 'Tow hitch and wiring', 'New front brakes', 'Four new tires'], note: 'Wear on the driver seat bolster, photographed in the report.' },
  { id: 'f3-slate', name: 'Fell 3', trim: 'City', year: 2024, body: 'short', paint: 'slate', miles: 8900, price: 44700, fuel: 'Electric', power: 295, economy: '241 mi range', tow: 3500, seats: 4, owners: 1, score: 149,
    feats: ['Dual-motor all-wheel drive', 'Heat pump', 'Heated front seats', 'Parking sensors all round', 'Battery health 97%'], note: 'No marks found.' },
  { id: 'f5-sand', name: 'Fell 5', trim: 'Expedition', year: 2023, body: 'suv', paint: 'sand', miles: 19600, price: 61300, fuel: 'Hybrid', power: 362, economy: '26 mpg', tow: 7000, seats: 7, owners: 1, score: 147,
    feats: ['Third row', 'Roof rack and light bar', 'Front and rear lockers', 'Rear air conditioning', '360° camera'], note: 'Small dent on the rack crossbar.' },
];

/* Sample leads for the owner view. h = hours ago */
const SAMPLE_LEADS = [
  { id: 's1', n: 'Nadia R.', h: 1, kind: 'Question', car: 'f5-obsidian', what: 'Does the home charger work in a rental?', src: 'Website', st: 'New' },
  { id: 's2', n: 'Jason T.', h: 4, kind: 'Test drive', car: 'truck-sand', what: 'Monday, 3:00 PM', src: 'Google', st: 'Booked' },
  { id: 's3', n: 'Sophie L.', h: 22, kind: 'Trade-in', car: 'f5-forest', what: '2019 SUV, 61,000 mi', src: 'Website', st: 'New' },
  { id: 's4', n: 'Karim B.', h: 27, kind: 'Test drive', car: 'f3-slate', what: 'Saturday, 11:00 AM', src: 'Instagram', st: 'Booked' },
  { id: 's5', n: 'Alex M.', h: 51, kind: 'Question', car: 'f5-sand', what: 'Is the third row full size?', src: 'Phone', st: 'Contacted' },
];

/* ---------- saved state: this browser only ---------- */
const Store = (() => {
  const KEY = 'boxwell-demo-v1', blank = () => ({ cars: {}, leads: [], samples: {}, saved: [], trade: 0 });
  let s = blank();
  try { s = Object.assign(s, JSON.parse(localStorage.getItem(KEY)) || {}); } catch {}
  const subs = [];
  const commit = () => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch {} subs.forEach(f => f()); };
  return {
    get s() { return s; }, commit,
    onChange(f) { subs.push(f); },
    reset() { s = blank(); commit(); },
    cars: () => CARS.map(c => ({ status: 'sale', ...c, ...s.cars[c.id] })),
    car: id => Store.cars().find(c => c.id === id),
    setCar(id, patch) { s.cars[id] = { ...s.cars[id], ...patch }; commit(); },
    leads: () => [...s.leads, ...SAMPLE_LEADS.map(l => ({ ...l, at: Date.now() - l.h * 36e5, ...s.samples[l.id] }))].sort((a, b) => b.at - a.at),
    addLead(l) { s.leads.push({ id: 'l' + Date.now(), at: Date.now(), src: 'Website', st: 'New', fresh: 1, ...l }); commit(); },
    setLead(id, patch) { const l = s.leads.find(x => x.id === id); if (l) Object.assign(l, patch); else s.samples[id] = { ...s.samples[id], ...patch }; commit(); },
  };
})();

/* ---------- small helpers shared by every script ---------- */
const $ = (q, el = document) => el.querySelector(q), $$ = (q, el = document) => [...el.querySelectorAll(q)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt()};`);
const usd = n => '$' + Math.round(n).toLocaleString('en-US'), num = n => Number(n).toLocaleString('en-US');
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const title = c => `${c.year} ${c.name}`;
const clock = h => `${h % 12 || 12}:00 ${h < 12 ? 'AM' : 'PM'}`;
/* monthly payment on what is left after tax, fee, down payment and trade-in */
function payment(price, { down = 5000, term = 60, tier = 1, trade = Store.s.trade } = {}) {
  const taxed = Math.max(0, price - trade) * DEALER.salesTax, total = price + taxed + DEALER.docFee;
  const loan = Math.max(0, total - down - trade), r = DEALER.rates[tier][1] / 1200;
  return { tax: taxed, total, loan, monthly: loan * r / (1 - (1 + r) ** -term) };
}
