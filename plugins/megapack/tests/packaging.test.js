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
const TOOLS = require('../mcp/tools.js').listTools().map(tool => tool.name);

function filesUnder(dir) {
  return fs.readdirSync(path.join(ROOT, dir), { withFileTypes: true }).flatMap(entry => {
    const rel = `${dir}/${entry.name}`;
    return entry.isDirectory() ? filesUnder(rel) : [rel];
  });
}

const markdown = dir => filesUnder(dir).filter(file => file.endsWith('.md'));
const listed = key => manifest[key].map(file => file.replace(/^\.\//, '')).sort();
// These collection sections are condensed from pinned upstream repositories.
const CREDITED_FAMILIES = ['motion', 'craft', 'webmotion', 'visual'];
const added = [...filesUnder('commands'), ...filesUnder('agents'), ...filesUnder('skills'), ...filesUnder('hooks'),
  ...CREDITED_FAMILIES.flatMap(family => markdown(`collections/${family}`)), ...filesUnder('runtime/media'),
  ...filesUnder('toolkit')];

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

test('MegaPack exposes one short, unique name per skill or command', () => {
  assert.strictEqual(manifest.name, 'megapack');
  const names = listed('commands').map(file => path.basename(file, '.md'));
  for (const dir of listed('skills')) {
    const name = read(`${dir}/SKILL.md`).split('---')[1].match(/^name: ["']?([a-z0-9-]+)["']?$/m)?.[1];
    assert.strictEqual(name, dir.startsWith('megapack-') ? dir.slice('megapack-'.length) : path.basename(dir), dir);
    names.push(name);
  }
  assert.strictEqual(new Set(names).size, names.length);
  assert.ok(names.every(name => !name.startsWith('megapack-')));
});

test('the README groups every shipped skill by its invocation policy', () => {
  const readme = read('README.md');
  for (const dir of listed('skills')) {
    const manual = /^disable-model-invocation: true$/m.test(read(`${dir}/SKILL.md`).split('---')[1]);
    const group = manual ? 'User-invoked' : 'Model-invoked';
    const sections = readme.split(/^## /m).filter(section => section.includes(`](${dir}/SKILL.md)`));
    assert.deepStrictEqual(sections.map(section => section.split('\n')[0]), [group], dir);
  }
});

test('the README lists nine collections with usable examples and the current procedure count', () => {
  const readme = read('README.md');
  const examples = [...readme.matchAll(/^\| \[([^\]]+)\]\((collections\/[a-z]+\/map\.json)\) \| .* \| `([^:]+):([^`]+)` \|$/gm)];
  assert.strictEqual(examples.length, 9);
  assert.deepStrictEqual(examples.map(row => row[2]).sort(), filesUnder('collections').filter(file => file.endsWith('/map.json')).sort());
  let count = 0;
  for (const [, name, file, family, id] of examples) {
    const mapping = JSON.parse(read(file));
    assert.strictEqual(family, name.toLowerCase());
    assert.ok(mapping[id]?.file, `${family}:${id}`);
    count += Object.values(mapping).filter(row => row.file).length;
  }
  assert.ok(readme.includes(`${count} approved IDs`));
});

test('skill-suggest respects invocation policy and stays local by default', () => {
  const { spawnSync } = require('node:child_process');
  const tmp = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'skill-suggest-'));
  try {
    const result = spawnSync('python3', ['-IB', path.join(__dirname, 'test_skill_suggest.py')], {
      cwd: tmp, encoding: 'utf8', env: { HOME: tmp, TMPDIR: tmp, PATH: process.env.PATH }
    });
    assert.strictEqual(result.status, 0, result.stdout + result.stderr);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

// Chris's own skills. Of skill-finder, only SKILL.md is adapted from another project.
const OWN_SKILLS = ['agent-harness-tuner', 'continuous-learning', 'crawl4ai-setup', 'create-rule', 'darkmatter-ui',
  'minimalist-skill', 'one-at-a-time-questions', 'pixel-audit', 'prompt-rewriter', 'skill-catalog-build', 'skill-catalog-tune',
  'skill-finder', 'whats-next'];
const ownSkill = file => file === 'skills/keep-warm/scripts/plan.py' ||
  (OWN_SKILLS.includes(file.split('/')[1]) && file !== 'skills/skill-finder/SKILL.md' &&
    !/^skills\/pixel-audit\/(?:references\/|scripts\/|requirements\.txt$)/.test(file));

test('every copied or adapted file is credited', () => {
  const credited = [...read('CREDITS.md').matchAll(/^\| `([^`]+)` \|/gm)].map(match => match[1]).sort();
  // hooks/session/ is Chris's own session-hint code (the former megapack-hooks plugin), not copied.
  const own = file => file === 'hooks/hooks.json' || file.startsWith('hooks/session/') || file.endsWith('/agents/openai.yaml') ||
    file.startsWith('toolkit/visual/') || (file.startsWith('skills/') && ownSkill(file)) ||
    ['runtime/media/browser.mjs', 'runtime/media/seek.mjs', 'runtime/media/local.mjs',
      'runtime/media/particle-system/examples/particles.mjs', 'runtime/media/gsap-web/examples/hero.mjs'].includes(file);
  assert.deepStrictEqual(credited, added.filter(file => !own(file)).sort());
});

test('each credited collection and media source keeps its pinned MIT notice', () => {
  const credits = read('CREDITS.md');
  const pins = new Set();
  for (const [, repo, rev, notice] of credits.matchAll(/^\| \[([^\]]+)\]\([^)]+\) \| `([a-f0-9]{7})` \| \[MIT\]\((licenses\/[^)]+)\) \|$/gm)) {
    assert.match(read(notice), /Permission is hereby granted/i, notice);
    pins.add(`${repo}@${rev}`);
  }
  for (const [, file, sources] of credits.matchAll(/^\| `((?:collections|runtime\/media)\/[^`]+)` \| ([^|]+) \|/gm)) {
    for (const source of sources.split(', ')) {
      assert.ok(pins.has(source.replace(/ \(MIT\)$/, '')), `${file}: ${source}`);
    }
  }
});

test('standalone guides use packaged helpers, not a separate skill install', () => {
  const guide = read('skills/rules-distill/SKILL.md');
  for (const tool of ['scan-rules.sh', 'scan-skills.sh']) {
    const rel = `skills/rules-distill/scripts/${tool}`;
    assert.ok(guide.includes('${CLAUDE_PLUGIN_ROOT}/' + rel), tool);
    assert.ok(fs.existsSync(path.join(ROOT, rel)), rel);
  }
  assert.doesNotMatch(guide, /~\/\.claude\/skills\/rules-distill/);
  assert.doesNotMatch(read('skills/opensource-pipeline/SKILL.md'), /subagent_type\s*=/);
});

test('changed files say so and unchanged files do not', () => {
  for (const [, file, changed] of read('CREDITS.md').matchAll(/^\| `([^`]+)` \|.*\| (Yes|No)\b[^|]*\|$/gm)) {
    assert.strictEqual(/Changed from \S+@[0-9a-f]{7} \((?:MIT|Apache-2\.0|Unlicense)\)/.test(read(file)), changed === 'Yes', file);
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
    // A file condensed from several upstream files lists one blob per source; "No" means identical to any of them.
    assert.strictEqual([upstream[file]].flat().includes(blob) ? 'No' : 'Yes', changed, `${file}: wrong Changed value in CREDITS.md`);
  }
});

test('nothing points at a local plugin copy or a synced edit', () => {
  for (const file of added) assert.doesNotMatch(read(file), /~\/\.claude\/plugins|hidden-by/, file);
});

test('every megapack name a command uses exists', () => {
  const names = new Set([...listed('agents'), ...listed('commands')].map(file => path.basename(file, '.md')));
  const used = markdown('commands').flatMap(file => [...read(file).matchAll(/megapack:([a-z0-9-]+)/g)].map(match => match[1]));
  assert.ok(used.length >= 3);
  for (const name of used) assert.ok(names.has(name), name);
});

test('only revise-claude-md can be started by the model', () => {
  const open = markdown('commands').filter(file => !/^disable-model-invocation: true$/m.test(read(file)));
  assert.deepStrictEqual(open, ['commands/revise-claude-md.md']);
});

test('no guard runs before a tool call, session hints use only MEGAPACK_HOOKS, and skill-suggest has no switch', () => {
  const { hooks } = JSON.parse(read('hooks/hooks.json'));
  const commands = event => (hooks[event] || []).flatMap(entry => entry.hooks.map(hook => hook.command));
  assert.strictEqual(hooks.PreToolUse, undefined);
  const session = [...commands('SessionStart'), ...commands('Stop')];
  assert.strictEqual(session.length, 2);
  for (const command of session) {
    assert.match(command, /case "\$MEGAPACK_HOOKS" in all\|(?:start|stop)\)/);
    assert.doesNotMatch(command, /MEGAPACK_GUARDS/);
  }
  assert.deepStrictEqual(commands('UserPromptSubmit'), ['sh "${CLAUDE_PLUGIN_ROOT}/skill-suggest/hooks/suggest.sh"']);
});

