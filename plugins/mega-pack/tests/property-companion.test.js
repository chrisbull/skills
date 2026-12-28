'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');

const file = 'property-checker.mjs';
const checker = path.resolve(__dirname, '../toolkit/hundredx/companions', file);
const check = (report, name) => report.checks.find(row => row.name === name);

function fixture(t) {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'property-companion-'));
  t.after(() => fs.rmSync(home, {recursive: true, force: true}));
  fs.copyFileSync(checker, path.join(home, file));
  function run(args, status, settings = {}) {
    const result = spawnSync(process.execPath, args, {
      cwd: home, env: {HOME: home, TMPDIR: home, ...settings}, encoding: 'utf8', timeout: 10000,
    });
    assert.ifError(result.error);
    assert.equal(result.status, status, result.stderr || result.stdout);
    if (status === 2) assert.equal(result.stdout, '');
    else assert.equal(result.stderr, '');
    return status === 2 ? result.stderr : result.stdout;
  }
  return {home, run};
}

test('the order example runs standalone in text and JSON, with sampled checks labelled', t => {
  const {home, run} = fixture(t);
  const report = JSON.parse(run([file, '--json'], 0));
  assert.equal(report.engine, 2);
  assert.equal(report.exhaustive, true);
  assert.equal(report.states, 13);
  assert.equal(report.transitions, 15);
  assert.ok(report.checks.every(row => row.ok));
  assert.equal(check(report, 'pinned:pay').level, 'sampled');
  assert.equal(check(report, 'values:pay').ok, true);
  assert.match(run([file], 0), /Exhaustive\. Every reachable state was visited/);
  assert.deepEqual(fs.readdirSync(home), [file]);
});

test('a project can import the checker, follow a rejected step, and rerun independently', t => {
  const {home, run} = fixture(t);
  fs.writeFileSync(path.join(home, 'counter.mjs'), `
    export function advance({n}) {
      if (n >= 2) throw new RangeError('already full');
      return {n: n + 1};
    }
  `);
  fs.writeFileSync(path.join(home, 'spec.mjs'), `
    import assert from 'node:assert/strict';
    import {advance} from './counter.mjs';
    import {checkModel} from './property-checker.mjs';
    const step = {name: 'advance', pre: s => s.n < 2, apply: advance, post: (a, b) => b.n === a.n + 1};
    const model = {
      name: 'counter', init: () => ({n: 0}), terminal: s => s.n === 2, actions: [step],
      invariants: [{name: 'capacity', holds: s => s.n <= 2 || 'overflow'}],
      liveness: [{name: 'fills', from: s => s.n === 0, to: s => s.n === 2}],
    };
    const good = checkModel(model, {MAX_PINS: 1});
    const broken = checkModel({...model, actions: [{...step, apply: s => ({n: s.n + 1})}]}, {MAX_OFF_MODEL: 1});
    assert.throws(() => checkModel(model, {MAX_STATES: 0}), /MAX_STATES/);
    assert.throws(() => checkModel({...model, init() { throw new Error('bad init'); }}), /bad init/);
    assert.throws(() => checkModel({...model, actions: [{...step, apply: 'advance'}]}), /apply/);
    assert.deepEqual(checkModel(model, {MAX_PINS: 1}), good);
    console.log(JSON.stringify({good, broken}));
  `);
  // Neither importing nor calling the API should read CLI settings, print the demo or exit the host.
  const {good, broken} = JSON.parse(run(['spec.mjs'], 0, {MAX_STATES: 'invalid'}));
  assert.equal(good.model, 'counter');
  assert.equal(good.states, 3);
  assert.ok(good.exhaustive && good.checks.every(row => row.ok));
  assert.match(check(good, 'pinned:advance').detail, /1 of 2 transitions/);
  assert.equal(broken.states, 4);
  assert.deepEqual(broken.stoppedBy, ['off-model']);
  assert.equal(check(broken, 'guard:advance').ok, false);
  assert.match(check(broken, 'inv:capacity').detail, /overflow.*Steps: advance, advance, !advance\./);
  assert.match(check(broken, 'live:fills').detail, /not decided/);
});

