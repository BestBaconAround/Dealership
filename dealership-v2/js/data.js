/* Everything about the business lives here. The dealership, prices, mileage and people are made up: swap in the real thing and the site follows. */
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

/* Photos: img/stock-<id>-1.webp (front), -2 (side), -3 (rear). status: sale | hold | sold
   zero and quarter are published test or estimate figures in seconds; weight and tow are in pounds. */
const CARS = [
  { id: 'civic', make: 'Honda', name: 'Honda Civic', trim: 'LX', year: 2020, body: 'sedan', color: 'White', miles: 48200, price: 16840, fuel: 'Gas', power: 158, economy: '33 mpg', weight: 2762, tow: 0, seats: 5, owners: 1, score: 148, zero: 7.9, quarter: 15.9, line: 'Easy to park. Easier to fill up.',
    feats: ['Automatic (CVT)', 'Adaptive cruise control', 'Lane keeping assist', 'Rear camera', 'Bluetooth'], note: 'Small scuff on the rear bumper.' },
  { id: 'f150', make: 'Ford', name: 'Ford F-150', trim: 'XLT', year: 2012, body: 'truck', color: 'Red', miles: 118400, price: 11300, fuel: 'Gas', power: 360, economy: '16 mpg', weight: 5586, tow: 11300, seats: 6, owners: 2, score: 143, zero: 7.2, quarter: 15.6, line: 'A V8, four doors and a proper bed.',
    feats: ['5.0-liter V8', 'SuperCrew cab', 'Four-wheel drive', 'Tow hitch and wiring', 'New front brakes'], note: 'Light scratches inside the bed, as you would expect.' },
  { id: 'sienna', make: 'Toyota', name: 'Toyota Sienna', trim: 'XLE', year: 2021, body: 'van', color: 'Silver', miles: 41900, price: 33670, fuel: 'Hybrid', power: 245, economy: '35 mpg', weight: 4610, tow: 3500, seats: 7, owners: 1, score: 149, zero: 7.7, quarter: 15.8, line: 'Seven seats, 35 miles to the gallon.',
    feats: ['Power sliding doors', 'Captain’s chairs in row two', 'Heated front seats', 'Three-zone climate', 'Apple CarPlay and Android Auto'], note: 'No marks found.' },
];
/* The three cars in the film, in order. Text for the card over each cabin. */
const FEATURED = [['civic', 'Everything within reach, nothing to learn.'], ['sienna', 'The second row is the good row.'], ['f150', 'Sit up high and see it all.']];

/* Paid upgrades, all optional. skip: not offered when the car already has it. only: body styles or fuels it fits. */
const UPGRADES = [
  { id: 'at', name: 'All-terrain tires', price: 1180, group: 'Ready for work', text: 'Set of four, fitted and balanced.', only: ['truck'] },
  { id: 'bedcover', name: 'Locking bed cover', price: 980, group: 'Ready for work', text: 'Rolls back flat, keeps the rain out.', only: ['truck'] },
  { id: 'steps', name: 'Running boards', price: 620, group: 'Ready for work', text: 'An easier climb for shorter legs.', only: ['truck'] },
  { id: 'hitch', name: 'Tow hitch and wiring', price: 540, group: 'Ready for work', text: 'Rated to 3,500 lb.', only: ['van'], skip: /tow hitch/i },
  { id: 'winter', name: 'Winter tires on wheels', price: 760, group: 'Ready for work', text: 'Swap them over in under an hour.', only: ['sedan', 'van'] },
  { id: 'bars', name: 'Roof bars', price: 320, group: 'Ready for work', text: 'For bikes, skis or a roof box.', only: ['sedan', 'van'] },
  { id: 'start', name: 'Remote start', price: 380, group: 'Comfort', text: 'Warm before you walk out.' },
  { id: 'heat', name: 'Heated front seats', price: 620, group: 'Comfort', text: 'Three settings, warm in a minute.', skip: /heated front/i },
  { id: 'screens', name: 'Rear-seat screens', price: 890, group: 'Comfort', text: 'Two of them, with headphones.', only: ['van'] },
  { id: 'carplay', name: 'Touchscreen with phone mirroring', price: 740, group: 'Comfort', text: 'Maps and music from your phone.', skip: /carplay/i },
  { id: 'mats', name: 'All-weather mats', price: 190, group: 'Protection', text: 'Cut to fit, hose them clean.' },
  { id: 'cam', name: 'Front and rear dash cam', price: 340, group: 'Protection', text: 'Records while parked, too.' },
  { id: 'under', name: 'Underbody rust seal', price: 450, group: 'Protection', text: 'Worth having if your roads get salted.' },
  { id: 'service', name: 'Three years of servicing', price: 1180, group: 'Cover', text: 'Six visits, parts and labor.' },
  { id: 'warranty', name: 'Two-year warranty', price: 1650, group: 'Cover', text: 'Engine, gearbox and electrics.' },
];
const BUNDLE = { count: 3, off: .10 };   // choose this many upgrades and the discount applies to all of them

