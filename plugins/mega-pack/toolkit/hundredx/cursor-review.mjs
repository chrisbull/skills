// One operator-authorized, text-only Cursor SDK review. No CLI, listener, discovery or login.
import { createHash } from 'node:crypto';
import { lstatSync, realpathSync, mkdirSync, openSync, closeSync, fsyncSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { Socket } from 'node:net';
import { isDeepStrictEqual as equal } from 'node:util';

const hash = data => createHash('sha256').update(data).digest('hex');
const id = /^[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,127}$/;
const unconfirmed = () => new Error('Review not confirmed; reconcile the session before proceeding');
function check(ok) {
  if (!ok) throw unconfirmed();
}
function keys(value, expected) {
  check(value && equal(Object.keys(value).sort(), expected.split(' ').sort()));
}
function parametersMatch(params, options) {
  return Array.isArray(params) && params.length === Object.keys(options).length &&
    new Set(params.map(p => p.id)).size === params.length &&
    params.every(p => Object.hasOwn(options, p.id) && p.value === options[p.id]);
}

function select(profile, catalog) {
  keys(profile, 'provider model context options');
  const {provider, model, context, options} = profile;
  check(provider === 'cursor' && context === 300000 && typeof model === 'string' &&
    /^[a-zA-Z0-9][a-zA-Z0-9_.:/@+-]{0,127}$/.test(model) && !/\.\.|\/\//.test(model));
  const effort = ['effort','reasoning_effort','reasoningEffort','thinking'].filter(k => Object.hasOwn(options, k));
  check(effort.length === 1 && ['300k','300000'].includes(options.contextWindow));
  check(Object.keys(options).every(k => [effort[0],'contextWindow','verbosity'].includes(k)) &&
    Object.values(options).every(v => typeof v === 'string' && /^[a-zA-Z0-9_-]{1,32}$/.test(v)));
  const models = catalog.filter(m => m.id === model);
  check(models.length === 1);
  const variants = models[0].variants.filter(v => parametersMatch(v.params, options));
  check(variants.length === 1 && variants[0].isMaxMode === false);
  return {id:model, params:Object.entries(options).map(([id,value]) => ({id,value})), maxMode:false};
}

async function receive(socket, op) {
  const timer = setTimeout(() => socket.destroy(new Error('Review channel timed out')), 10000);
  function read(n) {
    // Drain fragments as they arrive. Leaving a partial frame buffered can hide EOF.
    return new Promise((resolve, reject) => {
      const bytes = Buffer.alloc(n);
      let used = 0;
      function cleanup() {
        socket.off('readable', drain).off('end', fail).off('close', fail).off('error', fail);
      }
      function fail() {
        cleanup();
        reject(unconfirmed());
      }
      function drain() {
        while (used < n && socket.readableLength) {
          const chunk = socket.read(Math.min(n - used, socket.readableLength));
          if (!Buffer.isBuffer(chunk) || !chunk.length) return fail();
          used += chunk.copy(bytes, used);
        }
        if (used === n) { cleanup(); resolve(bytes); return; }
        if (socket.destroyed || socket.readableEnded) return fail();
        // A final readable event with an empty buffer can announce a pending EOF.
        socket.read(0);
      }
      socket.on('readable', drain).once('end', fail).once('close', fail).once('error', fail);
      drain();
    });
  }
  try {
    const length = (await read(4)).readUInt32BE();
    check(length > 0 && length <= 256 * 1024);
    const raw = await read(length);
    const packet = JSON.parse(raw.toString('utf8'));
    // Require the compact ASCII representation emitted by control.LocalHost. Also rejects duplicate keys.
    check(raw.equals(Buffer.from(JSON.stringify(packet))) && packet.version === 1 && packet.op === op &&
      typeof packet.nonce === 'string' && /^[a-f0-9]{32}$/.test(packet.nonce));
    keys(packet, 'version op nonce request' + (op === 'review' ? ' task_b64' : ''));
    return {...packet, ack:hash(raw)};
  } finally { clearTimeout(timer); }
}

async function reply(socket, ack, result) {
  const body = Buffer.from(JSON.stringify({ack,result}));
  const size = Buffer.alloc(4);
  size.writeUInt32BE(body.length);
  // Node can emit 'error' after invoking the failed write callback. The dedicated
  // channel keeps a listener through close, even if the caller already caught it.
  await new Promise((resolve, reject) => {
    socket.write(Buffer.concat([size, body]), err => err ? reject(unconfirmed()) : resolve());
  });
}

function reserve(root, handle, grant) {
  // One stable, host-owned directory across invocations. Never clear uncertain reservations.
  const cwd = join(root, handle);
  mkdirSync(cwd, {mode:0o700});
  const fd = openSync(join(cwd, 'issued.json'), 'wx', 0o600);
  try { writeFileSync(fd, JSON.stringify(grant)); fsyncSync(fd); } finally { closeSync(fd); }
  for (const path of [cwd,root]) {
    const dir = openSync(path, 'r');
    try { fsyncSync(dir); } finally { closeSync(dir); }
  }
  const workspace = join(cwd, 'review');
  mkdirSync(workspace, {mode:0o700});
  return workspace;
}

function rememberRun(cwd, handle, run) {
  const path = join(cwd, '..');
  const fd = openSync(join(path, 'run.json'), 'wx', 0o600);
  try { writeFileSync(fd, JSON.stringify({handle,run})); fsyncSync(fd); } finally { closeSync(fd); }
  const dir = openSync(path, 'r');
  try { fsyncSync(dir); } finally { closeSync(dir); }
}

async function execute(Agent, cwd, model, text, seconds, ticket) {
  let run, agent, expired = false, timer;
  const unknown = {...ticket, status:'unverified'};
  async function job() {
    try {
      agent = await Agent.create({model:structuredClone(model), tools:[], mcpServers:{},
        local:{cwd, settingSources:[], loadParentRules:false, enableAgentRetries:false, autoReview:false}});
      if (expired) return unknown;
      run = await agent.send(text, {limits:{maxSteps:1}});
      try {
        check(typeof run.id === 'string' && id.test(run.id));
        unknown.run = run.id;
        rememberRun(cwd, ticket.handle, run.id);
      } catch {
        await run.cancel();
        return unknown;
      }
      if (expired) { await run.cancel(); return unknown; }
      const result = await run.wait();
      check(!expired && unknown.run === run.id && run.id === result.id);
      const reported = result.model;
      if (result.status !== 'finished' || result.error || typeof result.result !== 'string' || !result.result.trim() ||
          reported?.id !== model.id || reported.maxMode !== false ||
          !parametersMatch(reported.params, ticket.profile.options)) return {...unknown, run:run.id};
      return {...ticket, run:run.id, status:'finished', result:result.result};
    } finally { agent?.close(); }
  }
  const deadline = new Promise(resolve => {
    timer = setTimeout(() => {
      expired = true;
      if (run) Promise.resolve().then(() => run.cancel()).catch(() => {});
      resolve({...unknown});
    }, seconds * 1000);
  });
  try { return await Promise.race([job(), deadline]); }
  catch { return unknown; } // Do not relay raw SDK errors, which can contain private request data.
  finally { clearTimeout(timer); }
}

/** Supply an authenticated, dedicated Unix socket, the SDK's Agent, a current model catalog,
 * a stable private host directory and an independent grant. The owner enforces account and
 * cost limits, session exclusivity and process isolation. A transport acknowledgement isn't a verdict.
 */
export async function serveReview(socket, {Agent, catalog, grant:input, root}) {
  check(socket instanceof Socket && !socket.remoteAddress && !socket.connecting && socket.readable && socket.writable);
  const disconnected = () => socket.destroy();
  socket.on('error', disconnected);
  socket.once('close', () => socket.off('error', disconnected));
  const grant = structuredClone(input);
  keys(grant, 'session revision profile lens task_sha256 maxSeconds approved');
  const {session,revision,profile,lens,task_sha256,maxSeconds} = grant;
  check(grant.approved === true && [session,revision].every(v => typeof v === 'string' && id.test(v)) &&
    ['code','ui','ship'].includes(lens) && typeof task_sha256 === 'string' && /^[a-f0-9]{64}$/.test(task_sha256) &&
    Number.isInteger(maxSeconds) && maxSeconds >= 900 && maxSeconds <= 86400 && typeof Agent.create === 'function');
  const dir = lstatSync(root);
  check(realpathSync(root) === root && dir.isDirectory() && dir.uid === process.getuid() && (dir.mode & 0o077) === 0);
  const model = select(profile,catalog);
  const handle = 'review-' + hash(session);
  const binding = await receive(socket,'bind');
  check(equal(binding.request,{session,expected_revision:revision,replace_command:false,profile,max_mode:false}));
  const cwd = reserve(root,handle,grant);
  await reply(socket,binding.ack,{session,profile,max_mode:false,has_command:false});
  const start = await receive(socket,'review');
  const seconds = start.request.timeout_seconds;
  check(Number.isInteger(seconds) && seconds >= 900 && seconds <= maxSeconds && start.nonce !== binding.nonce);
  check(equal(start.request,{session,profile,lens,task_sha256,timeout_seconds:seconds,block_until_ms:0,max_mode:false}));
  const task = Buffer.from(start.task_b64,'base64');
  const text = task.toString('utf8');
  check(text.trim() && task.length <= 131072 && task.toString('base64') === start.task_b64 &&
    Buffer.from(text).equals(task) && hash(task) === task_sha256);
  await reply(socket,start.ack,handle);
  return execute(Agent,cwd,model,text,seconds,{handle,session,revision,profile,lens,task_sha256});
}