test('search limits mark liveness undecided and invalid controls fail before reporting', t => {
  const {run} = fixture(t);
  for (const [setting, value, reason] of [['MAX_DEPTH', '0', 'depth'], ['MAX_STATES', '1', 'states']]) {
    const report = JSON.parse(run([file, '--json'], 1, {[setting]: value}));
    assert.equal(report.exhaustive, false);
    assert.equal(report.states, 1);
    assert.deepEqual(report.stoppedBy, [reason]);
    const live = check(report, 'live:every-started-order-settles');
    assert.equal(live.ok, false);
    assert.equal(live.level, 'bounded');
    assert.match(live.detail, /not decided/);
  }
  const invalid = {MAX_STATES: '1e999', MAX_DEPTH: '', MAX_PINS: '0', MAX_OFF_MODEL: '-1', PROGRESS_SECONDS: 'bad'};
  const error = run([file, '--json'], 2, invalid);
  for (const key of Object.keys(invalid)) assert.ok(error.includes(key), key);
  assert.match(run([file, 'other-model.mjs'], 2), /Usage/);
});

async function modelFixture(t) {
  const {home} = fixture(t);
  const {checkModel} = await import(pathToFileURL(path.join(home, file)));
  const step = {name: 'wait', pre: () => true, apply: s => s};
  const run = changes => checkModel({name: 'x', actions: [], init: () => ({}), terminal: () => true, ...changes});
  return {step, run};
}

test('state identity rejects lossy JSON even before deduplication and on refused transitions', async t => {
  const {step, run} = await modelFixture(t);
  const cycle = {};
  cycle.self = cycle;
  for (const invalid of [NaN, Infinity, -Infinity, -0, undefined, 1n, Symbol(), () => {}, cycle,
    new Date(0), new Set(), new Map(), new (class Record {})(), Array(1), [undefined],
    Object.assign([], {x: 1}), {[Symbol()]: 1}, {get x() { return 1; }}, Object.defineProperty({}, 'x', {value: 1})]) {
    assert.throws(() => run({init: () => [{x: invalid}, {x: null}, {}]}), /plain JSON/);
    assert.throws(() => run({init: () => ({nested: [{x: invalid}]})}), /plain JSON/);
  }
  for (const allowed of [true, false]) {
    const action = {...step, pre: () => allowed, optional: true, apply: () => ({nested: [NaN]})};
    assert.throws(() => run({init: () => ({nested: [null]}), actions: [action]}), /plain JSON/);
  }
  const report = run({init: () => [{b: 1, a: [null, false]}, {a: [null, false], b: 1}]});
  assert.equal(report.states, 1);
  assert.ok(report.exhaustive && report.checks.every(row => row.ok));
});

for (const [kind, returns] of [['async', async () => false], ['thenable', () => ({then() {}})]]) {
  test(kind + ' returns cannot count as states, refusals or true predicates', async t => {
    const {step, run} = await modelFixture(t);
    const live = {name: 'ends', from: () => true, to: () => true};
    for (const changes of [
      {init: returns}, {terminal: returns}, {actions: [{...step, pre: returns}]},
      {actions: [{...step, apply: returns}]}, {actions: [{...step, params: returns}]},
      {actions: [{...step, optional: true, pre: () => false, apply: returns}]},
      {actions: [{...step, post: returns}]}, {invariants: [{name: 'safe', holds: returns}]},
      {liveness: [{...live, from: returns}]}, {liveness: [{...live, to: returns}]},
    ]) assert.throws(() => run(changes), /synchronous/);
    assert.throws(() => run({init: async () => ({x: 1})}), /synchronous/);
    assert.throws(() => run({init: async () => { throw new Error('rejected'); }}), /synchronous/);
  });
}

test('a duplicate action name cannot mask missing coverage', async t => {
  const {step, run} = await modelFixture(t);
  const dead = {...step, pre: () => false};
  assert.throws(() => run({actions: [step, dead]}), /duplicate.*wait/i);
  assert.equal(check(run({actions: [step, {...dead, name: 'never'}]}), 'coverage').ok, false);
});

test('no parameter, explicit undefined probes and assertion-style checks still work', async t => {
  const {step, run} = await modelFixture(t);
  const seen = [];
  const action = {...step, name: 'probe', params: () => [undefined, 'ok'], pre: (_, p) => p === 'ok',
    apply(s, p) { seen.push(p); if (p === undefined) throw new Error('missing'); return s; },
    post(a, b) { assert.deepEqual(a, b); }};
  const report = run({actions: [step, action], invariants: [{name: 'object', holds(s) { assert.deepEqual(s, {}); }}]});
  assert.deepEqual(seen, [undefined, 'ok']);
  assert.ok(report.exhaustive && report.checks.every(row => row.ok));
  const bad = run({actions: [{...step, post() { throw new Error('wrong result'); }}]});
  assert.match(check(bad, 'post:wait').detail, /wrong result/);
});

