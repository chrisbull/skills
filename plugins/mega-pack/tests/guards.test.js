'use strict';
// Run: node --test plugins/mega-pack/tests/*.test.js
// Every case goes through the command in hooks.json, the way Claude Code starts it.

const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const ROOT = path.join(__dirname, '..');
const GUARDS = path.join(ROOT, 'hooks', 'guards');
const OVERSIZED = 'x'.repeat(1024 * 1024 + 2048);

function cleanEnv(extra) {
  const env = { ...process.env, CLAUDE_PLUGIN_ROOT: ROOT, ...extra };
  for (const key of Object.keys(env)) {
    if (env[key] === undefined || (key.startsWith('MEGAPACK_') && !(key in extra))) delete env[key];
  }
  return env;
}

function outcome(result) {
  assert.ifError(result.error);
  return { code: result.status, stdout: result.stdout, stderr: result.stderr };
}

function hookCommands(tool) {
  const { hooks } = JSON.parse(fs.readFileSync(path.join(ROOT, 'hooks', 'hooks.json'), 'utf8'));
  return hooks.PreToolUse.filter(entry => new RegExp(`^(?:${entry.matcher})$`).test(tool))
    .flatMap(entry => entry.hooks.map(hook => hook.command));
}

function call(tool, toolInput, env = {}) {
  const commands = hookCommands(tool);
  assert.strictEqual(commands.length, 1, `one guard should watch ${tool}`);
  const input = JSON.stringify({ hook_event_name: 'PreToolUse', tool_name: tool, tool_input: toolInput });
  return outcome(spawnSync('/bin/sh', ['-c', commands[0]], { input, encoding: 'utf8', env: cleanEnv(env) }));
}

function direct(script, input, env = {}) {
  return outcome(spawnSync(process.execPath, [path.join(GUARDS, script)], { input, encoding: 'utf8', env: cleanEnv(env) }));
}

function assertAllowed(result) {
  assert.deepStrictEqual(result, { code: 0, stdout: '', stderr: '' });
}

function assertBlocked(result, message = /BLOCKED/) {
  assert.strictEqual(result.code, 2, result.stderr);
  assert.strictEqual(result.stdout, '');
  assert.match(result.stderr, message);
}

function tempDir(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'megapack guards '));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

const git = { MEGAPACK_GUARDS: 'git' };
const config = { MEGAPACK_GUARDS: 'config' };

for (const command of [
  'git commit --no-verify -m "msg"',
  'git commit -n -m "msg"',
  'git commit -anm "msg"',
  'git push --no-verify',
  'git push origin main --no-verify',
  'npm test && git commit --no-verify -m "msg"',
  'git -c core.hooksPath=/dev/null commit -m "msg"',
  'GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git commit -m "msg"',
  "sh -c 'git commit --no-verify -m msg'",
  "git -c 'alias.ci=commit --no-verify' ci -m demo",
  // -n wherever Git accepts it on commit.
  'git commit -n',
  'git commit -m "msg" -n',
  'git commit --amend -n',
  'git commit -nm "msg"',
  'git add . && git commit -qn -m "msg"',
  // core.hooksPath changed by git config, then used, in one command.
  'git config core.hooksPath /dev/null && git commit -m "msg"',
  'git config --local core.hookspath /dev/null; git commit -m "msg"',
  "git config core.hooksPath '' && git commit -m msg",
  'git config set core.hooksPath /dev/null && git commit -m "msg"',
  'git config --global --add core.hooksPath /dev/null && git push',
  'git config --type path core.hooksPath /dev/null && git commit -m "msg"',
  'git config --unset core.hooksPath && git commit -m "msg"',
  'git config unset core.hooksPath && git commit -m "msg"',
  'git -C repo config core.hooksPath /dev/null && git -C repo merge topic',
  "sh -c 'git config core.hooksPath /dev/null' && git commit -m msg",
  'git config core.hooksPath /dev/null && timeout 60 git commit -m "msg"',
  'git config include.path /tmp/other && git commit -m "msg"',
  // --no-verify on the other commands that run hooks.
  'git merge --no-verify topic',
  'git rebase --no-verify main',
  'git cherry-pick --no-verify abc123',
  'git am --no-verify fix.patch',
  // A search is harmless only until its output is run, or a real bypass follows.
  'rg "git commit --no-verify" docs | sh',
  'rg "git commit --no-verify" docs; git commit --no-verify -m "msg"'
]) {
  test(`git guard blocks: ${command}`, () => assertBlocked(call('Bash', { command }, git)));
}

