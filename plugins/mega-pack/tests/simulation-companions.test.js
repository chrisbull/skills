// Run each standalone example (or one deliberately broken variant) outside the plugin.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const economy = 'economy-simulator.mjs';
const money = 'money-checks.test.mjs';

function fixture(t, name, edit) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'mega-simulation-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  let source = fs.readFileSync(path.join(__dirname, '../toolkit/hundredx/companions', name), 'utf8');
  if (edit) {
    const changed = source.replace(...edit);
    assert.notEqual(changed, source, 'the negative control must change the example');
    source = changed;
  }
  fs.writeFileSync(path.join(cwd, name), source);
  return (args, env = {}, status = 0) => {
    const child = spawnSync(process.execPath, args, {
      cwd, env: { HOME: cwd, USERPROFILE: cwd, TMPDIR: cwd, TEMP: cwd, TMP: cwd, ...env },
      encoding: 'utf8', timeout: 10000,
    });
    assert.ifError(child.error);
    assert.equal(child.status, status, child.stderr || child.stdout);
    assert.deepEqual(fs.readdirSync(cwd), [name]);
    return child;
  };
}

test('greedy play is repeatable and offline progress uses the same whole seconds', t => {
  const run = fixture(t, economy);
  const play = () => run([economy, '--json'], { HOURS: '1', OFFLINE_HOURS: '0.001' }).stdout;
  const report = JSON.parse(play());
  assert.deepEqual(JSON.parse(play()), report);
  assert.equal(report.hours, 1);
  assert.equal(report.growth, 1.07);
  assert.deepEqual(report.checks.map(c => c.name), ['finite', 'first-buy', 'early-pace', 'gaps', 'offline']);
  assert.ok(report.checks.every(c => c.ok));
  assert.match(report.checks[1].detail, /first purchase at 4 s/);
  assert.ok(report.owned.some(n => n > 0));
  assert.equal(report.milestones[0].coins, 1000);
  assert.ok(report.milestones[0].minutes > 0);
  assert.equal(report.milestones.at(-1).minutes, null);
});

test('the stock reset loop completes, while doubling prices creates a stall', t => {
  const run = fixture(t, economy);
  assert.match(run([economy], { PRESTIGE: '1' }).stdout, /pass  runs\. [1-9]\d* resets in 48 h/);
  assert.match(run([economy], { GROWTH: '2' }, 1).stdout, /FAIL  gaps/);
});

const shortResets = { HOURS: '0.01', PRESTIGE: '1', PRESTIGE_BONUS: '0', WORTH: '0', RUN_MIN_MINUTES: '0' };

test('a reset is not a purchase: both pacing checks count the full eight-second gap', t => {
  const run = fixture(t, economy);
  const env = { ...shortResets, PRESTIGE_STEP: '6', GROWTH: '100', EARLY_GAP_MINUTES: '0.1', STALL_MINUTES: '0.1' };
  const { checks } = JSON.parse(run([economy, '--json'], env, 1).stdout);
  const failed = checks.filter(c => !c.ok);
  assert.deepEqual(failed.map(c => c.name), ['early-pace', 'gaps']);
  for (const check of failed) assert.match(check.detail, /8 s, limit 6 s/);
});

const brokenJump = ['* bonus(state) * seconds)', '* bonus(state) * Math.min(seconds, 1))'];
test('a final-tick reset still compares offline earnings from a productive state', t => {
  const env = { ...shortResets, PRESTIGE_STEP: '4.5' };
  const stock = fixture(t, economy);
  const report = JSON.parse(stock([economy, '--json'], env).stdout);
  assert.ok(report.owned.every(n => n === 0));
  assert.ok(report.checks.find(c => c.name === 'offline').ok);
  const broken = fixture(t, economy, brokenJump);
  const { checks } = JSON.parse(broken([economy, '--json'], env, 1).stdout);
  assert.deepEqual(checks.filter(c => !c.ok).map(c => c.name), ['offline']);
  assert.match(checks.find(c => c.name === 'offline').detail, /relative error/);
});

test('a dead start fails both pacing windows and a broken jump fails offline', t => {
  const run = fixture(t, economy);
  const { stdout } = run([economy], { HOURS: '2', TAPS: '0' }, 1);
  assert.match(stdout, /FAIL  first-buy.*no purchase/);
  assert.match(stdout, /FAIL  early-pace/);
  assert.match(stdout, /FAIL  gaps/);
  assert.match(stdout, /FAIL  offline.*no productive state/);
  const broken = fixture(t, economy, brokenJump);
  const report = JSON.parse(broken([economy, '--json'], { HOURS: '1' }, 1).stdout);
  assert.deepEqual(report.checks.filter(c => !c.ok).map(c => c.name), ['offline']);
});

