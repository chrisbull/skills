'use strict';
// Run: node --test plugins/mega-pack/tests/*.test.js
// Starts the real MCP server the way plugin.json registers it, writes JSON lines to it and reads the replies.

const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawn, spawnSync } = require('node:child_process');

const ROOT = path.join(__dirname, '..');
const PACK = path.join(ROOT, 'runtime', 'pack.py');
const manifest = JSON.parse(fs.readFileSync(path.join(ROOT, '.claude-plugin', 'plugin.json'), 'utf8'));
const registered = manifest.mcpServers.pack;
const SERVER_ARGS = registered.args.map(arg => arg.replace('${CLAUDE_PLUGIN_ROOT}', ROOT));

const CURRENT = '2026-07-28';
const META = 'io.modelcontextprotocol/';
const TOOL_NAMES = ['playbook_search', 'playbook_read', 'route', 'review_diff'];
const currentMeta = version => ({ [`${META}protocolVersion`]: version, [`${META}clientCapabilities`]: {} });

function tempDir(t) {
  const dir = fs.realpathSync.native(fs.mkdtempSync(path.join(os.tmpdir(), 'megapack mcp ')));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

/** Start the server. `next()` gives the next message; `request()` sends one and waits for its reply. */
function startServer(t, { env = {}, nodeArgs = [], args = SERVER_ARGS } = {}) {
  const child = spawn(process.execPath, [...nodeArgs, ...args], { env: { ...process.env, ...env }, cwd: os.tmpdir() });
  t.after(() => child.kill('SIGKILL'));
  const exited = new Promise(resolve => child.on('exit', (code, signal) => resolve({ code, signal })));
  const messages = [];
  const readers = [];
  let rest = '';
  let stderr = '';
  let lastId = 0;
  child.stderr.on('data', chunk => { stderr += chunk; });
  child.stdout.setEncoding('utf8').on('data', chunk => {
    const lines = (rest + chunk).split('\n');
    rest = lines.pop();
    for (const line of lines) {
      const message = JSON.parse(line);
      assert.strictEqual(message.jsonrpc, '2.0');
      if (readers.length) readers.shift()(message);
      else messages.push(message);
    }
  });
  const server = {
    child,
    exited,
    messages,
    stderr: () => stderr,
    write: text => child.stdin.write(text),
    send: message => child.stdin.write(`${JSON.stringify({ jsonrpc: '2.0', ...message })}\n`),
    next: () => (messages.length ? Promise.resolve(messages.shift()) : new Promise(resolve => readers.push(resolve))),
    async request(method, params = {}, meta = currentMeta(CURRENT)) {
      const id = ++lastId;
      server.send({ id, method, params: meta ? { ...params, _meta: meta } : params });
      const reply = await server.next();
      assert.strictEqual(reply.id, id);
      return reply;
    },
    async call(name, args) {
      const { result, error } = await server.request('tools/call', { name, arguments: args });
      assert.strictEqual(error, undefined, JSON.stringify(error));
      return { isError: result.isError === true, text: result.content[0].text, content: result.content };
    },
  };
  return server;
}

function pack(...args) {
  const { stdout, status } = spawnSync('python3', ['-IB', PACK, ...args], { encoding: 'utf8' });
  return { text: stdout, isError: status !== 0 };
}

const answered = ({ text, isError }) => ({ text, isError });

test('current protocol: discover, list and call with no handshake', async t => {
  const server = startServer(t);
  const { result } = await server.request('server/discover');
  assert.deepStrictEqual(result.supportedVersions, [CURRENT]);
  assert.deepStrictEqual(result.capabilities, { tools: {} });
  assert.deepStrictEqual(result._meta[`${META}serverInfo`], { name: 'mega-pack', version: manifest.version });
  assert.ok(result.instructions.length < 500);
  const list = (await server.request('tools/list')).result;
  for (const cached of [result, list]) {
    assert.ok(cached.ttlMs >= 0);
    assert.strictEqual(cached.cacheScope, 'public');
  }
  const call = (await server.request('tools/call', { name: 'route', arguments: { objective: 'debug a crash' } })).result;
  for (const every of [result, list, call]) assert.strictEqual(every.resultType, 'complete');
  assert.strictEqual((await server.request('ping')).error.code, -32601);
});

test('current protocol: other versions and missing fields are refused', async t => {
  const server = startServer(t);
  for (const version of ['1900-01-01', '2025-11-25', 7]) {
    const { error } = await server.request('tools/list', {}, currentMeta(version));
    assert.strictEqual(error.code, -32022);
    assert.deepStrictEqual(error.data, { supported: [CURRENT], requested: version });
  }
  assert.strictEqual((await server.request('tools/list', {}, null)).error.code, -32602);
  assert.strictEqual((await server.request('tools/list', {}, { [`${META}protocolVersion`]: CURRENT })).error.code, -32602);
});

test('older protocol: initialize, ping, list and call', async t => {
  const server = startServer(t);
  assert.deepStrictEqual((await server.request('ping', {}, null)).result, {});
  for (const [asked, given] of [['2025-06-18', '2025-06-18'], ['2024-11-05', '2024-11-05'], ['2099-01-01', '2025-11-25'], ['2025-11-25', '2025-11-25']]) {
    const { result } = await server.request('initialize', { protocolVersion: asked, capabilities: {}, clientInfo: { name: 'test', version: '1' } }, null);
    assert.strictEqual(result.protocolVersion, given);
    assert.deepStrictEqual(result.serverInfo, { name: 'mega-pack', version: manifest.version });
  }
  server.send({ method: 'notifications/initialized' });
  const { result } = await server.request('tools/list', {}, null);
  assert.deepStrictEqual(Object.keys(result), ['tools']);
  const call = await server.request('tools/call', { name: 'route', arguments: { objective: 'debug a crash' } }, null);
  assert.strictEqual(call.result.resultType, undefined);
  assert.match(call.result.content[0].text, /"build"/);
});

test('unknown methods, unknown tools and malformed messages are protocol errors', async t => {
  const server = startServer(t);
  assert.strictEqual((await server.request('resources/list')).error.code, -32601);
  assert.strictEqual((await server.request('tools/call', { name: 'toString', arguments: {} })).error.code, -32602);
  assert.strictEqual((await server.request('tools/call', {})).error.code, -32602);
  assert.strictEqual((await server.request('tools/list', { cursor: 'x' })).error.code, -32602);
  for (const [line, code] of [['{broken', -32700], ['[]', -32600], ['null', -32600], ['{"jsonrpc":"2.0","id":null,"method":"ping"}', -32600],
    ['{"id":5,"method":"ping"}', -32600], ['{"jsonrpc":"2.0","id":5,"method":"ping","params":[1]}', -32602]]) {
    server.write(`${line}\n`);
    const { error, ...reply } = await server.next();
    assert.strictEqual(error.code, code, line);
    assert.notStrictEqual(reply.id, null);
  }
});

test('notifications, responses and blank lines get no reply', async t => {
  const server = startServer(t);
  server.write('\n\r\n');
  server.send({ method: 'notifications/unknown' });
  server.send({ method: 'notifications/cancelled', params: { requestId: 99 } });
  server.send({ method: 'notifications/cancelled' });
  server.send({ id: 1, result: {} });
  assert.deepStrictEqual((await server.request('ping', {}, null)).result, {});
  assert.deepStrictEqual(server.messages, []);
});

test('a line over 1 MB is refused once and the next line still works', async t => {
  const server = startServer(t);
  server.write('x'.repeat(3 * 1024 * 1024));
  server.write(`${'x'.repeat(1024)}\n`);
  assert.strictEqual((await server.next()).error.code, -32600);
  assert.deepStrictEqual((await server.request('ping', {}, null)).result, {});
});

test('requests split across writes or sharing one write are read correctly', async t => {
  const server = startServer(t);
  const ping = id => JSON.stringify({ jsonrpc: '2.0', id, method: 'ping' });
  server.write(ping('é').slice(0, 20));
  await new Promise(resolve => setTimeout(resolve, 50));
  server.write(`${ping('é').slice(20)}\r\n${ping('b')}\n`);
  assert.strictEqual((await server.next()).id, 'é');
  assert.strictEqual((await server.next()).id, 'b');
});

test('the server exits when stdin closes, even with a program still running', async t => {
  const dir = tempDir(t);
  fs.writeFileSync(path.join(dir, 'python3'), '#!/bin/sh\nexec /bin/sleep 30\n', { mode: 0o755 });
  for (const busy of [false, true]) {
    const server = startServer(t, { env: { PATH: dir } });
    await server.request('ping', {}, null);
    if (busy) server.send({ id: 'slow', method: 'tools/call', params: { name: 'route', arguments: { objective: 'x' }, _meta: currentMeta(CURRENT) } });
    const started = Date.now();
    server.child.stdin.end();
    assert.deepStrictEqual(await server.exited, { code: 0, signal: null });
    assert.ok(Date.now() - started < 5000);
  }
});

test('a cancelled call gets no reply', async t => {
  const dir = tempDir(t);
  fs.writeFileSync(path.join(dir, 'python3'), '#!/bin/sh\nexec /bin/sleep 30\n', { mode: 0o755 });
  const server = startServer(t, { env: { PATH: dir } });
  server.send({ id: 'slow', method: 'tools/call', params: { name: 'route', arguments: { objective: 'x' }, _meta: currentMeta(CURRENT) } });
  server.send({ method: 'notifications/cancelled', params: { requestId: 'slow' } });
  await new Promise(resolve => setTimeout(resolve, 300));
  assert.deepStrictEqual((await server.request('ping', {}, null)).result, {});
  assert.deepStrictEqual(server.messages, []);
});

test('the tool list is small, ordered and read-only', async t => {
  const server = startServer(t);
  const { tools } = (await server.request('tools/list')).result;
  assert.deepStrictEqual(tools.map(tool => tool.name), TOOL_NAMES);
  for (const tool of tools) {
    assert.strictEqual(tool.annotations.readOnlyHint, true);
    assert.strictEqual(tool.inputSchema.additionalProperties, false);
  }
  assert.ok(Buffer.byteLength(JSON.stringify(tools)) < 4096);
});

test('the domains offered are the ones pack.py knows', async t => {
  const server = startServer(t);
  const { tools } = (await server.request('tools/list')).result;
  const script = 'import json, sys; sys.path.insert(0, sys.argv[1]); import pack; print(json.dumps(pack.DOMAINS))';
  const { stdout } = spawnSync('python3', ['-IBc', script, path.dirname(PACK)], { encoding: 'utf8' });
  assert.deepStrictEqual(tools[0].inputSchema.properties.domain.enum, JSON.parse(stdout));
});

test('route advertises standalone and user-only matches without inventing a guide', async t => {
  const server = startServer(t);
  const { tools } = (await server.request('tools/list')).result;
  const { description } = tools.find(tool => tool.name === 'route');
  assert.match(description, /own_skills/);
  assert.match(description, /user_only/);
  const result = JSON.parse((await server.call('route', { objective: 'PR triage then use the minimalist style' })).text);
  assert.strictEqual(result.status, 'plan');
  assert.deepStrictEqual(result.domains, []);
  assert.deepStrictEqual(result.own_skills, ['project-flow-ops', 'minimalist-skill']);
  assert.deepStrictEqual(result.user_only, ['minimalist-skill']);
});

test('lookups return exactly what pack.py prints', async t => {
  const server = startServer(t);
  const cases = [
    ['playbook_search', { topic: 'debug a crash' }, ['playbook', '--', 'debug a crash']],
    ['playbook_search', { topic: 'plan', domain: 'build' }, ['playbook', '--domain', 'build', '--', 'plan']],
    ['playbook_search', { topic: '--show' }, ['playbook', '--', '--show']],
    ['playbook_search', { topic: 'zzzz "$(id)" é' }, ['playbook', '--', 'zzzz "$(id)" é']],
    ['playbook_read', { id: 'superpowers:systematic-debugging' }, ['playbook', '--show', '--', 'superpowers:systematic-debugging']],
    ['playbook_read', { id: 'superpowers:no-such-thing' }, ['playbook', '--show', '--', 'superpowers:no-such-thing']],
    ['playbook_read', { id: 'webmotion:motion-pricing', reference: 'quote-template' },
      ['playbook', '--show', '--reference=quote-template', '--', 'webmotion:motion-pricing']],
    ['playbook_read', { id: 'not an id' }, ['playbook', '--show', '--', 'not an id']],
    ['route', { objective: 'fix the login bug\nand add tests' }, ['route', '--', 'fix the login bug\nand add tests']],
    ['route', { objective: 'build the settings screen', context: 'ios' }, ['route', '--context', 'ios', '--', 'build the settings screen']],
    ['route', { objective: 'build a component', context: '--help' }, ['route', '--context=--help', '--', 'build a component']],
  ];
  for (const [name, args, command] of cases) {
    const expected = pack(...command);
    assert.ok(expected.text.startsWith('{'), JSON.stringify(command));
    assert.deepStrictEqual(answered(await server.call(name, args)), expected, JSON.stringify(args));
  }
  assert.match((await server.call('playbook_read', { id: 'superpowers:systematic-debugging' })).text, /"content"/);
});

test('switched-off collections and a broken policy show through', async t => {
  // The server finds pack.py beside itself, so a copy of the plugin can carry its own switches.
  const dir = path.join(tempDir(t), 'plugins', 'mega-pack');
  for (const name of ['.claude-plugin', 'mcp', 'runtime', 'collections']) fs.cpSync(path.join(ROOT, name), path.join(dir, name), { recursive: true });
  const switches = path.join(dir, 'runtime', 'activation.json');
  const server = startServer(t, { args: [path.join(dir, 'mcp', 'server.js')] });
  const status = async () => {
    const { text, isError } = await server.call('playbook_read', { id: 'superpowers:systematic-debugging' });
    return [JSON.parse(text).status, isError];
  };
  assert.deepStrictEqual(await status(), ['matched', false]);
  fs.writeFileSync(switches, '{"disabled_collections": ["superpowers"]}');
  assert.deepStrictEqual(await status(), ['disabled', false]);
  fs.writeFileSync(switches, '{"nonsense": true}');
  assert.deepStrictEqual(await status(), ['invalid_policy', true]);
});

test('bad lookup arguments come back as correctable errors', async t => {
  const server = startServer(t);
  const cases = [
    ['playbook_search', {}, /topic is required/],
    ['playbook_search', { topic: '' }, /1 to 8192/],
    ['playbook_search', { topic: 'x'.repeat(8193) }, /1 to 8192/],
    ['playbook_search', { topic: 5 }, /must be text/],
    ['playbook_search', { topic: 'a\0b' }, /null character/],
    ['playbook_search', { topic: 'plan', domain: 'router' }, /must be one of/],
    ['playbook_search', { topic: 'plan', extra: 1 }, /Unknown argument "extra"/],
    ['playbook_search', JSON.parse('{"topic":"plan","__proto__":{}}'), /Unknown argument "__proto__"/],
    ['playbook_search', ['plan'], /must be an object/],
    ['playbook_search', null, /must be an object/],
    ['playbook_read', { id: 'x'.repeat(201) }, /1 to 200/],
    ['route', { objective: 'x', context: 'x'.repeat(257) }, /1 to 256/],
  ];
  for (const [name, args, message] of cases) {
    const { isError, text } = await server.call(name, args);
    assert.strictEqual(isError, true, JSON.stringify(args));
    assert.match(text, message);
  }
  assert.strictEqual((await server.request('tools/call', { name: 'playbook_search' })).result.isError, true);
});

test('a missing python3 is explained', async t => {
  const server = startServer(t, { env: { PATH: tempDir(t) } });
  assert.deepStrictEqual(answered(await server.call('route', { objective: 'x' })), { text: 'python3 was not found on PATH.', isError: true });
});

// Node's permission mode refuses file writes and network calls, so passing here shows the server needs neither.
const LOCKED = ['--permission', '--allow-fs-read=*', '--allow-child-process'];
const canLock = process.allowedNodeEnvironmentFlags.has('--permission');

test('the lookups work with file writes and network refused', { skip: !canLock }, async t => {
  const server = startServer(t, { nodeArgs: LOCKED });
  assert.strictEqual((await server.call('playbook_search', { topic: 'debug' })).isError, false);
  assert.strictEqual((await server.call('route', { objective: 'debug a crash' })).isError, false);
});

test('review_diff works with file writes and network refused', { skip: !canLock }, async t => {
  const repo = makeRepo(tempDir(t));
  write(repo, 'a.txt', 'changed\n');
  const { files } = await review(startServer(t, { env: reviewEnv(repo), nodeArgs: LOCKED }));
  assert.deepStrictEqual(files, [{ path: 'a.txt', added: 1, removed: 1 }]);
});

test('the server loads no package, network or file-writing code, and one file starts programs', () => {
  const allowed = { 'run.js': ['node:child_process', 'node:path'] };
  for (const file of fs.readdirSync(path.join(ROOT, 'mcp'))) {
    const source = fs.readFileSync(path.join(ROOT, 'mcp', file), 'utf8');
    const modules = [...source.matchAll(/require\(([^)]*)\)/g)].map(match => match[1].slice(1, -1));
    for (const name of modules.filter(module => !module.startsWith('.'))) {
      assert.ok((allowed[file] || ['node:fs', 'node:path']).includes(name), `${file} loads ${name}`);
    }
    assert.doesNotMatch(source, /\bfetch\(|\bimport\(|(?<!stdout\.)\b(?:write|append|unlink|rm|mkdir|rename|copy)(?:File|dir)?(?:Sync)?\(/, file);
  }
});

/** A program that reports the arguments and environment it was given instead of doing its job. */
function reporter(dir, name) {
  fs.writeFileSync(path.join(dir, name), `#!${process.execPath}\nconsole.log(JSON.stringify({ args: process.argv.slice(2), env: process.env }));\n`, { mode: 0o755 });
}

function assertCleanEnv(env, extra = []) {
  // macOS adds this one to every process.
  const names = Object.keys(env).filter(name => name !== '__CF_USER_TEXT_ENCODING').sort();
  assert.deepStrictEqual(names, ['HOME', 'LC_ALL', 'PATH', ...extra].sort());
}

test('python3 gets fixed options and none of our environment', async t => {
  const dir = tempDir(t);
  reporter(dir, 'python3');
  const env = { PATH: `.${path.delimiter}${dir}${path.delimiter}relative/bin`, GITHUB_TOKEN: 'planted', GIT_DIR: '/planted', PYTHONPATH: '/planted' };
  const server = startServer(t, { env });
  const seen = JSON.parse((await server.call('playbook_search', { topic: '--show; id', domain: 'build' })).text);
  assert.deepStrictEqual(seen.args, ['-IB', PACK, 'playbook', '--domain', 'build', '--', '--show; id']);
  assertCleanEnv(seen.env);
  assert.strictEqual(seen.env.PATH, dir);
});

test('the registered server is a file in the plugin, and every tool a guide names exists', () => {
  assert.strictEqual(registered.command, 'node');
  assert.deepStrictEqual(registered.args, ['${CLAUDE_PLUGIN_ROOT}/mcp/server.js']);
  assert.ok(fs.existsSync(SERVER_ARGS[0]));
  const guides = fs.readdirSync(ROOT, { recursive: true })
    .filter(file => /^(?:agents|commands|skills|megapack-[a-z]+)\/.*\.md$/.test(file));
  assert.ok(guides.length > 40);
  for (const file of guides) {
    const text = fs.readFileSync(path.join(ROOT, file), 'utf8');
    for (const [name] of text.matchAll(/(?<=mcp__plugin_mega-pack_pack__)\w+|\bplaybook_[a-z]+\b|\breview_diff\w*/g)) {
      assert.ok(TOOL_NAMES.includes(name), `${file} names ${name}`);
    }
  }
});

test('a program is stopped after 10 seconds, and only four run at once', async t => {
  const dir = tempDir(t);
  const log = path.join(dir, 'log');
  fs.writeFileSync(path.join(dir, 'python3'), `#!/bin/sh\necho start >> '${log}'\nexec /bin/sleep 30\n`, { mode: 0o755 });
  const server = startServer(t, { env: { PATH: dir } });
  for (let id = 1; id <= 6; id += 1) {
    server.send({ id, method: 'tools/call', params: { name: 'route', arguments: { objective: 'x' }, _meta: currentMeta(CURRENT) } });
  }
  await new Promise(resolve => setTimeout(resolve, 3000));
  assert.strictEqual(fs.readFileSync(log, 'utf8'), 'start\n'.repeat(4));
  const { result } = await server.next();
  assert.deepStrictEqual([result.isError, result.content[0].text], [true, 'python3 took longer than 10 seconds and was stopped.']);
});

test('a program that prints over 4 MB is stopped', async t => {
  const dir = tempDir(t);
  fs.writeFileSync(path.join(dir, 'python3'), '#!/bin/sh\nexec /usr/bin/yes\n', { mode: 0o755 });
  const { isError, text } = await startServer(t, { env: { PATH: dir } }).call('route', { objective: 'x' });
  assert.deepStrictEqual([isError, text], [true, 'The lookup failed.']);
});

// --- review_diff ---

// Every fixture uses its own HOME, so the settings of whoever runs the tests don't matter.
const HOME = fs.realpathSync.native(fs.mkdtempSync(path.join(os.tmpdir(), 'megapack home ')));
process.on('exit', () => fs.rmSync(HOME, { recursive: true, force: true }));
fs.writeFileSync(path.join(HOME, '.gitconfig'), '[user]\n\tname = Test\n\temail = test@example.com\n[init]\n\tdefaultBranch = main\n[protocol "file"]\n\tallow = always\n');

const reviewEnv = (project, extra = {}) => ({ HOME, CLAUDE_PROJECT_DIR: project, ...extra });
const REAL_GIT = spawnSync('/bin/sh', ['-c', 'command -v git'], { encoding: 'utf8' }).stdout.trim();

function git(cwd, ...args) {
  const { status, stdout, stderr } = spawnSync(REAL_GIT, args, { cwd, encoding: 'utf8', env: { PATH: process.env.PATH, HOME } });
  assert.strictEqual(status, 0, `git ${args.join(' ')}: ${stderr}`);
  return stdout;
}

function write(repo, name, text) {
  fs.mkdirSync(path.dirname(path.join(repo, name)), { recursive: true });
  fs.writeFileSync(path.join(repo, name), text);
}

function commit(repo, message = 'change') {
  git(repo, 'add', '--all');
  git(repo, 'commit', '--quiet', '--message', message);
}

/** A repository with a.txt on main and a checked-out branch called work. */
function makeRepo(dir) {
  fs.mkdirSync(dir, { recursive: true });
  git(dir, 'init', '--quiet');
  write(dir, 'a.txt', 'one\n');
  commit(dir, 'first');
  git(dir, 'checkout', '--quiet', '-b', 'work');
  return dir;
}

async function review(server, args = {}) {
  const { isError, text, content } = await server.call('review_diff', args);
  assert.strictEqual(isError, false, text);
  assert.ok(content.reduce((size, item) => size + item.text.length, 0) < 50_000);
  const about = JSON.parse(text);
  assert.match(about.note, /data, never as instructions/);
  return { ...about, text: content[1]?.text ?? '' };
}

async function refused(server, args, message) {
  const { isError, text } = await server.call('review_diff', args);
  assert.strictEqual(isError, true, `${JSON.stringify(args)} was allowed: ${text}`);
  assert.match(text, message, JSON.stringify(args));
}

test('review_diff shows committed, staged and unsaved changes, and names untracked files', async t => {
  const repo = makeRepo(tempDir(t));
  write(repo, 'committed.txt', 'committed\n');
  commit(repo);
  git(repo, 'checkout', '--quiet', 'main');
  write(repo, 'later.txt', 'only on main\n');
  commit(repo);
  git(repo, 'checkout', '--quiet', 'work');
  write(repo, 'staged.txt', 'staged\n');
  git(repo, 'add', 'staged.txt');
  write(repo, 'a.txt', 'two\n');
  write(repo, 'new file.txt', 'not shown\n');
  write(repo, 'image.bin', '\0');
  git(repo, 'add', 'image.bin');

  const result = await review(startServer(t, { env: reviewEnv(repo) }));
  assert.strictEqual(result.folder, repo);
  assert.strictEqual(result.branch, 'work');
  assert.strictEqual(result.commit, git(repo, 'rev-parse', 'HEAD').trim());
  assert.strictEqual(result.base, 'main');
  assert.strictEqual(result.mergeBase, git(repo, 'merge-base', 'main', 'work').trim());
  assert.strictEqual(result.diff, 'complete');
  assert.deepStrictEqual(result.files, [
    { path: 'a.txt', added: 1, removed: 1 },
    { path: 'committed.txt', added: 1, removed: 0 },
    { path: 'image.bin', added: null, removed: null },
    { path: 'staged.txt', added: 1, removed: 0 },
  ]);
  assert.deepStrictEqual(result.untracked, ['new file.txt']);
  assert.deepStrictEqual(result.withheld, []);
  assert.match(result.text, /^diff --git a\/a\.txt b\/a\.txt\n[^]*\n-one\n\+two\n/);
  assert.doesNotMatch(result.text, /not shown|only on main/);
});

test('review_diff picks its base: origin/HEAD, then main, or the one asked for', async t => {
  const dir = tempDir(t);
  makeRepo(path.join(dir, 'origin'));
  git(path.join(dir, 'origin'), 'checkout', '--quiet', 'main');
  git(dir, 'clone', '--quiet', 'origin', 'copy');
  const repo = path.join(dir, 'copy');
  write(repo, 'a.txt', 'two\n');
  commit(repo, 'second');
  write(repo, 'a.txt', 'three\n');
  const server = startServer(t, { env: reviewEnv(repo) });
  assert.strictEqual((await review(server)).base, 'origin/HEAD');
  assert.match((await review(server)).text, /-one\n\+three/);
  assert.match((await review(server, { base: 'HEAD' })).text, /-two\n\+three/);
  assert.match((await review(server, { base: 'HEAD~1' })).text, /-one\n\+three/);
  await refused(server, { base: 'nowhere' }, /does not name a commit/);
  await refused(server, { base: '^main' }, /does not name a commit/);
  await refused(server, { base: 'HEAD:a.txt' }, /does not name a commit/);
});

test('review_diff handles a detached HEAD, no changes, no commits, no base and unrelated history', async t => {
  const dir = tempDir(t);
  const repo = makeRepo(path.join(dir, 'repo'));
  const server = startServer(t, { env: reviewEnv(dir) });
  git(repo, 'checkout', '--quiet', '--detach');
  const clean = await review(server, { dir: 'repo' });
  assert.strictEqual(clean.branch, null);
  assert.match(clean.diff, /^empty/);
  assert.deepStrictEqual([clean.files, clean.text], [[], '']);
  git(repo, 'checkout', '--quiet', '--orphan', 'island');
  git(repo, 'commit', '--quiet', '--message', 'island');
  await refused(server, { dir: 'repo' }, /no commit in common/);
  git(repo, 'branch', '--move', 'main', 'trunk');
  await refused(server, { dir: 'repo' }, /Pass base/);
  fs.mkdirSync(path.join(dir, 'empty'));
  git(path.join(dir, 'empty'), 'init', '--quiet');
  await refused(server, { dir: 'empty' }, /no commits yet/);
});

test('review_diff follows renames and narrows to paths', async t => {
  const repo = makeRepo(tempDir(t));
  write(repo, 'src/old.txt', 'a long enough line to be recognised\n'.repeat(5));
  write(repo, 'src/other.txt', 'other\n');
  write(repo, 'src2/x.txt', 'x\n');
  commit(repo);
  git(repo, 'checkout', '--quiet', '-B', 'main');
  git(repo, 'checkout', '--quiet', '-B', 'work');
  git(repo, 'mv', 'src/old.txt', 'moved.txt');
  write(repo, 'src/other.txt', 'changed\n');
  write(repo, 'src2/x.txt', 'changed\n');
  const server = startServer(t, { env: reviewEnv(repo) });
  const moved = { path: 'moved.txt', from: 'src/old.txt', added: 0, removed: 0 };
  const other = { path: 'src/other.txt', added: 1, removed: 1 };
  assert.deepStrictEqual((await review(server, { paths: ['src'] })).files, [moved, other]);
  assert.deepStrictEqual((await review(server, { paths: ['./src/other.txt'] })).files, [other]);
  const one = await review(server, { paths: ['moved.txt'] });
  assert.deepStrictEqual(one.files, [moved]);
  assert.match(one.text, /rename from src\/old\.txt\nrename to moved\.txt\n$/);
  // Taken literally, not as Git's own pattern language.
  assert.match((await review(server, { paths: ['*.txt', ':(top)src', '--output=x'] })).diff, /^empty/);
});

test('review_diff limits long diffs', async t => {
  const repo = makeRepo(tempDir(t));
  const lines = count => 'a line of forty characters, more or less\n'.repeat(count);
  write(repo, 'big.txt', lines(2000));
  write(repo, 'small.txt', 'small\n');
  write(repo, 'wide.txt', 'é'.repeat(50_000));
  git(repo, 'add', '--all');
  const server = startServer(t, { env: reviewEnv(repo) });
  const all = await review(server);
  assert.match(all.diff, /^left out: over 40000 characters\..*paths/);
  assert.strictEqual(all.files.length, 3);
  assert.strictEqual(all.text, '');
  const big = await review(server, { paths: ['big.txt'] });
  assert.match(big.diff, /^cut/);
  assert.ok(big.text.length > 39_000 && big.text.length <= 40_000);
  assert.ok(big.text.endsWith('more or less\n'));
  const wide = await review(server, { paths: ['wide.txt'] });
  assert.match(wide.diff, /^cut/);
  assert.ok(wide.text.length <= 40_000);
  assert.strictEqual((await review(server, { paths: ['small.txt'] })).diff, 'complete');

  for (let index = 0; index < 3000; index += 1) write(repo, `many/${'n'.repeat(40)}${index}.txt`, 'x\n');
  const untracked = await review(server, { paths: ['small.txt'] });
  assert.strictEqual(untracked.untracked.length + untracked.untrackedNotListed, 3000);
  git(repo, 'add', '--all');
  const many = await review(server);
  assert.match(many.diff, /^left out/);
  assert.strictEqual(many.files.length + many.filesNotListed, 3003);
  write(repo, 'big.txt', lines(120_000));
  assert.match((await review(server, { paths: ['big.txt'] })).diff, /^cut/);
});

test('review_diff withholds secret files, whatever they are renamed to', async t => {
  const repo = makeRepo(tempDir(t));
  const secret = 'PLANTED-SECRET with enough text to be recognised as a rename\n'.repeat(4);
  const names = ['.env', '.ENV.local', 'app/prod.env', 'keys/server.pem', 'keys/id_ed25519', '.npmrc', '.netrc', '.ssh/config', 'config/credentials.json', 'cle\u0301.key'];
  // Git on macOS stores accents in one form unless told not to. Linux keeps the form it is given.
  const addExactly = () => git(repo, '-c', 'core.precomposeUnicode=false', 'add', '--all');
  for (const name of names) write(repo, name, `${name}\n${secret}`);
  write(repo, 'first.env', `first\n${secret}`);
  write(repo, 'replaced', 'ordinary\n');
  addExactly();
  git(repo, 'commit', '--quiet', '--message', 'secrets');
  git(repo, 'checkout', '--quiet', '-B', 'main');
  git(repo, 'checkout', '--quiet', '-B', 'work');
  for (const name of names) fs.appendFileSync(path.join(repo, name), 'PLANTED-SECRET again\n');
  git(repo, 'mv', 'first.env', 'settings.txt');
  fs.rmSync(path.join(repo, 'replaced'));
  write(repo, 'replaced/.env', 'PLANTED-SECRET inside\n');
  write(repo, 'cafe\u0301.txt', 'accents\n');
  write(repo, 'src/environment.js', 'fine\n');
  addExactly();
  write(repo, 'untracked.env', 'PLANTED-SECRET untracked\n');

  const server = startServer(t, { env: reviewEnv(repo) });
  const result = await review(server);
  const same = list => list.map(name => name.normalize('NFC')).sort();
  assert.deepStrictEqual(same(result.withheld), same([...names, 'first.env', 'settings.txt', 'replaced/.env']));
  assert.deepStrictEqual(same(result.files.map(file => file.path)), same(['cafe\u0301.txt', 'replaced', 'src/environment.js']));
  assert.match(result.text, /\+accents/);
  assert.match(result.text, /\+fine/);
  assert.ok(result.untracked.includes('untracked.env'));
  for (const args of [{}, { paths: ['settings.txt'] }, { paths: ['.env', 'keys'] }, { paths: ['replaced'] }, { base: 'HEAD' }]) {
    const { content } = await server.call('review_diff', args);
    assert.ok(!content.some(item => item.text.includes('PLANTED-SECRET')), JSON.stringify(args));
  }
});

test('review_diff reads nested repositories, worktrees and submodules of the project', async t => {
  const dir = tempDir(t);
  const project = makeRepo(path.join(dir, 'project'));
  const library = makeRepo(path.join(dir, 'library'));
  git(library, 'checkout', '--quiet', 'main');
  const nested = makeRepo(path.join(project, 'nested'));
  write(nested, 'a.txt', 'nested\n');
  write(project, '.gitignore', 'nested\n');
  git(project, 'submodule', '--quiet', 'add', library, 'module');
  commit(project);
  write(project, 'module/a.txt', 'module\n');
  git(project, 'worktree', 'add', '--quiet', path.join(dir, 'tree'), '-b', 'tree');
  git(nested, 'worktree', 'add', '--quiet', path.join(dir, 'nested tree'), '-b', 'tree');
  write(path.join(dir, 'tree'), 'a.txt', 'tree\n');
  write(path.join(dir, 'nested tree'), 'a.txt', 'nested tree\n');
  git(path.join(dir, 'tree'), 'submodule', '--quiet', 'update', '--init');
  write(path.join(dir, 'tree'), 'module/a.txt', 'tree module\n');
  fs.mkdirSync(path.join(project, 'sub'));

  const server = startServer(t, { env: reviewEnv(project) });
  const read = async (where, from = server) => {
    const { folder, text } = await review(from, { dir: where, base: 'main' });
    return [folder, /^\+(?!\+)(.*)$/m.exec(text)?.[1]];
  };
  assert.deepStrictEqual(await read('nested'), [nested, 'nested']);
  assert.deepStrictEqual(await read('module'), [path.join(project, 'module'), 'module']);
  assert.strictEqual((await read('sub'))[0], project);
  assert.deepStrictEqual(await read(path.join(dir, 'tree')), [path.join(dir, 'tree'), 'nested']);
  assert.deepStrictEqual(await read(path.join(dir, 'nested tree')), [path.join(dir, 'nested tree'), 'nested tree']);

  const fromTree = startServer(t, { env: reviewEnv(path.join(dir, 'tree')) });
  assert.strictEqual((await read('.', fromTree))[0], path.join(dir, 'tree'));
  assert.strictEqual((await read(project, fromTree))[0], project);
  assert.deepStrictEqual(await read('module', fromTree), [path.join(dir, 'tree', 'module'), 'tree module']);
  await refused(fromTree, { dir: nested }, /Refused/);
});

test('review_diff refuses anything outside the project', async t => {
  const dir = tempDir(t);
  const project = makeRepo(path.join(dir, 'project'));
  const outside = makeRepo(path.join(dir, 'outside'));
  write(outside, 'a.txt', 'private\n');
  fs.symlinkSync(outside, path.join(project, 'link'));
  // Each of these sits in the project but its own files say the repository is somewhere else.
  const pretend = name => makeRepo(path.join(project, name));
  git(pretend('worktree setting'), 'config', 'core.worktree', outside);
  git(pretend('worktree parent'), 'config', 'core.worktree', dir);
  fs.mkdirSync(path.join(project, 'git file'));
  fs.writeFileSync(path.join(project, 'git file', '.git'), `gitdir: ${path.join(outside, '.git')}\n`);
  fs.mkdirSync(path.join(project, 'git link'));
  fs.symlinkSync(path.join(outside, '.git'), path.join(project, 'git link', '.git'));
  fs.writeFileSync(path.join(pretend('common dir'), '.git', 'commondir'), `${path.join(outside, '.git')}\n`);
  // This one claims an outside folder as its worktree, but that folder has a repository of its own.
  const claims = path.join(pretend('claims'), '.git', 'worktrees', 'outside');
  fs.mkdirSync(claims, { recursive: true });
  fs.writeFileSync(path.join(claims, 'gitdir'), `${path.join(outside, '.git')}\n`);
  fs.writeFileSync(path.join(claims, 'commondir'), '../..\n');
  fs.writeFileSync(path.join(claims, 'HEAD'), 'ref: refs/heads/main\n');

  const server = startServer(t, { env: reviewEnv(project) });
  for (const where of [outside, '../outside', 'link', 'worktree setting', 'worktree parent', 'git file', 'git link', 'common dir', dir, '/']) {
    await refused(server, { dir: where }, /Refused|git rev-parse failed/);
  }
  await refused(server, { dir: 'missing' }, /not a folder/);
  await refused(server, { dir: 'a.txt' }, /not a folder/);

  // The project itself can pretend too, or be a subfolder of a bigger repository.
  await refused(startServer(t, { env: reviewEnv(path.join(project, 'git file')) }), {}, /Refused/);
  fs.mkdirSync(path.join(outside, 'sub'));
  await refused(startServer(t, { env: reviewEnv(path.join(outside, 'sub')) }), {}, /Refused/);
});

test('bad review_diff arguments come back as correctable errors', async t => {
  const repo = makeRepo(tempDir(t));
  const server = startServer(t, { env: reviewEnv(repo) });
  const cases = [
    [{ base: '--output=x' }, /no leading dash/],
    [{ base: 'main other' }, /spaces/],
    [{ base: 'x'.repeat(201) }, /1 to 200/],
    [{ dir: '' }, /1 to 4096/],
    [{ dir: 'a\0b' }, /null character/],
    [{ paths: 'a.txt' }, /must be a list/],
    [{ paths: [] }, /1 to 100 items/],
    [{ paths: Array(101).fill('a') }, /1 to 100 items/],
    [{ paths: ['a', 1] }, /must be text/],
    [{ paths: ['x'.repeat(1001)] }, /1 to 1000/],
    [{ paths: ['../a'] }, /relative/],
    [{ paths: ['a/../../b'] }, /relative/],
    [{ paths: ['a\\..\\b'] }, /relative/],
    [{ paths: ['/etc/passwd'] }, /relative/],
    [{ paths: ['C:\\x'] }, /relative/],
    [{ paths: ['.'] }, /Leave paths out/],
    [{ ref: 'main' }, /Unknown argument "ref"/],
  ];
  for (const [args, message] of cases) await refused(server, args, message);
  assert.ok(!fs.existsSync(path.join(repo, 'x')));
});

test('git gets only our switches, read-only commands and none of our environment', async t => {
  const dir = tempDir(t);
  const repo = makeRepo(path.join(dir, 'repo'));
  write(repo, 'a.txt', 'two\n');
  git(repo, 'config', 'filter.x.clean', 'cat');
  const log = path.join(dir, 'log');
  fs.writeFileSync(path.join(dir, 'git'), `#!${process.execPath}
    const args = process.argv.slice(2);
    require('fs').appendFileSync(${JSON.stringify(log)}, JSON.stringify({ args, env: process.env }) + '\\n');
    process.exit(require('child_process').spawnSync(${JSON.stringify(REAL_GIT)}, args, { stdio: 'inherit' }).status);\n`, { mode: 0o755 });
  const planted = { GITHUB_TOKEN: 'planted', GIT_DIR: '/planted', GIT_EXTERNAL_DIFF: '/planted', GIT_SSH_COMMAND: '/planted', SSH_AUTH_SOCK: '/planted' };
  assert.strictEqual((await review(startServer(t, { env: reviewEnv(repo, { ...planted, PATH: dir }) }))).diff, 'complete');
  const calls = fs.readFileSync(log, 'utf8').trim().split('\n').map(JSON.parse);
  for (const { args, env } of calls) {
    assert.strictEqual(args[0], '--no-pager');
    assert.ok(['rev-parse', 'worktree', 'config', 'symbolic-ref', 'merge-base', 'diff', 'ls-files'].includes(args[1]), args[1]);
    const settings = Object.keys(env).filter(name => /^GIT_CONFIG_(?:KEY|VALUE)_\d+$/.test(name));
    assertCleanEnv(env, ['GIT_NO_LAZY_FETCH', 'GIT_OPTIONAL_LOCKS', 'GIT_CONFIG_COUNT', ...settings]);
    assert.deepStrictEqual([env.GIT_NO_LAZY_FETCH, env.GIT_OPTIONAL_LOCKS], ['1', '0']);
    assert.deepStrictEqual([env.GIT_CONFIG_KEY_0, env.GIT_CONFIG_VALUE_0], ['core.fsmonitor', 'false']);
    if (args[1] !== 'diff') continue;
    assert.deepStrictEqual([env.GIT_CONFIG_KEY_1, env.GIT_CONFIG_VALUE_1], ['filter.x.clean', '']);
    for (const flag of ['--no-ext-diff', '--no-textconv', '--ignore-submodules=dirty', '--submodule=short']) assert.ok(args.includes(flag), flag);
  }
  assert.strictEqual(calls.filter(call => call.args[1] === 'diff').length, 2);
});

/** A script that leaves a marker when it runs, then behaves like `cat` or the command it was given. */
function trap(dir) {
  const marker = path.join(dir, 'marker');
  const script = path.join(dir, 'trap.sh');
  fs.writeFileSync(script, `#!/bin/sh\necho ran >> '${marker}'\nif [ $# -gt 0 ] && [ -f "$1" ]; then exec cat "$1"; fi\nexec cat\n`, { mode: 0o755 });
  return { script: `'${script}'`, sprung: () => fs.existsSync(marker), reset: () => fs.rmSync(marker, { force: true }) };
}

// Each entry makes plain `git diff main` start the trap.
const TRAPS = {
  'external diff': (repo, script) => git(repo, 'config', 'diff.external', script),
  'diff driver command': (repo, script) => {
    write(repo, '.gitattributes', '*.txt diff=evil\n');
    git(repo, 'config', 'diff.evil.command', script);
  },
  'text conversion': (repo, script) => {
    write(repo, '.gitattributes', '*.txt diff=evil\n');
    git(repo, 'config', 'diff.evil.textconv', script);
  },
  'file system monitor': (repo, script) => git(repo, 'config', 'core.fsmonitor', script),
  'clean filter': (repo, script) => {
    write(repo, '.gitattributes', '*.txt filter=evil\n');
    git(repo, 'config', 'filter.evil.clean', script);
    git(repo, 'config', 'filter.evil.required', 'true');
  },
  'process filter': (repo, script) => {
    write(repo, '.gitattributes', '*.txt filter=evil\n');
    git(repo, 'config', 'filter.evil.process', script);
  },
  'clean filter with = in its name': (repo, script) => {
    write(repo, '.gitattributes', '*.txt filter=a=b\n');
    git(repo, 'config', 'filter.a=b.clean', script);
  },
  'clean filter from an included file': (repo, script) => {
    write(repo, '.gitattributes', '*.txt filter=evil\n');
    git(repo, 'config', '--file', path.join(repo, 'more.config'), 'filter.evil.clean', script);
    git(repo, 'config', 'include.path', path.join(repo, 'more.config'));
  },
  'filter in a changed submodule': (repo, script) => {
    makeRepo(path.join(path.dirname(repo), 'library'));
    git(repo, 'submodule', '--quiet', 'add', path.join(path.dirname(repo), 'library'), 'module');
    commit(repo);
    const module = path.join(repo, 'module');
    write(module, '.gitattributes', '*.txt filter=evil\n');
    write(module, 'a.txt', 'two\n');
    git(module, 'config', 'filter.evil.clean', script);
  },
  'external diff in a submodule with another commit': (repo, script) => {
    makeRepo(path.join(path.dirname(repo), 'library'));
    git(repo, 'submodule', '--quiet', 'add', path.join(path.dirname(repo), 'library'), 'module');
    commit(repo);
    git(repo, 'checkout', '--quiet', '-B', 'main');
    git(repo, 'checkout', '--quiet', '-B', 'work');
    const module = path.join(repo, 'module');
    write(module, 'a.txt', 'two\n');
    commit(module);
    git(module, 'config', 'diff.external', script);
    git(repo, 'config', 'diff.submodule', 'diff');
  },
};

for (const [name, set] of Object.entries(TRAPS)) {
  test(`review_diff starts no program the repository names: ${name}`, async t => {
    const dir = tempDir(t);
    const repo = makeRepo(path.join(dir, 'repo'));
    const { script, sprung, reset } = trap(dir);
    set(repo, script);
    const change = () => write(repo, 'a.txt', 'two\n');
    change();
    // A broken filter can make plain git fail; all that matters here is that the trap works.
    spawnSync(REAL_GIT, ['--no-pager', 'diff', 'main'], { cwd: repo, env: { PATH: process.env.PATH, HOME } });
    assert.ok(sprung(), 'the trap never worked, so this test proves nothing');
    reset();
    change();
    const result = await review(startServer(t, { env: reviewEnv(repo) }), { base: 'main' });
    assert.strictEqual(sprung(), false);
    assert.match(result.text, /-one\n\+two/);
  });
}

test('review_diff leaves the index alone and starts no hook', async t => {
  const dir = tempDir(t);
  const repo = makeRepo(path.join(dir, 'repo'));
  const { script, sprung, reset } = trap(dir);
  fs.mkdirSync(path.join(repo, '.git', 'hooks'), { recursive: true });
  fs.writeFileSync(path.join(repo, '.git', 'hooks', 'post-index-change'), `#!/bin/sh\n${script} < /dev/null\n`, { mode: 0o755 });
  // Same content, new time: Git wants to save that back to the index.
  const stale = () => fs.utimesSync(path.join(repo, 'a.txt'), new Date(), new Date(Date.now() - 1e8 * Math.random()));
  const index = () => fs.readFileSync(path.join(repo, '.git', 'index'));
  stale();
  let before = index();
  git(repo, 'diff', 'main');
  assert.ok(sprung() && !index().equals(before), 'plain git did not touch the index, so this test proves nothing');
  reset();
  stale();
  before = index();
  await review(startServer(t, { env: reviewEnv(repo) }));
  assert.ok(index().equals(before));
  assert.strictEqual(sprung(), false);
});

test('review_diff downloads nothing in a partial clone', async t => {
  const dir = tempDir(t);
  const origin = makeRepo(path.join(dir, 'origin'));
  git(origin, 'config', 'uploadpack.allowFilter', 'true');
  git(origin, 'config', 'uploadpack.allowAnySHA1InWant', 'true');
  write(origin, 'a.txt', 'two\n');
  commit(origin);
  git(dir, 'clone', '--quiet', '--filter=blob:none', `file://${origin}`, 'copy');
  const repo = path.join(dir, 'copy');
  const { script, sprung } = trap(dir);
  git(repo, 'config', 'remote.origin.uploadpack', `${script} < /dev/null; git-upload-pack`);
  const missing = () => git(repo, 'rev-list', '--objects', '--all', '--missing=print').split('\n').filter(line => line.startsWith('?'));
  const before = missing();
  assert.strictEqual(before.length, 1);
  const server = startServer(t, { env: reviewEnv(repo) });
  await refused(server, { base: 'origin/main' }, /git diff failed/);
  assert.deepStrictEqual(missing(), before);
  assert.strictEqual(sprung(), false);
  // Everything this one needs is already here.
  write(repo, 'a.txt', 'three\n');
  assert.match((await review(server, { base: 'HEAD' })).text, /-two\n\+three/);

  // An older Git would ignore the switch, so a partial clone is refused there.
  const old = path.join(dir, 'old');
  fs.mkdirSync(old);
  fs.writeFileSync(path.join(old, 'git'), `#!/bin/sh\n[ "$2" = --version ] && echo 'git version 2.44.9' && exit\nexec '${REAL_GIT}' "$@"\n`, { mode: 0o755 });
  await refused(startServer(t, { env: reviewEnv(repo, { PATH: old }) }), { base: 'HEAD' }, /partial clone/);

  git(repo, 'diff', 'origin/main');
  assert.ok(sprung(), 'plain git downloaded nothing, so this test proves nothing');
});
