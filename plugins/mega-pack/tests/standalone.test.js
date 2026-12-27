'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const root = path.resolve(__dirname, '..');
const skills = path.join(root, 'skills');
// Keep disposable fixtures inside the worktree, outside all shipped plugin roots.
const fixtures = path.resolve(root, '..', '..');
const guide = name => fs.readFileSync(path.join(skills, name, 'SKILL.md'), 'utf8');

test('the standalone guides do not dispatch missing tools or write into the plugin cache', () => {
  assert.doesNotMatch(guide('rules-distill'), /store results in the skill directory/i);
  assert.doesNotMatch(guide('brownfield-retrospective'), /`(?:planner|spec-miner|verification-loop|codebase-onboarding)`/);
  for (const [, agent] of guide('brownfield-retrospective').matchAll(/`mega-pack:([a-z-]+)`/g)) {
    assert.ok(fs.existsSync(path.join(root, 'agents', agent + '.md')), agent);
  }
  assert.doesNotMatch(guide('continuous-learning'), /skillshare (sync|push)/i);
  assert.match(guide('baoyu-infographic'), /draft only.*no files/i);
  assert.doesNotMatch(guide('antislop'), /npx skills|references\/CORE-WEB-VITALS/);
  assert.match(guide('antislop-human'), /mega-pack:antislop/);
  assert.doesNotMatch(guide('baoyu-infographic'), /`(?:image_generate|write_file|clarify)`|Backup rule/);
  for (const name of ['release-changelog', 'release-announcement']) {
    assert.doesNotMatch(guide(name), /skills\/paperclip\/references/);
  }
});

test('the packaged inventory reads isolated fixtures even with spaces in the path', t => {
  if (spawnSync('jq', ['--version']).status !== 0) return t.skip('jq is an optional prerequisite');
  const home = fs.mkdtempSync(path.join(fixtures, '.inventory test-'));
  t.after(() => fs.rmSync(home, { recursive: true, force: true }));
  function put(file, text) {
    const dest = path.join(home, file);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.writeFileSync(dest, text);
  }
  for (const [dir, name] of [['', 'one'], ['sample/', 'two']]) {
    put(`${dir}.claude/skills/${name}/SKILL.md`, `---\nname: ${name}\ndescription: "sample"\n---\n`);
  }
  put('.claude/rules/first.md', '# Rules\n## One\n## Two\n');
  put('.claude/rules/_archived/ignored.md', '## Old\n');
  const run = script => {
    const result = spawnSync('bash', [path.join(skills, 'rules-distill', 'scripts', script)], {
      cwd: path.join(home, 'sample'), encoding: 'utf8', timeout: 10000,
      env: { HOME: home, TMPDIR: home, PATH: process.env.PATH }
    });
    assert.equal(result.status, 0, result.stderr);
    return JSON.parse(result.stdout);
  };
  const inventory = run('scan-skills.sh');
  assert.deepEqual(inventory.skills.map(x => x.name).sort(), ['one', 'two']);
  const rules = run('scan-rules.sh');
  assert.equal(rules.total, 1);
  assert.deepEqual(rules.rules[0].headings, ['One', 'Two']);
});

test('the contrast script agrees with the table shipped alongside it', () => {
  const result = spawnSync('python3', ['-IB', path.join(skills, 'antislop-human/contrast-check.py'), '--selftest'], {
    cwd: root, encoding: 'utf8', timeout: 10000
  });
  assert.equal(result.status, 0, result.stderr + result.stdout);
});

test('project onboarding works from the plugin, refuses an existing workspace and never follows a link', t => {
  const cwd = fs.mkdtempSync(path.join(fixtures, '.startup test-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const setup = path.join(skills, 'whats-next/scripts/init-project.py');
  const run = () => spawnSync('python3', ['-ISB', setup], {
    cwd, timeout: 5000, encoding: 'utf8',
    input: JSON.stringify({name: 'Example: One', description: 'Compare the current options.'})
  });
  const target = path.join(cwd, 'startup');
  fs.symlinkSync(cwd, target, 'dir');
  assert.notEqual(run().status, 0);
  assert.deepEqual(fs.readdirSync(cwd), ['startup']);
  fs.unlinkSync(target);
  const result = run();
  assert.equal(result.status, 0, result.stderr);
  assert.match(fs.readFileSync(path.join(target, 'core.md'), 'utf8'), /name: "Example: One"/);
  const plan = path.join(target, 'plan.md');
  assert.match(fs.readFileSync(plan, 'utf8'), /## Current Focus/);
  fs.writeFileSync(plan, 'user edits');
  assert.notEqual(run().status, 0);
  assert.equal(fs.readFileSync(plan, 'utf8'), 'user edits');
});

test('startup and motion guidance use only bundled references', () => {
  for (const name of ['whats-next', 'improve-animations']) {
    const dir = path.join(skills, name);
    for (const rel of fs.readdirSync(dir, { recursive: true }).filter(x => x.endsWith('.md'))) {
      const text = fs.readFileSync(path.join(dir, rel), 'utf8');
      assert.doesNotMatch(text, /\.claude\/skills\/|lean-startup-advisor|using-startup-superpowers|web-researcher|\.\.\/(?:choreograph|review-animations)\//, rel);
      for (const [, ref] of text.matchAll(/(?:^|`)(references\/[a-z0-9-]+\.md)/gm)) {
        assert.ok(fs.existsSync(path.join(dir, ref)), ref);
      }
    }
  }
});