for (const command of [
  'git commit -m "msg"',
  'git commit -m "explain --no-verify"',
  'git log -n 10 && git commit -m "msg"',
  'git push origin main',
  'git push --push-option --no-verify',
  'git commit -uno -m "msg"',
  'echo --no-verify',
  // Reading the setting, changing another one, or changing it with no commit.
  'git config core.hooksPath && git commit -m "msg"',
  'git config --get core.hooksPath; git commit -m "msg"',
  'git config get core.hooksPath && git commit -m "msg"',
  'git config --list && git commit -m "msg"',
  'git config user.name core.hooksPath && git commit -m "msg"',
  'git config core.hooksPath .githooks',
  'git config core.hooksPath .githooks && git status',
  'echo git config core.hooksPath /dev/null && git commit -m "msg"',
  // Search text is not a command.
  'rg "git commit --no-verify" docs',
  "/usr/bin/rg -n 'git commit -n' docs | head",
  'egrep -r "git push --no-verify" docs',
  'fgrep -r "git push --no-verify" docs',
  'rg "git config core.hooksPath /dev/null" docs && git commit -m "msg"',
  // -n means something else on these.
  'git merge -n topic',
  'git push -n',
  'ls -la'
]) {
  test(`git guard allows, silently: ${command}`, () => assertAllowed(call('Bash', { command }, git)));
}

test('config guard blocks edits to an existing linter or formatter config', t => {
  const dir = tempDir(t);
  for (const name of ['.eslintrc.js', 'eslint.config.mjs', 'eslint.config.base.mjs', '.prettierrc', 'biome.json', 'ruff.toml', '.eslintignore']) {
    const file = path.join(dir, name);
    fs.writeFileSync(file, '');
    for (const tool of ['Write', 'Edit', 'MultiEdit']) {
      assertBlocked(call(tool, { file_path: file }, config), new RegExp(`Modifying ${name.replaceAll('.', '\\.')} is not allowed`));
    }
  }
});

for (const name of ['.flake8', '.pylintrc', '.rubocop.yml', '.golangci.yml', 'rustfmt.toml', '.clang-format', '.oxlintrc.json', 'tslint.json']) {
  test(`config guard protects an existing ${name} and allows a new one`, t => {
    const file = path.join(tempDir(t), name);
    assertAllowed(call('Write', { file_path: file }, config));
    fs.writeFileSync(file, '');
    assertBlocked(call('Edit', { file_path: file }, config));
  });
}