/* Sample leads for the owner view. h = hours ago */
const SAMPLE_LEADS = [
  { id: 's1', n: 'Nadia R.', h: 1, kind: 'Question', car: 'sienna', what: 'Do three child seats fit across the back?', src: 'Website', st: 'New' },
  { id: 's2', n: 'Jason T.', h: 4, kind: 'Test drive', car: 'f150', what: 'Monday, 3:00 PM', src: 'Google', st: 'Booked', ups: ['bedcover'] },
  { id: 's3', n: 'Sophie L.', h: 22, kind: 'Trade-in', car: 'sienna', what: '2016 SUV, 81,000 mi', src: 'Website', st: 'New', ups: ['screens', 'mats', 'service'] },
  { id: 's4', n: 'Karim B.', h: 27, kind: 'Test drive', car: 'civic', what: 'Saturday, 11:00 AM', src: 'Instagram', st: 'Booked' },
  { id: 's5', n: 'Alex M.', h: 51, kind: 'Question', car: 'f150', what: 'Has the timing chain been checked?', src: 'Phone', st: 'Contacted' },
];

/* ---------- saved state: this browser only ---------- */
const Store = (() => {
  const KEY = 'boxwell-lot-v2', blank = () => ({ cars: {}, leads: [], samples: {}, saved: [], trade: 0, builds: {}, upgrades: {} });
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
    upgrades: () => UPGRADES.map(u => ({ on: true, ...u, ...s.upgrades[u.id] })),
    setUpgrade(id, patch) { s.upgrades[id] = { ...s.upgrades[id], ...patch }; commit(); },
    toggleUpgrade(car, id) { const b = s.builds[car] ||= [], i = b.indexOf(id); i < 0 ? b.push(id) : b.splice(i, 1); commit(); },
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
/* upgrades that fit this car, and the ones picked for it */
const fits = c => Store.upgrades().filter(u => u.on && (!u.only || u.only.includes(c.body) || u.only.includes(c.fuel)) && !(u.skip && c.feats.some(f => u.skip.test(f))));
function build(c) {
  const picked = fits(c).filter(u => Store.s.builds[c.id]?.includes(u.id)), full = picked.reduce((s, u) => s + u.price, 0);
  const off = picked.length >= BUNDLE.count ? Math.round(full * BUNDLE.off) : 0;
  return { picked, has: id => picked.some(u => u.id === id), full, off, total: full - off };
}
/* monthly payment on what is left after tax, fee, down payment and trade-in */
function payment(price, { down = 2000, term = 60, apr = DEALER.rates[1][1], trade = Store.s.trade } = {}) {
  const tax = Math.max(0, price - trade) * DEALER.salesTax, total = price + tax + DEALER.docFee;
  const loan = Math.max(0, total - down - trade), r = apr / 1200;
  return { tax, total, loan, monthly: r ? loan * r / (1 - (1 + r) ** -term) : loan / term };
}
