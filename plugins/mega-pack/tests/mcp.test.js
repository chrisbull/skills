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
const TOOL_NAMES = ['playbook_search', 'playbook_read', 'route'];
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

test('lookups return exactly what pack.py prints', async t => {
  const server = startServer(t);
  const cases = [
    ['playbook_search', { topic: 'debug a crash' }, ['playbook', '--', 'debug a crash']],
    ['playbook_search', { topic: 'plan', domain: 'build' }, ['playbook', '--domain', 'build', '--', 'plan']],
    ['playbook_search', { topic: '--show' }, ['playbook', '--', '--show']],
    ['playbook_search', { topic: 'zzzz "$(id)" é' }, ['playbook', '--', 'zzzz "$(id)" é']],
    ['playbook_read', { id: 'superpowers:systematic-debugging' }, ['playbook', '--show', '--', 'superpowers:systematic-debugging']],
    ['playbook_read', { id: 'superpowers:no-such-thing' }, ['playbook', '--show', '--', 'superpowers:no-such-thing']],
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