// mcp.test.js also checks the short names, such as playbook_read, wherever they appear.
test('every full MCP tool name in a guide, command or agent is one the server has', () => {
  const real = TOOLS.map(name => `mcp__plugin_${manifest.name}_${Object.keys(manifest.mcpServers)[0]}__${name}`);
  const guides = fs.readdirSync(ROOT).filter(dir => dir.startsWith('megapack-')).flatMap(markdown);
  const used = [...guides, ...markdown('skills'), ...markdown('commands'), ...markdown('agents')]
    .flatMap(file => [...read(file).matchAll(/\bmcp__[\w-]+/g)].map(match => [file, match[0]]));
  // crawl4ai-setup installs a server of its own and tests it by name.
  const other = ([file, name]) => file === 'skills/crawl4ai-setup/SKILL.md' && name === 'mcp__crawl4ai__md';
  for (const [file, name] of used.filter(use => !other(use))) assert.ok(real.includes(name), `${file} names ${name}`);
  const withDiff = used.filter(([, name]) => name.endsWith('__review_diff')).map(([file]) => file).sort();
  assert.deepStrictEqual(withDiff, ['agents/code-reviewer.md']);
});

test('every guide but the doctor offers the lookup tools before the command, and only the router offers route', () => {
  for (const dir of fs.readdirSync(ROOT).filter(name => name.startsWith('megapack-'))) {
    const text = read(`${dir}/SKILL.md`);
    const offered = TOOLS.filter(name => text.includes(`\`${name}\` tool is listed`) || text.includes(`then \`${name}\``));
    const expected = { 'megapack-doctor': [], 'megapack-router': ['playbook_search', 'playbook_read', 'route'] }[dir];
    assert.deepStrictEqual(offered, expected || ['playbook_search', 'playbook_read'], dir);
    if (offered.length) assert.ok(text.indexOf('`playbook_search`') < text.indexOf('pack.py playbook'), dir);
  }
});