test('pinning probes new values, real absence and restoration of a deleted field', async t => {
  const {run} = await modelFixture(t);
  const finish = (post, added = {approved: true}, initial = {}) => check(run({
    name: 'approve', init: () => ({done: false, ...initial}), terminal: s => s.done,
    actions: [{name: 'finish', pre: s => !s.done, apply: s => s.done ? s : {done: true, ...added}, post}],
  }), 'pinned:finish');
  const unchecked = finish((_, s) => s.done === true);
  assert.equal(unchecked.ok, false);
  assert.match(unchecked.detail, /approved is true and false would pass/);
  const allowsMissing = finish((_, s) => s.done && (!Object.hasOwn(s, 'approved') || s.approved === true));
  assert.equal(allowsMissing.ok, false);
  assert.match(allowsMissing.detail, /absent/);
  // A present-only check cannot pin a new value, even with no other value in the pool.
  assert.equal(finish((_, s) => s.done && Object.hasOwn(s, 'approved'), {approved: null}).ok, false);
  assert.equal(finish((_, s) => s.done && s.approved === true).ok, true);
  const restored = finish((_, s) => s.done, {}, {approved: true});
  assert.equal(restored.ok, false);
  assert.match(restored.detail, /approved is absent and true would pass/);
  assert.equal(finish((_, s) => s.done && !Object.hasOwn(s, 'approved'), {}, {approved: true}).ok, true);
});

test('a permitted terminal state can end a run even with an outgoing edge', async t => {
  const {run} = await modelFixture(t);
  const goal = {from: s => s === 'A', to: s => s === 'Goal'};
  const spec = {init: () => 'A', actions: [{name: 'finish', pre: goal.from, apply: () => 'Goal'}],
    liveness: ['strong', 'none'].map(fairness => ({...goal, name: fairness, fairness}))};
  const stopped = run(spec);
  const required = run({...spec, terminal: goal.to});
  for (const fairness of ['strong', 'none']) {
    assert.equal(check(stopped, 'live:' + fairness).ok, false);
    assert.match(check(stopped, 'live:' + fairness).detail, /stop.*"A"/);
    assert.equal(check(required, 'live:' + fairness).ok, true);
  }
});

test('a valid step starting with punctuation does not consume the off-model budget', async t => {
  const {home} = fixture(t);
  const {checkModel} = await import(pathToFileURL(path.join(home, file)));
  const report = checkModel({init: () => 0, terminal: n => n === 3, actions: [
    {name: '!advance', pre: n => n < 3, apply: n => Math.min(n + 1, 3)},
  ]}, {MAX_OFF_MODEL: 1});
  assert.deepEqual(report.stoppedBy, []);
  assert.equal(report.states, 4);
});

test('an empty failure string is not a successful assertion', async t => {
  const {step, run} = await modelFixture(t);
  const report = run({init: () => ({name: ''}), actions: [{...step, post: (_, s) => s.name}],
    invariants: [{name: 'nonempty', holds: s => s.name}]});
  for (const name of ['inv:nonempty', 'post:wait']) assert.equal(check(report, name).ok, false);
});

test('an unchanged first sample makes no claim about later transitions', async t => {
  const {home} = fixture(t);
  const {checkModel} = await import(pathToFileURL(path.join(home, file)));
  const model = {init: () => [{n: 0}, {n: 1}], actions: [
    {name: 'probe', pre: () => true, apply: s => s.n ? {...s, added: true} : s},
  ]};
  const sample = check(checkModel(model, {MAX_PINS: 1}), 'pinned:probe');
  assert.match(sample.detail, /sample.*1 of 3 transitions/i);
  const full = check(checkModel(model), 'pinned:probe');
  assert.equal(full.ok, false);
  assert.match(full.detail, /added/);
});

test('strong fairness applies to individual edges, not action names shared by states', async t => {
  const {run} = await modelFixture(t);
  const goal = {from: s => s === 'A', to: s => s === 'Goal'};
  // A --x--> B --y--> A uses both actions but skips A --y--> Goal forever.
  const report = run({init: () => 'A', terminal: goal.to, actions: [
    {name: 'x', pre: s => s === 'A', apply: s => s === 'A' ? 'B' : s},
    {name: 'y', pre: s => s !== 'Goal', apply: s => s === 'B' ? 'A' : 'Goal'},
  ], liveness: [{...goal, name: 'default'}, {...goal, name: 'unfair', fairness: 'none'}]});
  assert.equal(report.exhaustive, true);
  assert.equal(report.transitions, 3);
  const strong = check(report, 'live:default');
  const none = check(report, 'live:unfair');
  assert.equal(strong.ok, true);
  assert.equal(none.ok, false);
  assert.match(none.detail, /stay away from to forever/);
  assert.match(strong.detail, /strong.*transition-level.*edge.*recurring state.*action name/);
  assert.match(none.detail, /no fairness/);
});
