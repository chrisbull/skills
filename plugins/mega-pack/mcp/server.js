#!/usr/bin/env node
'use strict';
// Mega Pack's MCP server: newline-delimited JSON-RPC over stdio, with no packages.
// Speaks the current protocol (a version in every request) and the older `initialize` handshake.

const { version } = require('../.claude-plugin/plugin.json');
const { stopAll, ToolError } = require('./run.js');
const { callTool, hasTool, listTools } = require('./tools.js');

const CURRENT = '2026-07-28';
// 2025-03-26 is left out because it requires batches, which every later version removed.
const OLDER = ['2025-11-25', '2025-06-18', '2024-11-05'];
const MAX_LINE = 1024 * 1024;
const CACHE = { ttlMs: 60 * 60 * 1000, cacheScope: 'public' };
const META = 'io.modelcontextprotocol/';
const SERVER = { name: 'mega-pack', version };
const CAPABILITIES = { tools: {} };
const INSTRUCTIONS = 'Read-only Mega Pack helpers. playbook_search then playbook_read finds a bundled procedure, '
  + 'route picks the guides for a task, and review_diff reads the changes on a branch without a shell.';

const PARSE_ERROR = -32700;
const INVALID_REQUEST = -32600;
const METHOD_NOT_FOUND = -32601;
const INVALID_PARAMS = -32602;
const INTERNAL_ERROR = -32603;
const UNSUPPORTED_VERSION = -32022;

class ProtocolError extends Error {
  constructor(code, message, data) {
    super(message);
    this.code = code;
    this.data = data;
  }
}

const isObject = value => typeof value === 'object' && value !== null && !Array.isArray(value);
const isId = value => typeof value === 'string' || Number.isInteger(value);

const inFlight = new Map();
let shookHands = false;

function send(message) {
  process.stdout.write(`${JSON.stringify({ jsonrpc: '2.0', ...message })}\n`);
}

function sendError(id, error) {
  const { code, message, data } = error;
  // With no readable id the field is left out: MCP does not allow null.
  send({ ...(isId(id) ? { id } : {}), error: { code, message, ...(data ? { data } : {}) } });
}

/** True for a request in the current protocol, false for one after an older handshake. */
function isCurrent(method, params) {
  const meta = isObject(params._meta) ? params._meta : {};
  const requested = meta[`${META}protocolVersion`];
  if (requested === undefined) {
    if (shookHands || method === 'ping') return false;
    throw new ProtocolError(INVALID_PARAMS, `Missing ${META}protocolVersion in _meta. Older clients must send initialize first.`);
  }
  if (requested !== CURRENT) {
    throw new ProtocolError(UNSUPPORTED_VERSION, 'Unsupported protocol version', { supported: [CURRENT], requested });
  }
  if (!isObject(meta[`${META}clientCapabilities`])) {
    throw new ProtocolError(INVALID_PARAMS, `Missing ${META}clientCapabilities in _meta.`);
  }
  return true;
}

function initialize(params) {
  if (typeof params.protocolVersion !== 'string') throw new ProtocolError(INVALID_PARAMS, 'Missing protocolVersion.');
  shookHands = true;
  return {
    protocolVersion: OLDER.includes(params.protocolVersion) ? params.protocolVersion : OLDER[0],
    capabilities: CAPABILITIES,
    serverInfo: SERVER,
    instructions: INSTRUCTIONS,
  };
}

async function call(params, signal) {
  if (typeof params.name !== 'string') throw new ProtocolError(INVALID_PARAMS, 'Missing tool name.');
  if (!hasTool(params.name)) throw new ProtocolError(INVALID_PARAMS, `Unknown tool: ${params.name.slice(0, 100)}`);
  try {
    return await callTool(params.name, params.arguments === undefined ? {} : params.arguments, signal);
  } catch (error) {
    if (!(error instanceof ToolError)) throw error;
    return { content: [{ type: 'text', text: error.message }], isError: true };
  }
}

async function answer(method, params, signal) {
  if (method === 'initialize') return initialize(params);
  const current = isCurrent(method, params);
  let result;
  if (method === 'server/discover' && current) {
    result = { supportedVersions: [CURRENT], capabilities: CAPABILITIES, instructions: INSTRUCTIONS, ...CACHE };
  } else if (method === 'ping' && !current) {
    result = {};
  } else if (method === 'tools/list') {
    if (params.cursor !== undefined) throw new ProtocolError(INVALID_PARAMS, 'Invalid cursor: the list has one page.');
    result = { tools: listTools(), ...(current ? CACHE : {}) };
  } else if (method === 'tools/call') {
    result = await call(params, signal);
  } else {
    throw new ProtocolError(METHOD_NOT_FOUND, `Method not found: ${method.slice(0, 100)}`);
  }
  return current ? { resultType: 'complete', ...result, _meta: { [`${META}serverInfo`]: SERVER } } : result;
}

async function handleRequest({ id, method, params = {} }) {
  const controller = new AbortController();
  inFlight.set(id, controller);
  try {
    if (!isObject(params)) throw new ProtocolError(INVALID_PARAMS, 'params must be an object.');
    const result = await answer(method, params, controller.signal);
    if (!controller.signal.aborted) send({ id, result });
  } catch (error) {
    if (controller.signal.aborted) return;
    if (error instanceof ProtocolError) return sendError(id, error);
    console.error(error);
    sendError(id, new ProtocolError(INTERNAL_ERROR, 'Internal error'));
  } finally {
    if (inFlight.get(id) === controller) inFlight.delete(id);
  }
}

function handleLine(line) {
  if (!line.trim()) return;
  let message;
  try {
    message = JSON.parse(line);
  } catch {
    return sendError(undefined, new ProtocolError(PARSE_ERROR, 'Parse error'));
  }
  // A response from the client: this server never asks for one.
  if (isObject(message) && message.method === undefined && ('result' in message || 'error' in message)) return;
  const valid = isObject(message) && message.jsonrpc === '2.0' && typeof message.method === 'string';
  if (!valid || ('id' in message && !isId(message.id))) {
    return sendError(message?.id, new ProtocolError(INVALID_REQUEST, 'Invalid request'));
  }
  if ('id' in message) {
    handleRequest(message);
  } else if (message.method === 'notifications/cancelled') {
    inFlight.get(message.params?.requestId)?.abort();
  }
}

/** Split stdin into lines, dropping any line over the limit without keeping it in memory. */
function lineReader(onLine, onOversized) {
  let parts = [];
  let size = 0;
  const add = chunk => {
    size += chunk.length;
    if (size > MAX_LINE) parts = [];
    else parts.push(chunk);
  };
  return chunk => {
    let from = 0;
    for (let end = chunk.indexOf(10); end !== -1; end = chunk.indexOf(10, from)) {
      add(chunk.subarray(from, end));
      if (size > MAX_LINE) onOversized();
      else onLine(Buffer.concat(parts).toString('utf8'));
      parts = [];
      size = 0;
      from = end + 1;
    }
    add(chunk.subarray(from));
  };
}

function shutdown() {
  stopAll();
  process.exit(0);
}

process.stdin.on('data', lineReader(handleLine, () => {
  sendError(undefined, new ProtocolError(INVALID_REQUEST, 'Message is over 1 MB'));
}));
process.stdin.on('end', shutdown);
process.stdin.on('error', shutdown);
process.stdout.on('error', shutdown);
process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);
