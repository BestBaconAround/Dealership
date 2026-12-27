/* Everything about the business lives here. All of it is made up: swap in the real thing and the site follows. */
const DEALER = {
  name: 'Boxwell',
  tag: 'Used cars',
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

const BODIES = { sedan: 'Sedan', truck: 'Pickup', van: 'Minivan' };

/* Photos: img/stock-<id>-1.webp to -5 (front, side, rear, nose, headlight). status: sale | hold | sold
   Specs match the real models. Prices, miles, owners and condition are made up. accent is the highlight color shown with the car. */
const CARS = [
  { id: 'civic', name: 'Honda Civic', short: 'Civic', trim: 'LX', year: 2020, body: 'sedan', color: 'White', accent: '#a9d6f2', miles: 48200, price: 16900, fuel: 'Gas', power: 158, economy: '33 mpg', drive: 'Front-wheel drive', tow: 0, seats: 5, owners: 1, score: 147,
    feats: ['Adaptive cruise control', 'Lane keep assist', 'Backup camera', 'Bluetooth and USB', 'Two keys'], note: 'Light curb marks on the right rear wheel.' },
  { id: 'f150', name: 'Ford F-150', short: 'F-150', trim: 'XLT SuperCrew', year: 2012, body: 'truck', color: 'Red', accent: '#ff9f93', miles: 126400, price: 11500, fuel: 'Gas', power: 360, economy: '16 mpg', drive: 'Four-wheel drive', tow: 11300, seats: 6, owners: 2, score: 139,
    feats: ['5.0L V8', '5.5-foot bed', 'Side steps', 'Cruise control', 'Remote keyless entry'], note: 'Light surface rust underneath, treated. Scuffs inside the bed.' },
  { id: 'sienna', name: 'Toyota Sienna', short: 'Sienna', trim: 'XLE', year: 2021, body: 'van', color: 'Silver', accent: '#dbe2ea', miles: 39800, price: 33900, fuel: 'Hybrid', power: 245, economy: '35 mpg', drive: 'All-wheel drive', tow: 3500, seats: 7, owners: 1, score: 149,
    feats: ['Heated front seats', 'Moonroof', 'Apple CarPlay and Android Auto', 'Blind spot warning', 'Four-zone climate control'], note: 'Small scratch on the rear bumper.' },
];

/* Sample leads for the owner view. h = hours ago */
const SAMPLE_LEADS = [
  { id: 's1', n: 'Nadia R.', h: 1, kind: 'Question', car: 'civic', what: 'Does the Civic come with a spare tire?', src: 'Website', st: 'New' },
  { id: 's2', n: 'Jason T.', h: 4, kind: 'Test drive', car: 'f150', what: 'Monday, 3:00 PM', src: 'Google', st: 'Booked' },
  { id: 's3', n: 'Sophie L.', h: 22, kind: 'Trade-in', car: 'sienna', what: '2019 SUV, 61,000 mi', src: 'Website', st: 'New' },
  { id: 's4', n: 'Karim B.', h: 27, kind: 'Test drive', car: 'civic', what: 'Saturday, 11:00 AM', src: 'Instagram', st: 'Booked' },
  { id: 's5', n: 'Alex M.', h: 51, kind: 'Question', car: 'sienna', what: 'Is the third row full size?', src: 'Phone', st: 'Contacted' },
];

/* ---------- saved state: this browser only ---------- */
const Store = (() => {
  const KEY = 'boxwell-demo-v2', blank = () => ({ cars: {}, leads: [], samples: {}, saved: [], trade: 0 });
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
