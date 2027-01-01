'use strict';
// Run: node --test scripts/*.test.js
// Each case runs skill-state.sh or check.sh in a throwaway copy of this repo, without the claude CLI.

const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const REPO = path.join(__dirname, '..');
const COPIED = ['.claude-plugin', '.skillignore', 'README.md', 'plugins', 'scripts'];

function copyRepo(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'skills repo '));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  for (const name of COPIED) fs.cpSync(path.join(REPO, name), path.join(root, name), { recursive: true });
  fs.mkdirSync(path.join(root, 'bin'));
  fs.symlinkSync(process.execPath, path.join(root, 'bin', 'node'));

  const file = name => path.join(root, name);
  const read = name => fs.readFileSync(file(name), 'utf8');
  const run = (script, ...args) => {
    const result = spawnSync('/bin/bash', [file(`scripts/${script}`), ...args], {
      encoding: 'utf8', env: { ...process.env, PATH: `${file('bin')}:/usr/bin:/bin` }
    });
    assert.ifError(result.error);
    return result;
  };
  return {
    file,
    read,
    json: name => JSON.parse(read(name)),
    edit(name, change) {
      const value = JSON.parse(read(name));
      change(value);
      fs.writeFileSync(file(name), JSON.stringify(value, null, 2) + '\n');
    },
    state: (...args) => run('skill-state.sh', ...args),
    passes() {
      const result = run('check.sh');
      assert.strictEqual(result.status, 0, result.stderr);
    },
    fails(message) {
      const result = run('check.sh');
      assert.strictEqual(result.status, 1, result.stdout + result.stderr);
      assert.match(result.stderr, message);
    }
  };
}

const MEGA = 'plugins/megapack/.claude-plugin/plugin.json';
const ROUTER = 'plugins/projects-task-router/.claude-plugin/plugin.json';
const README = 'plugins/megapack/README.md';
const MARKET = '.claude-plugin/marketplace.json';
const ignored = repo => repo.read('.skillignore').split('\n').filter(line => line && !line.startsWith('#'));

for (const [name, manifest, listed] of [
  ['megapack-mobile', MEGA, './megapack-mobile'],
  ['projects-task-router', ROUTER, './']
]) {
  test(`disable and enable ${name} edit only the manifest that lists it`, t => {
    const repo = copyRepo(t);
    const files = ['.skillignore', MEGA, ROUTER];
    const before = files.map(repo.read);

    assert.strictEqual(repo.state('disable', name).status, 0);
    assert.deepStrictEqual(ignored(repo), [name]);
    assert.ok(!repo.json(manifest).skills.includes(listed));
    for (const [i, file] of files.entries()) {
      if (file !== manifest && file !== '.skillignore') assert.strictEqual(repo.read(file), before[i], file);
    }
    repo.passes();

    assert.strictEqual(repo.state('enable', name).status, 0);
    assert.deepStrictEqual(files.map(repo.read), before);
    repo.passes();
  });
}

test('short guide names toggle only their flat manifest path and folder ignore', t => {
  const repo = copyRepo(t);
  const before = repo.read(MEGA);
  assert.strictEqual(repo.state('disable', 'megapack:mobile').status, 0);
  assert.deepStrictEqual(ignored(repo), ['megapack-mobile']);
  assert.ok(!repo.json(MEGA).skills.includes('./megapack-mobile'));
  repo.passes();
  assert.strictEqual(repo.state('enable', 'mobile').status, 0);
  assert.deepStrictEqual(ignored(repo), []);
  assert.strictEqual(repo.read(MEGA), before);
});

test('only flat MegaPack guides can drop the folder prefix', t => {
  const repo = copyRepo(t);
  for (const [folder, name] of [['megapack-mobile', 'other'], ['skills/pixel-audit', 'audit']]) {
    const file = `plugins/megapack/${folder}/SKILL.md`;
    fs.writeFileSync(repo.file(file), repo.read(file).replace(/^name: .+$/m, `name: ${name}`));
  }
  repo.fails(/megapack-mobile\/SKILL.md: frontmatter name 'other'/);
  repo.fails(/pixel-audit\/SKILL.md: frontmatter name 'audit'/);
});

