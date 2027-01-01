'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const pack = path.resolve(__dirname, '..');
const helper = 'skills/rules-distill/scripts/scan-skills.sh';

function fixture(t) {
  const home = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'distill [test] ')));
  t.after(() => fs.rmSync(home, { recursive: true, force: true }));
  const plugin = path.join(home, 'installed pack');
  const cwd = path.join(home, 'my project');
  const local = path.join(cwd, '.claude/skills');
  const global = path.join(home, '.claude/skills');
  const mkdir = dir => fs.mkdirSync(dir, { recursive: true });
  for (const dir of [local, global, path.join(plugin, '.claude-plugin'), path.dirname(path.join(plugin, helper))]) mkdir(dir);
  fs.copyFileSync(path.join(pack, helper), path.join(plugin, helper));
  function skill(dir, name = path.basename(dir).replace(/^megapack-/, '')) {
    mkdir(dir);
    fs.writeFileSync(path.join(dir, 'SKILL.md'), `---\nname: ${name}\ndescription: "sample"\n---\n`);
  }
  function manifest(skills, name = 'megapack') {
    fs.writeFileSync(path.join(plugin, '.claude-plugin/plugin.json'), JSON.stringify({ name, skills }));
  }
  function run(args = [], env = {}) {
    return spawnSync('bash', [path.join(plugin, helper), ...args], {
      cwd, encoding: 'utf8', timeout: 10000, env: { HOME: home, PATH: process.env.PATH, TMPDIR: home, ...env }
    });
  }
  function scan(args, env) {
    const result = run(args, env);
    assert.equal(result.status, 0, result.stderr);
    return JSON.parse(result.stdout);
  }
  return { home, cwd, plugin, local, global, mkdir, skill, manifest, run, scan };
}

const names = result => result.skills.map(s => s.name).sort();

test('the installed helper inventories only its own listed flat guides and skills alongside the two existing scopes', t => {
  const { home, plugin, local, global, skill, manifest, scan } = fixture(t);
  const entries = JSON.parse(fs.readFileSync(path.join(pack, '.claude-plugin/plugin.json'))).skills;
  for (const entry of entries) skill(path.join(plugin, entry));
  manifest(entries);
  skill(path.join(plugin, 'megapack-disabled'));
  skill(path.join(plugin, 'skills/unlisted'));
  skill(path.join(plugin, 'skills/rules-distill/examples/not-installed'));
  skill(path.join(home, '.claude/plugins/cache/other/skills/foreign'));
  skill(path.join(global, 'personal'));
  skill(path.join(local, 'team/project'));
  const env = { CLAUDE_PLUGIN_ROOT: plugin };
  const expected = [...entries.map(e => path.basename(e).replace(/^megapack-/, '')), 'personal', 'project'].sort();
  const inventory = scan([], env);
  assert.deepEqual(names(inventory), expected);
  assert.equal(inventory.scan_summary.plugin.count, entries.length);
  assert.equal(inventory.scan_summary.global.count, 1);
  assert.equal(inventory.scan_summary.project.count, 1);
  assert.deepEqual(names(scan(['--include-pack'])), expected);
  assert.deepEqual(names(scan(['--no-pack'], env)), ['personal', 'project']);
  assert.deepEqual(names(scan()), ['personal', 'project']);
});

test('a different host root or manifest is rejected; paths in metadata cannot widen the inventory', t => {
  const { home, plugin, mkdir, manifest, skill, run, scan } = fixture(t);
  const env = { CLAUDE_PLUGIN_ROOT: plugin };
  const other = path.join(home, 'other');
  skill(other);
  const listed = ['./skills/rules-distill', './megapack-build'];
  for (const e of listed) skill(path.join(plugin, e));
  manifest(listed);
  assert.notEqual(run([], { CLAUDE_PLUGIN_ROOT: other }).status, 0);
  manifest(listed, 'not-megapack');
  assert.notEqual(run([], env).status, 0);
  fs.symlinkSync(other, path.join(plugin, 'megapack-escape'));
  mkdir(path.join(plugin, 'skills/fake'));
  fs.symlinkSync(path.join(other, 'SKILL.md'), path.join(plugin, 'skills/fake/SKILL.md'));
  manifest([...listed, listed[0], './megapack-escape', './skills/fake', '../other', './skills/../../other', other, null]);
  assert.deepEqual(names(scan([], env)), ['build', 'rules-distill']);
  const file = path.join(plugin, '.claude-plugin/plugin.json');
  fs.renameSync(file, path.join(other, 'manifest.json'));
  fs.symlinkSync(path.join(other, 'manifest.json'), file);
  assert.notEqual(run([], env).status, 0);
});

