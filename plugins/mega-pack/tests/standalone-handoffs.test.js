'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const root = path.join(__dirname, '..');
const read = rel => fs.readFileSync(path.join(root, 'skills', rel), 'utf8');
const guide = name => read(`${name}/SKILL.md`);

test('pivot reframes preserve local evidence and update the fields read by whats-next', () => {
  const pivot = read('whats-next/references/pivot-impact.md');
  assert.doesNotMatch(pivot, /`(?:hypotheses|competitors)` skill|relevant skill's conventions|existing skills handle/);
  const edits = pivot.split('### Step 3 ')[1].split('### Step 4 ')[0];
  assert.match(edits, /advice.only.*(?:no writes|do not write|without writing)/i);
  assert.match(edits, /hypothes[ie]s.*`(?:status: )?untested`.*## Next Action/i);
  assert.match(edits, /competitor.*`type`.*`url`.*## Description/i);
  assert.match(edits, /(?:preserve|keep|retain).*evidence/i);
  assert.match(edits, /confirm.*(?:sav|writ|edit)/i);
});

test('motion removal hands off only on request, and a single diff can be reviewed locally', () => {
  const remove = guide('remove-animations');
  const improve = guide('improve-animations');
  assert.doesNotMatch(remove + improve, /find-animation-opportunities|review-animations/);
  assert.match(remove, /(?:ask|request).*Skill tool.*`mega-pack:improve-animations`/i);
  assert.match(remove, /Only subtract/);
  assert.match(improve, /single diff.*AUDIT\.md.*reduced.motion.*file:line/i);
  assert.ok(read('improve-animations/AUDIT.md').includes('Interruptibility'));
  assert.ok(require('../.claude-plugin/plugin.json').skills.includes('./skills/improve-animations'));
  assert.doesNotMatch(improve, /disable-model-invocation: true/);
});

test('antislop resolves during vs after once and never turns an audit into an edit', () => {
  const core = guide('antislop');
  const modes = core.split('## Two Usage Modes')[1]?.split('\n## ')[0];
  assert.ok(modes, 'mode selection must be defined in this guide');
  assert.match(modes, /session override.*global preference/i);
  assert.match(modes, /ask once.*during.*after/i);
  assert.match(modes, /`during`.*(?:implement|design).*Delivery Gate/i);
  assert.match(modes, /`after`.*(?:read.only|without edit).*findings/i);
  assert.match(core.split('## Delivery Gate (Mandatory)')[1], /report.only.*(?:without edit|do not edit|never edit)/i);
});

test('human checks use the shipped two-color CLI, not an unregistered tool or missing layout skill', () => {
  const human = guide('antislop-human');
  assert.doesNotMatch(human, /check_contrast|contrast-mcp|antislop-layoutmobile/);
  assert.match(human, /python3 -IB "\$\{CLAUDE_SKILL_DIR\}\/contrast-check\.py" "#777777" "#FFFFFF"/);
  assert.match(human, /exit.*`1`.*`2`/i);
  assert.match(human, /unavailable.*formula/i);
  assert.match(human, /R-03/);
  assert.ok(fs.statSync(path.join(root, 'skills/antislop-human/contrast-check.py')).isFile());
});

test('split authorization keeps source work intact and separates publishing from local execution', () => {
  const split = guide('split-to-prs');
  assert.doesNotMatch(split, /git (?:stash|reset|clean|update-ref|add (?:\.|-A))|refs\/backup|--force/);
  assert.match(split, /(?:separate|explicit).*(?:push|publish).*PR/i);
  assert.match(split, /staged.*unstaged.*untracked/i);
  assert.match(split, /(?:stop|abort).*(?:drift|changed|mismatch)/i);
  assert.match(split, /(?:fresh|new|isolated).*worktree/i);
  assert.match(split, /(?:recheck|re-run|repeat).*baseline/i);
});

test('documented baseline detects index-only, working-file and untracked drift without modifying the source', t => {
  // Run fixed argv only, never shell input from a skill. No inherited repository, hooks or user config.
  const status = ['--no-optional-locks', 'status', '--porcelain=v1', '-z', '--untracked-files=all'];
  const stage = ['--literal-pathspecs', 'ls-files', '--stage', '-z', '--'];
  const hash = ['hash-object', '--no-filters', '--'];
  const split = guide('split-to-prs');
  for (const args of [status, stage, hash]) {
    assert.ok(split.includes(`git ${args.join(' ')}${args === status ? '' : ' "$path"'}`), args.join(' '));
  }

  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'split baseline '));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const env = { PATH: process.env.PATH, HOME: cwd, GIT_CONFIG_NOSYSTEM: '1', GIT_CONFIG_GLOBAL: '/dev/null' };
  const git = (...args) => execFileSync('git', args, { cwd, env, encoding: 'utf8' });
  const write = (name, text) => fs.writeFileSync(path.join(cwd, name), text);
  const tracked = 'part [1].txt', extra = '-new file.txt';
  git('init', '-q', '--template=');
  write(tracked, 'base');
  git('--literal-pathspecs', 'add', '--', tracked);
  git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'base');
  write(extra, 'untracked');
  assert.equal(git(...status), `?? ${extra}\0`, 'an untracked-only tree still needs a baseline');
  const untrackedOnly = git(...hash, extra);
  write(tracked, 'staged');
  git('--literal-pathspecs', 'add', '--', tracked);
  write(tracked, 'unstaged');
  const before = git(...status);
  assert.ok(before.includes(`MM ${tracked}\0`) && before.includes(`?? ${extra}\0`));
  const index = git(...stage, tracked);
  const working = git(...hash, tracked);
  assert.equal(git(...hash, extra), untrackedOnly);
  const diff = ['--literal-pathspecs', 'diff', '--no-ext-diff', '--no-textconv'];
  const tip = git('rev-parse', '--verify', 'HEAD').trim();
  assert.match(git(...diff, '--cached', tip, '--', tracked), /^\+staged$/m);
  assert.match(git(...diff, '--', tracked), /^\+unstaged$/m);
  assert.ok(index.includes(`\t${tracked}\0`));
  assert.equal(git(...stage, extra), '');
  assert.equal(git(...status), before);
  git('--literal-pathspecs', 'add', '--', tracked);
  assert.notEqual(git(...stage, tracked), index);
  assert.equal(git(...hash, tracked), working);
  write(tracked, 'changed again');
  write(extra, 'changed too');
  assert.notEqual(git(...hash, tracked), working);
  assert.notEqual(git(...hash, extra), untrackedOnly);
  assert.equal(git(...status), before, 'status alone would miss the changed contents');
});
