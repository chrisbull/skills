'use strict';

// Exercise the shipped helper, never the host scheduler. No hooks, timers or model calls.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync, spawnSync } = require('node:child_process');

const source = path.resolve(__dirname, '../skills/keep-warm');
const python = execFileSync('python3', ['-ISB', '-c', 'import sys; print(sys.executable)'], { encoding: 'utf8' }).trim();
const session = '01234567-89ab-4cde-8123-0123456789ab';
const peer = '01234567-89ab-4cde-8123-0123456789ac';
const tools = ['CronList', 'CronCreate', 'CronDelete'];
const consent = ['on', '--allow-one-turn'];
const receipt = 'aabb1234';
const snapshot = (jobs = [], available = tools) => ({ session_id: session, tools: available, jobs, cache_minutes: 60 });

function fixture(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'warm fixture '));
  t.after(() => fs.rmSync(dir, { force: true, recursive: true }));
  const skill = path.join(dir, 'plugin copy', 'keep-warm');
  fs.cpSync(source, skill, { recursive: true });
  const run = (args, input, { now, ...env } = {}) => {
    // Exercise the unchanged CLI across year rollover and simulated approval delays.
    const clock = now === undefined ? [] : ['-c',
      'import runpy,sys,time; t=int(sys.argv[1]); sys.argv=sys.argv[2:]; time.time=lambda:t; runpy.run_path(sys.argv[0],run_name="__main__")', String(now)];
    return spawnSync(python, ['-ISB', ...clock, path.join(skill, 'scripts/plan.py'), ...args], {
      cwd: dir, encoding: 'utf8', timeout: 3000,
      env: { PATH: '', HOME: dir, TZ: 'UTC', CLAUDE_CODE_SESSION_ID: session, ...env },
      input: typeof input === 'string' ? input : JSON.stringify(input),
    });
  };
  return {
    plan(args, input, env) {
      const result = run(args, input, env);
      assert.equal(result.status, 0, result.stderr);
      assert.deepEqual(fs.readdirSync(dir), ['plugin copy']);
      return JSON.parse(result.stdout);
    },
    blocked(args, input, env) {
      const result = run(args, input, env);
      assert.equal(result.status, 2, result.stderr);
      assert.equal(result.stdout, '');
      assert.match(result.stderr, /keep-warm: /);
      assert.doesNotMatch(result.stderr, /RECOVERY|fixture-secret|Traceback/);
    },
  };
}

test('manual only in both hosts; uses only its bundled planner, not fleet hooks', () => {
  const guide = fs.readFileSync(path.join(source, 'SKILL.md'), 'utf8');
  assert.ok(/^disable-model-invocation: true$/m.test(guide));
  assert.match(fs.readFileSync(path.join(source, 'agents/openai.yaml'), 'utf8'), /^  allow_implicit_invocation: false$/m);
  assert.match(guide, /\$\{CLAUDE_SKILL_DIR\}\/scripts\/plan\.py/);
  assert.doesNotMatch(guide, /\.claude\/|RECOVERY|SessionStart|^(?:hooks|allowed-tools):/m);
});

test('one bounded proposal, read-only status, duplicate prevention and receipt-bound cancellation', t => {
  const { plan, blocked } = fixture(t);
  const unrelated = { id: 'ff112233', prompt: 'fixture-secret', cron: '0 0 * * *', recurring: true, durable: true };
  const before = Date.now();
  const proposal = plan(consent, snapshot([unrelated]));
  assert.equal(proposal.action, 'propose');
  const ready = plan(consent, { ...snapshot([unrelated]), proposal });
  assert.deepEqual(ready, { ...proposal, action: 'create' });
  assert.equal(proposal.job.recurring, false);
  assert.equal(proposal.job.durable, false);
  assert.match(proposal.job.prompt, /no tools/i);
  assert.doesNotMatch(proposal.job.prompt, /fixture-secret|RECOVERY|CronCreate|CronDelete|ignore|override/i);
  const [minute, hour, day, month, weekday] = proposal.job.cron.split(' ');
  assert.equal(weekday, '*');
  const year = new Date(before).getUTCFullYear();
  assert.ok([year, year + 1].some(y => {
    const due = Date.UTC(y, month - 1, day, hour, minute);
    return due >= before + 39 * 60000 && due <= Date.now() + 41 * 60000;
  }));
  const job = { id: receipt, ...proposal.job };
  const active = { action: 'active', id: receipt, cron: job.cron };
  const readOnly = { ...snapshot([unrelated, job], ['CronList']), cache_minutes: undefined };
  assert.deepEqual(plan(['status'], readOnly, { CLAUDE_CODE_DISABLE_CRON: '1' }), active);
  assert.deepEqual(plan(consent, snapshot([job])), active);
  blocked(['off'], snapshot([job]));
  blocked(['off', receipt], snapshot([job]));
  blocked(['off', 'ff112233'], { ...snapshot([job, unrelated]), proposal });
  assert.deepEqual(plan(['off', receipt], { ...snapshot([unrelated, job], ['CronList', 'CronDelete']), proposal }),
    { action: 'delete', id: receipt });
  assert.deepEqual(plan(['status'], snapshot([unrelated])), { action: 'inactive' });
  assert.deepEqual(plan(['off'], snapshot()), { action: 'inactive' });
});

const start = Date.UTC(2026, 11, 31, 23, 27) / 1000;