test('manifest links require an approved final target and a physical parent; only listed direct folders count', t => {
  const { home, plugin, manifest, skill, scan, run } = fixture(t);
  const env = { CLAUDE_PLUGIN_ROOT: plugin };
  const target = path.join(home, 'reviewed [folder]');
  const guide = path.join(home, 'reviewed guide');
  const other = path.join(home, 'unlisted');
  skill(path.join(plugin, 'skills/rules-distill'));
  skill(target, 'linked-skill');
  skill(path.join(target, 'example'));
  skill(guide, 'linked-guide');
  skill(other);
  fs.symlinkSync(path.relative(path.join(plugin, 'skills'), target), path.join(plugin, 'skills/reviewed'));
  fs.symlinkSync(target, path.join(plugin, 'skills/duplicate'));
  fs.symlinkSync(guide, path.join(plugin, 'megapack-linked'));
  fs.symlinkSync(other, path.join(plugin, 'skills/unlisted'));
  manifest(['./skills/rules-distill', './skills/reviewed', './skills/duplicate', './megapack-linked']);
  const approve = (...dirs) => dirs.flatMap(dir => ['--allow-linked-skill', dir]);
  assert.deepEqual(names(scan([], env)), ['rules-distill']);
  assert.deepEqual(names(scan(approve(target, other), env)), ['linked-skill', 'rules-distill']);
  const both = scan(approve(target, guide, other), env);
  assert.deepEqual(names(both), ['linked-guide', 'linked-skill', 'rules-distill']);
  assert.equal(both.scan_summary.plugin.count, 3);
  const moved = path.join(home, 'different parent');
  fs.renameSync(path.join(plugin, 'skills'), moved);
  fs.symlinkSync(moved, path.join(plugin, 'skills'));
  assert.notEqual(run(approve(target, guide), env).status, 0);
});

test('only approved direct links count, once per physical skill, without traversing linked content', t => {
  const { home, local, global, skill, mkdir, scan } = fixture(t);
  const target = path.join(home, 'approved space [x]');
  const outside = target + '-other';
  skill(target, 'approved');
  skill(outside, 'unapproved');
  skill(path.join(target, 'nested'));
  fs.symlinkSync(outside, path.join(target, 'linked'));
  fs.symlinkSync(path.relative(global, target), path.join(global, 'alias'));
  fs.symlinkSync(target, path.join(local, 'duplicate'));
  fs.symlinkSync(outside, path.join(global, 'escape'));
  mkdir(path.join(local, 'bad'));
  fs.symlinkSync(path.join(outside, 'SKILL.md'), path.join(local, 'bad/SKILL.md'));
  fs.symlinkSync(outside, path.join(local, 'bad/nested'));
  fs.symlinkSync(path.join(home, 'missing'), path.join(local, 'broken'));
  const indirect = path.join(home, 'indirect');
  fs.symlinkSync(outside, indirect);
  fs.symlinkSync(indirect, path.join(local, 'chain'));
  fs.symlinkSync(path.join(local, 'bad'), path.join(global, 'linked-file'));
  assert.deepEqual(names(scan()), []);
  assert.deepEqual(names(scan(['--allow-linked-skill', indirect, '--allow-linked-skill', path.join(local, 'bad')])), []);
  const allowed = scan(['--allow-linked-skill', target]);
  assert.deepEqual(names(allowed), ['approved']);
  assert.equal(allowed.scan_summary.global.count, 1);
  assert.equal(allowed.scan_summary.project.count, 0);
  fs.unlinkSync(path.join(global, 'escape'));
  fs.symlinkSync(outside, path.join(global, '.env-alias'));
  assert.deepEqual(names(scan(['--allow-linked-skill', outside])), []);
});

test('folded descriptions match the shipped > and >- metadata without reading past the header', t => {
  const { plugin, mkdir, manifest, skill, scan } = fixture(t);
  const descriptions = {
    'doc-maintenance': 'Audit README and PRODUCT docs against recent git history for drift and make minimal PR-ready edits. Use when asked to review docs for accuracy, after major feature merges, or on a schedule.',
    'split-to-prs': 'Split current work into small reviewable PRs. Use when the user asks to split a chat, set of changes, branch, or PR.'
  };
  skill(path.join(plugin, 'skills/rules-distill'));
  manifest(['./skills/rules-distill', ...Object.keys(descriptions).map(name => `./skills/${name}`)]);
  for (const name of Object.keys(descriptions)) {
    const rel = `skills/${name}/SKILL.md`;
    const header = fs.readFileSync(path.join(pack, rel), 'utf8').match(/^---\r?\n[\s\S]*?\n---\r?\n/)[0];
    mkdir(path.dirname(path.join(plugin, rel)));
    fs.writeFileSync(path.join(plugin, rel), header + '  Not part of the description.\n');
  }
  const { skills } = scan(['--include-pack']);
  for (const [name, text] of Object.entries(descriptions)) {
    assert.equal(skills.find(s => s.name === name).description, text);
  }
});

