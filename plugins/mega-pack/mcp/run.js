'use strict';
// The only file in this server that starts a program: python3 or git, with no shell.

const { spawn } = require('node:child_process');
const path = require('node:path');

const PROGRAMS = ['python3', 'git'];
const TIMEOUT_MS = 10_000;
const MAX_OUTPUT = 4 * 1024 * 1024;
const MAX_RUNNING = 4;

/** A failure whose message is safe and useful to show to the caller. */
class ToolError extends Error {}

const running = new Set();
const waiting = [];
let active = 0;

function takeSlot() {
  if (active < MAX_RUNNING) {
    active += 1;
    return Promise.resolve();
  }
  return new Promise(resolve => waiting.push(resolve));
}

function freeSlot() {
  const next = waiting.shift();
  if (next) next();
  else active -= 1;
}

// Settings given in the environment beat every config file. Unlike `-c`, they also work for a name with "=" in it.
function gitSettings(settings) {
  const env = { GIT_NO_LAZY_FETCH: '1', GIT_OPTIONAL_LOCKS: '0', GIT_CONFIG_COUNT: String(settings.length) };
  settings.forEach(([key, value], index) => {
    env[`GIT_CONFIG_KEY_${index}`] = key;
    env[`GIT_CONFIG_VALUE_${index}`] = value;
  });
  return env;
}

// Built from nothing, so no token in our own environment reaches a child program.
function childEnv(program, settings) {
  // A relative PATH entry would let the folder being reviewed supply its own git.
  const dirs = (process.env.PATH || '').split(path.delimiter).filter(dir => path.isAbsolute(dir));
  const env = { PATH: dirs.join(path.delimiter) || '/usr/bin:/bin', LC_ALL: 'C.UTF-8' };
  if (process.env.HOME) env.HOME = process.env.HOME;
  if (program === 'git') Object.assign(env, gitSettings([['core.fsmonitor', 'false'], ...settings]));
  return env;
}

function start(program, args, { cwd, settings = [], signal }) {
  return new Promise((resolve, reject) => {
    const child = spawn(program, args, { cwd, env: childEnv(program, settings), stdio: ['ignore', 'pipe', 'pipe'], shell: false });
    const chunks = { stdout: [], stderr: [] };
    let size = 0;
    let settled = false;

    const finish = (settle, value) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      signal?.removeEventListener('abort', cancel);
      running.delete(child);
      child.kill('SIGKILL');
      child.stdout?.destroy();
      child.stderr?.destroy();
      settle(value);
    };
    const result = (code, truncated) => ({
      code,
      truncated,
      stdout: Buffer.concat(chunks.stdout).toString('utf8'),
      stderr: Buffer.concat(chunks.stderr).toString('utf8'),
    });
    const cancel = () => finish(reject, new ToolError('Cancelled.'));
    const timer = setTimeout(() => finish(reject, new ToolError(`${program} took longer than ${TIMEOUT_MS / 1000} seconds and was stopped.`)), TIMEOUT_MS);

    running.add(child);
    signal?.addEventListener('abort', cancel);
    for (const name of ['stdout', 'stderr']) {
      child[name]?.on('data', chunk => {
        if (settled) return;
        const room = MAX_OUTPUT - size;
        chunks[name].push(chunk.subarray(0, room));
        size += chunk.length;
        if (size > MAX_OUTPUT) finish(resolve, result(null, true));
      });
    }
    child.on('error', error => finish(reject, new ToolError(
      error.code === 'ENOENT' ? `${program} was not found on PATH.` : `${program} could not start (${error.code || 'unknown error'}).`)));
    child.on('close', code => finish(resolve, result(code, false)));
  });
}

/**
 * Run python3 or git and collect its output.
 * Resolves to { code, stdout, stderr, truncated }. A non-zero exit is not an error here.
 * `settings` are extra Git config pairs, and `signal` cancels the run.
 */
async function run(program, args, options = {}) {
  if (!PROGRAMS.includes(program)) throw new Error(`refusing to start ${program}`);
  await takeSlot();
  try {
    if (options.signal?.aborted) throw new ToolError('Cancelled.');
    return await start(program, args, options);
  } catch (error) {
    // spawn throws, rather than emitting, when the arguments or environment are too big.
    if (error instanceof ToolError || !error.code) throw error;
    throw new ToolError(`${program} could not start (${error.code}).`);
  } finally {
    freeSlot();
  }
}

/** Stop every program still running, for use just before the server exits. */
function stopAll() {
  for (const child of running) child.kill('SIGKILL');
}

module.exports = { run, stopAll, ToolError };