test('prestige must exercise a reset and detect short runs even with many resets', t => {
  const run = fixture(t, economy);
  const check = env => JSON.parse(run([economy, '--json'], { PRESTIGE: '1', ...env }, 1).stdout)
    .checks.find(c => c.name === 'runs');
  const none = check({ HOURS: '0.01' });
  assert.equal(none.ok, false);
  assert.match(none.detail, /0 resets/);
  const fast = check({ HOURS: '36', TAPS: '10', PRESTIGE_STEP: '1', PRESTIGE_BONUS: '0', WORTH: '0.000001' });
  assert.equal(fast.ok, false);
  assert.match(fast.detail, /129600 resets/);
});

test('an invalid model or truncated buying loop cannot report a passing economy', t => {
  const run = fixture(t, economy, ['lifetime: state.lifetime + amount', 'lifetime: NaN']);
  assert.match(run([economy], { HOURS: '0.01' }, 1).stdout, /FAIL  finite/);
  const flat = fixture(t, economy);
  assert.match(flat([economy], { HOURS: '0.01', GROWTH: '1', TAPS: '10000' }, 1).stdout, /FAIL  purchase-limit/);
});

test('invalid or excessive simulation inputs fail before running', t => {
  const run = fixture(t, economy);
  assert.match(run([economy, '--model', 'model.js'], {}, 2).stderr, /Usage/);
  for (const [key, value] of [['HOURS', '169'], ['HOURS', '0'], ['HOURS', 'Infinity'],
    ['OFFLINE_HOURS', '169'], ['OFFLINE_HOURS', 'NaN'], ['TAPS', '-1'], ['GROWTH', ''],
    ['PRESTIGE', '2'], ['PRESTIGE_STEP', '0'], ['STALL_MINUTES', 'bad']]) {
    const child = run([economy, '--json'], { HOURS: '0.01', [key]: value }, 2);
    assert.match(child.stderr, new RegExp(key));
    assert.equal(child.stdout, '');
  }
});

const moneyArgs = ['--test', '--test-reporter=tap', money];
test('money invariants, sourced golden cases and boundaries pass standalone', t => {
  const { stdout } = fixture(t, money)(moneyArgs);
  for (const name of ['a split keeps every cent', 'rounding twice equals rounding once',
    'rounding never reorders values', 'golden cases agree with their sources', 'boundaries hold']) {
    assert.match(stdout, new RegExp(`ok \\d+ - ${name}`));
  }
  assert.match(stdout, /# fail 0/);
});

test('splitting into equal fractional shares fails on a seeded cent amount', t => {
  const run = fixture(t, money, ['base + (i < extra ? 1 : 0)', 'totalCents / parts']);
  const { stdout } = run(moneyArgs, {}, 1);
  assert.match(stdout, /each share must be whole cents/);
  assert.match(stdout, /failing input \(run \d+, seed 20260101\): \{"total":\d+,"parts":\d+\}/);
});

test('a biased non-tie threshold fails both seeded nearest-cent checks and golden cases', t => {
  const run = fixture(t, money, [/function roundHalfEven\(x\) \{[\s\S]+?\n\}/,
    'function roundHalfEven(x) { const f = Math.floor(x); return f + Number(f % 2 === 0 ? x - f > .75 : x - f >= .5); }']);
  const { stdout } = run(moneyArgs, {}, 1);
  assert.match(stdout, /not ok \d+ - non-ties round to the nearest safe integer cent/);
  assert.match(stdout, /failing input \(run \d+, seed 20260101\): \{"x":-?\d+\.\d+\}/);
  assert.match(stdout, /not ok \d+ - golden cases/);
  assert.match(stdout, /just over half rounds up/);
});

test('negative half ties cannot return numeric strings instead of integer cents', t => {
  const run = fixture(t, money, ['return floor % 2 === 0 ? floor : floor + 1;',
    'const c = floor % 2 === 0 ? floor : floor + 1; return x < 0 ? String(c) : c;']);
  const { stdout } = run(moneyArgs, {}, 1);
  assert.match(stdout, /not ok \d+ - half-cent ties choose the adjacent even cent/);
  assert.match(stdout, /failing input \(run \d+, seed 20260101\): \{"x":-\d+\.5\}/);
  assert.match(stdout, /not ok \d+ - golden cases/);
  assert.match(stdout, /negative half rounds to even/);
});

test('a half-up replacement fails on the same seeded half-even input twice', t => {
  const run = fixture(t, money, ['return floor % 2 === 0 ? floor : floor + 1;', 'return floor + 1;']);
  const failure = () => {
    const { stdout } = run(moneyArgs, {}, 1);
    assert.match(stdout, /not ok \d+ - golden cases/);
    const counterexample = stdout.match(/failing input \(run \d+, seed 20260101\): \{"x":-?\d+\.5\}/);
    assert.ok(counterexample, stdout);
    return counterexample[0];
  };
  assert.equal(failure(), failure());
});