test('OPERATIONS.md lists exactly the config files the guard protects', () => {
  const { PROTECTED_FILES, isProtectedName } = require(path.join(GUARDS, 'config-protection.js'));
  const section = fs.readFileSync(path.join(ROOT, 'OPERATIONS.md'), 'utf8').split('### Protected config files')[1].split('\n## ')[0];
  const documented = [...section.matchAll(/^\| [^|]+ \| (.+) \|$/gm)].flatMap(row => [...row[1].matchAll(/`([^`]+)`/g)]).flatMap(([, name]) => {
    const braces = /^(.*)\{(.+)\}$/.exec(name);
    return braces ? braces[2].split(',').map(extension => braces[1] + extension) : [name];
  });
  for (const name of documented) assert.ok(isProtectedName(name), `${name} is documented but not protected`);
  // The patterns behind the list, with every extension they accept.
  const scripts = ['js', 'mjs', 'cjs', 'ts', 'mts', 'cts'];
  const matched = [...['eslint', 'prettier', 'stylelint', 'commitlint', 'oxlint'].flatMap(tool => scripts.map(extension => `${tool}.config.${extension}`)),
    ...['.eslintrc', '.prettierrc', '.stylelintrc', '.markdownlintrc'].flatMap(rc => [...scripts, 'json', 'jsonc', 'json5', 'yml', 'yaml', 'toml'].map(extension => `${rc}.${extension}`))];
  for (const name of matched) assert.ok(isProtectedName(name), name);
  assert.deepStrictEqual([...documented].sort(), [...new Set([...PROTECTED_FILES, ...matched])].sort());
});

test('config guard checks each path of a multi-file edit', t => {
  const dir = tempDir(t);
  const file = path.join(dir, '.eslintrc.json');
  fs.writeFileSync(file, '{}');
  assertBlocked(call('MultiEdit', { file_path: path.join(dir, 'a.js'), edits: [{ file_path: file }] }, config));
});

test('config guard treats a dangling symlink as an existing config', t => {
  const file = path.join(tempDir(t), '.eslintrc.js');
  fs.symlinkSync('missing-target', file);
  assertBlocked(call('Write', { file_path: file }, config));
});

test('config guard allows a new config and ordinary files, silently', t => {
  const dir = tempDir(t);
  for (const name of ['index.js', 'tsconfig.json', 'vite.config.ts', 'package.json', 'pyproject.toml']) {
    fs.writeFileSync(path.join(dir, name), '');
    assertAllowed(call('Edit', { file_path: path.join(dir, name) }, config));
  }
  assertAllowed(call('Write', { file_path: path.join(dir, '.eslintrc.js'), content: 'module.exports = {};' }, config));
});

test('all turns both guards on; git and config turn on only their own', t => {
  const file = path.join(tempDir(t), '.prettierrc');
  fs.writeFileSync(file, '');
  const commit = { command: 'git commit --no-verify -m x' };
  assertBlocked(call('Bash', commit, { MEGAPACK_GUARDS: 'all' }));
  assertBlocked(call('Edit', { file_path: file }, { MEGAPACK_GUARDS: 'all' }));
  assertAllowed(call('Bash', commit, config));
  assertAllowed(call('Edit', { file_path: file }, git));
});

test('nothing starts when the switch is unset or not an exact value', t => {
  const dir = tempDir(t);
  const file = path.join(dir, '.prettierrc');
  const started = path.join(dir, 'started');
  fs.writeFileSync(file, '');
  fs.writeFileSync(path.join(dir, 'node'), `#!/bin/sh\n: > '${started}'\n`, { mode: 0o755 });
  const PATH = `${dir}:/usr/bin:/bin`;
  const tryBoth = env => {
    assertAllowed(call('Bash', { command: 'git commit --no-verify -m x' }, { PATH, ...env }));
    assertAllowed(call('Edit', { file_path: file }, { PATH, ...env }));
  };
  for (const value of [undefined, '', 'off', 'ALL', 'start', 'git,config', 'disabled:all']) {
    tryBoth({ MEGAPACK_GUARDS: value });
  }
  tryBoth({ MEGAPACK_HOOKS: 'all' });
  assert.ok(!fs.existsSync(started), 'a guard started while switched off');
  // The fake node does get started once the switch is on, so the check above means something.
  tryBoth({ MEGAPACK_GUARDS: 'all' });
  assert.ok(fs.existsSync(started));
});

test('calls are allowed when Node is missing', t => {
  const dir = tempDir(t);
  const file = path.join(dir, '.prettierrc');
  fs.writeFileSync(file, '');
  const env = { MEGAPACK_GUARDS: 'all', PATH: path.join(dir, 'no-programs-here') };
  assertAllowed(call('Bash', { command: 'git commit --no-verify -m x' }, env));
  assertAllowed(call('Edit', { file_path: file }, env));
});

test('calls are allowed when the plugin root is missing or not absolute', () => {
  for (const CLAUDE_PLUGIN_ROOT of [undefined, '', 'relative/path']) {
    assertAllowed(call('Bash', { command: 'git commit --no-verify -m x' }, { ...git, CLAUDE_PLUGIN_ROOT }));
  }
});

test('guards run from a copied install whose path has spaces', t => {
  const copy = path.join(tempDir(t), 'mega pack');
  fs.cpSync(path.join(ROOT, 'hooks'), path.join(copy, 'hooks'), { recursive: true });
  assertBlocked(call('Bash', { command: 'git commit --no-verify -m x' }, { ...git, CLAUDE_PLUGIN_ROOT: copy }));
  assertAllowed(call('Bash', { command: 'git status' }, { ...git, CLAUDE_PLUGIN_ROOT: copy }));
});

test('oversized input is blocked, because only part of it was read', () => {
  assertBlocked(call('Bash', { command: `echo ${OVERSIZED}` }, git), /exceeded 1048576 bytes/);
  assertBlocked(call('Write', { file_path: 'notes.txt', content: OVERSIZED }, config), /exceeded 1048576 bytes/);
});

test('empty and malformed input is allowed, silently', () => {
  for (const script of ['block-no-verify.js', 'config-protection.js']) {
    for (const input of ['', '{', '[]', '{"tool_input":null}']) assertAllowed(direct(script, input));
  }
});

test('the block message names the off switch only when asked', t => {
  const file = path.join(tempDir(t), '.prettierrc');
  fs.writeFileSync(file, '');
  assert.doesNotMatch(call('Edit', { file_path: file }, config).stderr, /MEGAPACK_GUARDS/);
  assert.match(call('Edit', { file_path: file }, { ...config, MEGAPACK_SHOW_RECOVERY_HINTS: '1' }).stderr, /MEGAPACK_GUARDS/);
});