for (const name of ['skill-catalog-tune', 'frontend-design', 'pixel-audit']) {
  test(`disable refuses ${name}, which its plugin loads anyway`, t => {
    const repo = copyRepo(t);
    const files = ['.skillignore', MEGA];
    const before = files.map(repo.read);
    const result = repo.state('disable', name);
    assert.strictEqual(result.status, 1);
    assert.match(result.stderr, /loads every skill in its skills\/ folder/);
    assert.deepStrictEqual(files.map(repo.read), before);
  });
}

test('check.sh fails when a disabled plugin skill would still load', t => {
  const repo = copyRepo(t);
  fs.appendFileSync(repo.file('.skillignore'), 'megapack-mobile\n');
  repo.fails(/megapack-mobile is disabled in \.skillignore but still in its plugin\.json skills/);
  assert.strictEqual(repo.state('disable', 'megapack-mobile').status, 0);
  repo.passes();
  fs.appendFileSync(repo.file('.skillignore'), 'skill-catalog-tune\n');
  repo.fails(/skill-catalog-tune can't be disabled/);
});

const entry = (market, name) => market.plugins.find(plugin => plugin.name === name);

for (const [problem, breakRepo, message] of [
  ['a marketplace source that does not exist',
    repo => repo.edit(MARKET, market => { market.plugins.push({ name: 'ghost', source: './plugins/ghost' }); }),
    /marketplace\.json: ghost: source \.\/plugins\/ghost does not exist/],
  ['a marketplace source with no manifest',
    repo => repo.edit(MARKET, market => { market.plugins.push({ name: 'docs', source: './scripts' }); }),
    /marketplace\.json: docs: \.\/scripts has no \.claude-plugin\/plugin\.json/],
  ['a marketplace name that differs from the manifest',
    repo => repo.edit(MARKET, market => { entry(market, 'megapack').name = 'wrong-name'; }),
    /marketplace\.json: wrong-name: .*\.\/plugins\/megapack is named 'megapack'/],
  ['a plugin folder with no manifest',
    repo => fs.mkdirSync(repo.file('plugins/half-done')),
    /half-done: missing \.claude-plugin\/plugin\.json/],
  ['a plugin missing from the marketplace',
    repo => repo.edit(MARKET, market => { market.plugins = market.plugins.filter(plugin => plugin.name !== 'projects-task-router'); }),
    /projects-task-router: missing from marketplace\.json/]
]) {
  test(`check.sh fails on ${problem}`, t => {
    const repo = copyRepo(t);
    breakRepo(repo);
    repo.fails(message);
  });
}

for (const [problem, breakRepo, message] of [
  ['a manifest entry with no skill folder',
    repo => repo.edit(MEGA, manifest => { manifest.skills.push('./skills/ghost'); }),
    /megapack lists \.\/skills\/ghost but/],
  ['a skill folder missing from the manifest',
    repo => repo.edit(MEGA, manifest => { manifest.skills = manifest.skills.filter(skill => skill !== './skills/pixel-audit'); }),
    /megapack: \.\/skills\/pixel-audit is not in its plugin\.json skills/],
  ['a skill missing from the MegaPack README',
    repo => fs.writeFileSync(repo.file(README), repo.read(README).replaceAll('(skills/pixel-audit/SKILL.md)', '')),
    /\.\/skills\/pixel-audit: not listed in \.\/plugins\/megapack\/README\.md/]
]) {
  test(`check.sh fails on ${problem}`, t => {
    const repo = copyRepo(t);
    breakRepo(repo);
    repo.fails(message);
  });
}

test('check.sh accepts a trailing slash and a remote marketplace source', t => {
  const repo = copyRepo(t);
  repo.edit(MARKET, market => {
    entry(market, 'megapack').source = './plugins/megapack/';
    market.plugins.push({ name: 'elsewhere', source: { source: 'github', repo: 'example/elsewhere' } });
  });
  repo.passes();
});