test('unterminated or misplaced headers never contribute metadata; nested fields and environment trees are excluded', t => {
  const { local, mkdir, skill, scan } = fixture(t);
  function write(name, text) {
    mkdir(path.join(local, name));
    fs.writeFileSync(path.join(local, name, 'SKILL.md'), text);
  }
  write('a', '---\nname: not-closed\ndescription: >\n  body text\n');
  write('b', '# no header\n---\nname: from-body\n---\n');
  write('c', '---\r\nname: valid\r\ndescription: >-\r\n  first\r\n  second\r\nother:\r\n  unrelated\r\n---\r\n  body\r\n');
  write('d', '---\nname: empty\ndescription: >\nother: nope\n  ignored\n---\n  body\n');
  write('e', '---\nname: clipped\n'.padEnd(65532, 'x') + '\n---not a delimiter\n---\n');
  for (const dir of ['.env', '.env.local', '.ENV-test']) skill(path.join(local, dir, 'hidden'));
  assert.deepEqual(scan().skills.map(s => [s.name, s.description]), [
    ['', ''], ['', ''], ['valid', 'first second'], ['empty', ''], ['', '']
  ]);
});

test('the companion rules index ignores linked markdown and preserves newline paths', t => {
  if (spawnSync('jq', ['--version']).status !== 0) return t.skip('jq is an optional prerequisite');
  const { home, cwd, mkdir } = fixture(t);
  const rules = path.join(home, '.claude/rules');
  mkdir(rules);
  fs.writeFileSync(path.join(home, 'outside.md'), '## Outside\n');
  fs.symlinkSync(path.join(home, 'outside.md'), path.join(rules, 'link.md'));
  fs.writeFileSync(path.join(rules, 'one\ntwo.md'), '## Reviewed\n');
  mkdir(path.join(rules, '.ENV-test'));
  fs.writeFileSync(path.join(rules, '.ENV-test/ignored.md'), '## Ignored\n');
  const run = (args = [], base = home, extra = {}) => spawnSync('bash', [path.join(pack, 'skills/rules-distill/scripts/scan-rules.sh'), ...args], {
    cwd, encoding: 'utf8', timeout: 10000, env: { HOME: base, PATH: process.env.PATH, TMPDIR: home, ...extra }
  });
  const archived = path.join(rules, '_archived/old');
  mkdir(archived);
  fs.writeFileSync(path.join(archived, 'old.md'), '## Retired\n');
  for (const result of [run([archived]), run([], home, { RULES_DISTILL_DIR: archived })]) {
    assert.equal(result.status, 1);
    assert.match(result.stderr, /archived directory/i);
    assert.equal(result.stdout, '');
  }
  const result = run();
  assert.equal(result.status, 0, result.stderr);
  const index = JSON.parse(result.stdout);
  assert.equal(index.total, 1);
  assert.deepEqual(index.rules.map(r => [r.file, r.headings]), [['one\ntwo.md', ['Reviewed']]]);
  assert.equal(JSON.parse(run([rules], cwd).stdout).rules[0].path, path.join(rules, 'one\ntwo.md'));
  const alias = path.join(home, 'alias');
  fs.symlinkSync(home, alias);
  assert.notEqual(run([path.join(alias, '.claude/rules')]).status, 0);
  for (const marker of ['.env', '.EnV-staging']) {
    const nested = path.join(home, marker, 'fixture', '.claude/rules');
    mkdir(nested);
    for (const result of [run([nested]), run([], path.join(home, marker, 'fixture'))]) {
      assert.equal(result.status, 1);
      assert.match(result.stderr, /environment directory/i);
      assert.equal(result.stdout, '');
    }
  }
});

test('paths, control characters and shell-like frontmatter stay JSON data; explicit project scope still works', t => {
  const { home, local, skill, scan } = fixture(t);
  const project = path.join(home, 'alternative/.claude/skills');
  const name = '$(touch SHOULD_NOT_EXIST) `date`';
  skill(path.join(project, 'line\nbreak'), name);
  skill(path.join(local, 'not-selected'));
  const result = scan([project]);
  assert.deepEqual(names(result), [name]);
  assert.equal(result.skills[0].path, '~/alternative/.claude/skills/line\nbreak/SKILL.md');
  assert.equal(result.skills[0].description, 'sample');
  assert.match(result.skills[0].mtime, /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/);
  assert.equal(fs.existsSync(path.join(home, 'my project/SHOULD_NOT_EXIST')), false);
});