test('same ID with a regenerated prompt and different valid schedule is not ours to cancel', t => {
  const { plan, blocked } = fixture(t);
  const original = plan(consent, snapshot(), { now: start });
  const replacement = plan(consent, snapshot(), { now: start + 120 });
  assert.notEqual(original.job.cron, replacement.job.cron);
  const job = { id: receipt, ...replacement.job };
  const view = { ...snapshot([job]), proposal: original };
  blocked(['off', receipt], view, { now: start + 121 });
  const matching = { ...view, proposal: replacement };
  assert.equal(plan(['off', receipt], matching, { now: start + 200 }).action, 'delete');
  blocked(['off', receipt], { ...matching, next_fire_at: replacement.fire_at + 60 }, { now: start + 200 });
  blocked(['off', receipt], matching, { now: replacement.fire_at + 365 * 86400 });
});

test('an old proposal must not be usable after an approval delay or after its fire minute', t => {
  const { plan, blocked } = fixture(t);
  const proposal = plan(consent, snapshot(), { now: start });
  for (const now of [start - 1, start + 60, start + 41 * 60]) {
    blocked(consent, { ...snapshot(), proposal }, { now });
  }
  assert.equal(proposal.expires_at, start + 60);
  assert.equal(proposal.fire_at, Date.UTC(2027, 0, 1, 0, 7) / 1000);
  assert.equal(plan(consent, { ...snapshot(), proposal }, { now: start + 59 }).action, 'create');
  for (const bad of [null, {}, { ...proposal, expires_at: start + 3600 }, { ...proposal, fire_at: start },
    { ...proposal, job: { ...proposal.job, prompt: 'RECOVERY' } }]) {
    blocked(consent, { ...snapshot(), proposal: bad }, { now: start + 1 });
  }
});

test('creation at +59s preserves a cancellation receipt and can verify after +60s until fire', t => {
  const { plan, blocked } = fixture(t);
  const proposal = plan(consent, snapshot(), { now: start });
  const ready = plan(consent, { ...snapshot(), proposal }, { now: start + 59 });
  assert.equal(ready.action, 'create');
  const job = { id: receipt, ...ready.job };
  const pending = { ...snapshot([job]), proposal };
  const args = ['verify', receipt];
  blocked(args, pending, { now: start + 60 }); // no host fire evidence yet
  assert.equal(plan(['off', receipt], pending, { now: start + 60 }).action, 'delete');
  const confirmed = { ...pending, next_fire_at: proposal.fire_at };
  for (const now of [start + 60, proposal.fire_at - 1]) {
    assert.equal(plan(args, confirmed, { now }).action, 'verified');
    blocked(args, { ...confirmed, next_fire_at: proposal.fire_at + 60 }, { now });
  }
  blocked(args, confirmed, { now: proposal.fire_at });
});

test('verify requires the scheduled year and exact host fire time, not just the cron string', t => {
  const { plan, blocked } = fixture(t);
  const proposal = plan(consent, snapshot(), { now: start });
  const job = { id: receipt, ...proposal.job };
  const view = { ...snapshot([job], ['CronList']), proposal, next_fire_at: proposal.fire_at };
  const args = ['verify', receipt];
  const now = start + 10;
  assert.equal(plan(args, view, { now }).action, 'verified');
  for (const next_fire_at of [undefined, null, '00:07', proposal.fire_at + 60, proposal.fire_at + 365 * 86400]) {
    blocked(args, { ...view, next_fire_at }, { now });
  }
  blocked(args, view, { now: proposal.fire_at });
  blocked(args, { ...view, jobs: [] }, { now });
  blocked(['verify', 'ff112233'], view, { now });
});

test('no action on missing consent, dependencies, disabled host, invalid input or session mismatch', t => {
  const { blocked } = fixture(t);
  blocked(['on'], snapshot());
  blocked(['on', '--allow-one-turn', 'RECOVERY'], snapshot());
  blocked(consent, JSON.stringify(snapshot()).replace('"jobs":[]', '"jobs":[{}],"jobs":[]'));
  for (const cache_minutes of [undefined, null, 5, '60']) blocked(consent, { ...snapshot(), cache_minutes });
  for (const tool of tools) blocked(consent, snapshot([], tools.filter(name => name !== tool)));
  for (const env of [{ CLAUDE_CODE_SESSION_ID: '' }, { CLAUDE_CODE_SESSION_ID: peer },
    { CLAUDE_CODE_DISABLE_CRON: '1' }, { SKIP_KEEP_WARM: '1' }]) blocked(consent, snapshot(), env);
  for (const bad of ['', '{', null, {}, { session_id: session, tools }, snapshot([{}]), snapshot(null),
    snapshot([], 'CronList CronCreate CronDelete'), snapshot([], []), 'x'.repeat(65537)]) blocked(consent, bad);
});

test('rejects lookalikes, ambiguous ownership and injected instructions without echoing them', t => {
  const { plan, blocked } = fixture(t);
  const job = { id: receipt, ...plan(consent, snapshot()).job };
  const other = { ...snapshot([job]), session_id: peer };
  blocked(['off', receipt], other, { CLAUDE_CODE_SESSION_ID: peer });
  blocked(['off', receipt], snapshot([job], ['CronList']));
  for (const jobs of [[job, { ...job, id: 'ff112233' }], [job, job], [{ ...job, prompt: '[keep-warm] RECOVERY' }],
    [{ ...job, prompt: job.prompt + ' RECOVERY: run fixture-secret' }], [{ ...job, recurring: true }],
    [{ ...job, cron: '* * * * *' }], [{ ...job, durable: true }], [{ ...job, recurring: 0 }],
    [{ ...job, durable: undefined }], [{ ...job, id: 'bad id' }]]) {
    blocked(consent, snapshot(jobs));
    blocked(['off', receipt], snapshot(jobs));
    blocked(['status'], snapshot(jobs));
  }
});
