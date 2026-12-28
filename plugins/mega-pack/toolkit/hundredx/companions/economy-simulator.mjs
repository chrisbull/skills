// Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT): bound inputs and check resets, arithmetic and elapsed time.
// Idle game economy simulator. Copy into the project, for example test/must-not-break/economy-simulator.mjs.
// Replace the model block with the game's own rules. If the rules live inside UI code, extract them first
// into pure functions of state and elapsed seconds. The rules must be importable for this to prove anything.
//
//   node economy-simulator.mjs [--json]
//   HOURS=72 GROWTH=1.12 STALL_MINUTES=45 node economy-simulator.mjs
//   PRESTIGE=1 node economy-simulator.mjs        also play a reset loop, and check that the runs never collapse
//
// Import only reviewed local rules in your copy. Do not duplicate prices. The example tests only itself.
// HOURS and OFFLINE_HOURS: one second to seven days, rounded to the nearest second.
// Exit 0 for success, 1 for failed checks, 2 for invalid settings.
//
// A greedy player taps and buys the best value upgrade each second. The checks.
//   finite      no NaN, no Infinity, nothing past 1e300
//   first-buy   the first purchase happens within FIRST_BUY_SECONDS
//   early-pace  in the first hour the longest wait between purchases stays under EARLY_GAP_MINUTES
//   gaps        over the whole run the longest wait stays under STALL_MINUTES
//   offline     a productive state earns as much in one jump as in one-second steps without taps or buys
//   runs        (PRESTIGE=1) at least one reset, no completed run shorter than RUN_MIN_MINUTES
function invalid(message) {
  console.error(message);
  process.exit(2);
}
if (process.argv.length > 3 || (process.argv[2] !== undefined && process.argv[2] !== '--json')) {
  invalid('Usage: node economy-simulator.mjs [--json]');
}
function num(name, fallback, min = 0, max = Number.MAX_SAFE_INTEGER) {
  const raw = process.env[name];
  if (raw === undefined) return fallback;
  const n = Number(raw);
  if (!raw.trim() || !Number.isFinite(n) || n < min || n > max) {
    invalid(`${name} must be a finite number between ${min} and ${max}`);
  }
  return n;
}
const HOURS = num('HOURS', 48, 1 / 3600, 168);
const GROWTH = num('GROWTH', 1.07, 1);
const TAPS_PER_SECOND = num('TAPS', 3);
const EARLY_GAP_MINUTES = num('EARLY_GAP_MINUTES', 5);
const STALL_MINUTES = num('STALL_MINUTES', 60);
const FIRST_BUY_SECONDS = num('FIRST_BUY_SECONDS', 30);
const OFFLINE_HOURS = num('OFFLINE_HOURS', 8, 1 / 3600, 168);
const MILESTONES = [1e3, 1e6, 1e9, 1e12, 1e15, 1e18];
// Optional reset loop. The player resets when the points on offer are at least WORTH of what they hold.
const PRESTIGE = process.env.PRESTIGE === '1';
if (!['0', '1', undefined].includes(process.env.PRESTIGE)) invalid('PRESTIGE must be 0 or 1');
const PRESTIGE_STEP = num('PRESTIGE_STEP', 5e6, 1); // a run must earn this much before it pays one point
const PRESTIGE_BONUS = num('PRESTIGE_BONUS', 0.1); // each point adds this share to all income
const RUN_MIN_MINUTES = num('RUN_MIN_MINUTES', 3);
const WORTH = num('WORTH', 0.5);

// Model. Replace.
const UPGRADES = [
  { name: 'Sprout', baseCost: 10, rate: 0.5 },
  { name: 'Colony', baseCost: 100, rate: 4 },
  { name: 'Terrarium', baseCost: 1100, rate: 32 },
  { name: 'Biome', baseCost: 12000, rate: 200 },
  { name: 'Planet', baseCost: 130000, rate: 1100 },
];
const cost = (index, owned) => UPGRADES[index].baseCost * GROWTH ** owned[index];
const perSecond = (owned) => owned.reduce((sum, count, i) => sum + count * UPGRADES[i].rate, 0);
const bonus = (state) => 1 + PRESTIGE_BONUS * state.points;
const earn = (state, amount) => ({ ...state, coins: state.coins + amount, lifetime: state.lifetime + amount });
const produce = (state, seconds) => earn(state, perSecond(state.owned) * bonus(state) * seconds);
const tap = (state) => earn(state, TAPS_PER_SECOND * bonus(state));
const pointsOnOffer = (state) => Math.floor(Math.sqrt(state.lifetime / PRESTIGE_STEP));

// Player policy and loop.
const bounded = n => Number.isFinite(n) && Math.abs(n) <= 1e300;
const finiteState = s => bounded(s.coins) && bounded(s.lifetime) && bounded(s.points) && s.owned.every(bounded);
function bestAffordable(state) {
  let best = -1;
  let bestValue = 0;
  UPGRADES.forEach((upgrade, i) => {
    const price = cost(i, state.owned);
    if (!bounded(price) || !bounded(upgrade.rate)) finite = false;
    if (price <= state.coins && upgrade.rate / price > bestValue) {
      best = i;
      bestValue = upgrade.rate / price;
    }
  });
  return best;
}

