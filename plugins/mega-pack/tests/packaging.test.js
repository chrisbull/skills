'use strict';
// Checks that the plugin's manifest, files, credits and cross-references agree.

const { test } = require('node:test');
const assert = require('node:assert');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const read = file => fs.readFileSync(path.join(ROOT, file), 'utf8');
const manifest = JSON.parse(read('.claude-plugin/plugin.json'));

function filesUnder(dir) {
  return fs.readdirSync(path.join(ROOT, dir), { withFileTypes: true }).flatMap(entry => {
    const rel = `${dir}/${entry.name}`;
    return entry.isDirectory() ? filesUnder(rel) : [rel];
  });
}

const markdown = dir => filesUnder(dir).filter(file => file.endsWith('.md'));
const listed = key => manifest[key].map(file => file.replace(/^\.\//, '')).sort();
const added = [...filesUnder('commands'), ...filesUnder('agents'), ...filesUnder('skills'), ...filesUnder('hooks')];

test('the manifest lists exactly the commands, agents and skills on disk', () => {
  assert.deepStrictEqual(listed('commands'), markdown('commands').sort());
  assert.deepStrictEqual(listed('agents'), markdown('agents').sort());
  // Guides turned off with scripts/skill-state.sh stay on disk but leave the manifest.
  const ignore = path.join(ROOT, '..', '..', '.skillignore');
  const disabled = fs.existsSync(ignore) ? fs.readFileSync(ignore, 'utf8').split('\n').map(line => line.replace(/#.*/, '').trim()) : [];
  const skills = [...fs.readdirSync(ROOT), ...fs.readdirSync(path.join(ROOT, 'skills')).map(name => `skills/${name}`)]
    .filter(dir => fs.existsSync(path.join(ROOT, dir, 'SKILL.md')) && !disabled.includes(path.basename(dir)));
  assert.deepStrictEqual(listed('skills'), skills.sort());
});

test('every copied or adapted file is credited', () => {
  const credited = [...read('CREDITS.md').matchAll(/^\| `([^`]+)` \|/gm)].map(match => match[1]).sort();
  const own = file => file === 'hooks/hooks.json' || file.endsWith('/agents/openai.yaml');
  assert.deepStrictEqual(credited, added.filter(file => !own(file)).sort());
});

test('changed files say so and unchanged files do not', () => {
  for (const [, file, changed] of read('CREDITS.md').matchAll(/^\| `([^`]+)` \|.*\| (Yes|No)\b[^|]*\|$/gm)) {
    assert.strictEqual(/Changed from \S+@[0-9a-f]{7} \((?:MIT|Apache-2\.0)\)/.test(read(file)), changed === 'Yes', file);
  }
});

// upstream-blobs.json holds each file's Git blob ID at the commit CREDITS.md pins, so this needs no network.
test('files credited as unchanged match upstream, and changed ones differ', () => {
  const upstream = JSON.parse(read('tests/upstream-blobs.json'));
  const rows = [...read('CREDITS.md').matchAll(/^\| `([^`]+)` \|.*\| (Yes|No)\b[^|]*\|$/gm)];
  assert.deepStrictEqual(rows.map(row => row[1]).sort(), Object.keys(upstream).sort());
  for (const [, file, changed] of rows) {
    const bytes = fs.readFileSync(path.join(ROOT, file));
    const blob = createHash('sha1').update(`blob ${bytes.length}\0`).update(bytes).digest('hex');
    assert.strictEqual(blob === upstream[file] ? 'No' : 'Yes', changed, `${file}: wrong Changed value in CREDITS.md`);
  }
});

test('nothing still points at ECC, a local plugin copy or a synced edit', () => {
  for (const file of added) assert.doesNotMatch(read(file), /ecc:|ECC_|~\/\.claude\/plugins|hidden-by/, file);
});

test('every mega-pack name a command uses exists', () => {
  const names = new Set([...listed('agents'), ...listed('commands')].map(file => path.basename(file, '.md')));
  const used = markdown('commands').flatMap(file => [...read(file).matchAll(/mega-pack:([a-z0-9-]+)/g)].map(match => match[1]));
  assert.ok(used.length >= 9);
  for (const name of used) assert.ok(names.has(name), name);
});

test('only revise-claude-md can be started by the model', () => {
  const open = markdown('commands').filter(file => !/^disable-model-invocation: true$/m.test(read(file)));
  assert.deepStrictEqual(open, ['commands/revise-claude-md.md']);
});

test('every hook is behind MEGAPACK_GUARDS and none uses MEGAPACK_HOOKS', () => {
  const { hooks } = JSON.parse(read('hooks/hooks.json'));
  const commands = Object.values(hooks).flat().flatMap(entry => entry.hooks.map(hook => hook.command));
  assert.strictEqual(commands.length, 2);
  for (const command of commands) {
    assert.match(command, /case "\$MEGAPACK_GUARDS" in (?:git|config)\|all\)/);
    assert.doesNotMatch(command, /MEGAPACK_HOOKS/);
  }
});