let state = { coins: 0, lifetime: 0, points: 0, owned: UPGRADES.map(() => 0) };
let offlineBase = null;
let runStart = 0;
let resetCount = 0;
let shortest = Infinity;
let purchaseLimitAt = null;
let lastBuy = 0;
let firstBuy = null;
let longestGap = 0;
let longestEarlyGap = 0;
let finite = true;
const reached = new Map();
const seconds = Math.round(HOURS * 3600);
play: for (let t = 1; t <= seconds; t += 1) {
  state = produce(tap(state), 1);
  if (!finiteState(state)) {
    finite = false;
    break;
  }
  for (let guard = 0; ; guard += 1) {
    const pick = bestAffordable(state);
    if (!finite) break play;
    if (pick < 0) break;
    if (guard === 200) {
      purchaseLimitAt = t;
      break play;
    }
    state = { ...state, coins: state.coins - cost(pick, state.owned), owned: state.owned.map((n, i) => (i === pick ? n + 1 : n)) };
    firstBuy ??= t;
    longestGap = Math.max(longestGap, t - lastBuy);
    if (t <= 3600) longestEarlyGap = Math.max(longestEarlyGap, t - lastBuy);
    lastBuy = t;
  }
  if (t === Math.min(seconds, 3600)) longestEarlyGap = Math.max(longestEarlyGap, t - lastBuy);
  // The final tick may reset every upgrade. Keep the latest productive state before that happens.
  if (produce(state, 1).coins > state.coins) offlineBase = state;
  if (PRESTIGE) {
    const gain = pointsOnOffer(state);
    if (!bounded(gain)) {
      finite = false;
      break;
    }
    if (gain >= Math.max(2, Math.ceil(state.points * WORTH))) {
      resetCount += 1;
      shortest = Math.min(shortest, t - runStart);
      state = { coins: 0, lifetime: 0, points: state.points + gain, owned: UPGRADES.map(() => 0) };
      runStart = t; // Reset timing starts over; the wait since the last purchase does not.
    }
  }
  if (!finiteState(state)) {
    finite = false;
    break;
  }
  for (const goal of MILESTONES) if (!reached.has(goal) && state.coins >= goal) reached.set(goal, t);
}
longestGap = Math.max(longestGap, seconds - lastBuy);

const offlineSeconds = Math.round(OFFLINE_HOURS * 3600);
const offline = { name: 'offline', ok: false, detail: 'not exercised: no productive state reached' };
if (offlineBase && finite) {
  let stepped = offlineBase;
  for (let i = 0; i < offlineSeconds && finite; i += 1) {
    stepped = produce(stepped, 1);
    finite = finiteState(stepped);
  }
  const jumped = produce(offlineBase, offlineSeconds);
  finite = finite && finiteState(jumped);
  const earned = stepped.coins - offlineBase.coins;
  if (finite && earned > 0) {
    const error = Math.abs(jumped.coins - stepped.coins) / earned;
    offline.ok = error < 1e-9;
    offline.detail = `${OFFLINE_HOURS} h away, relative error ${error.toExponential(2)}`;
  } else {
    offline.detail = 'not exercised: no positive finite offline earnings';
  }
} else if (!finite) {
  offline.detail = 'not exercised: invalid simulation state';
}

const checks = [
  { name: 'finite', ok: finite, detail: finite ? `coins at the end ${state.coins.toExponential(3)}` : 'invalid state, price, rate or reset gain (not finite or beyond 1e300)' },
  { name: 'first-buy', ok: firstBuy !== null && firstBuy <= FIRST_BUY_SECONDS, detail: `${firstBuy === null ? 'no purchase ever happened' : `first purchase at ${firstBuy} s`}, limit ${FIRST_BUY_SECONDS} s` },
  { name: 'early-pace', ok: longestEarlyGap <= EARLY_GAP_MINUTES * 60, detail: `first hour, longest wait between purchases ${longestEarlyGap} s, limit ${EARLY_GAP_MINUTES * 60} s` },
  { name: 'gaps', ok: longestGap <= STALL_MINUTES * 60, detail: `whole run, longest wait between purchases ${longestGap} s, limit ${STALL_MINUTES * 60} s` },
  offline,
];
if (PRESTIGE) {
  checks.push({ name: 'runs', ok: resetCount > 0 && shortest >= RUN_MIN_MINUTES * 60, detail: `${resetCount} resets in ${HOURS} h, shortest run ${resetCount ? (shortest / 60).toFixed(1) : 'none'} min, limit ${RUN_MIN_MINUTES}, points held ${state.points}` });
}
if (purchaseLimitAt !== null) {
  checks.push({ name: 'purchase-limit', ok: false, detail: `more than 200 buys at ${purchaseLimitAt} s; simulation stopped` });
}
const table = MILESTONES.map((goal) => ({ coins: goal, minutes: reached.has(goal) ? Number((reached.get(goal) / 60).toFixed(1)) : null }));

if (process.argv.includes('--json')) {
  console.log(JSON.stringify({ hours: HOURS, growth: GROWTH, checks, milestones: table, owned: state.owned }, null, 2));
} else {
  console.log(`Economy over ${HOURS} h, growth ${GROWTH}.`);
  for (const row of table) console.log(`  ${row.coins.toExponential(0).padStart(6)} coins  ${row.minutes === null ? 'not reached' : `${row.minutes} min`}`);
  for (const check of checks) console.log(`${check.ok ? 'pass' : 'FAIL'}  ${check.name}. ${check.detail}`);
}
process.exitCode = checks.every((check) => check.ok) ? 0 : 1;
