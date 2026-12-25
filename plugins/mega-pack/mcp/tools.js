'use strict';
// The tools: their definitions, the checks on their arguments, and what each one does.

const path = require('node:path');
const { run, ToolError } = require('./run.js');

const PLUGIN = path.join(__dirname, '..');
const PACK = path.join(PLUGIN, 'runtime', 'pack.py');
// Same list as DOMAINS in runtime/pack.py; a test compares them.
const DOMAINS = ['build', 'review', 'testing', 'architecture', 'frontend', 'mobile', 'backend', 'data', 'infrastructure',
  'security', 'ai', 'agents', 'design', 'media', 'writing', 'research', 'product', 'business', 'finance', 'productivity',
  'automation', 'tools'];

// pack.py stays the only lookup code. Free text goes after `--`, so it can't be read as an option.
async function pack(args, signal) {
  const { code, stdout, stderr, truncated } = await run('python3', ['-IB', PACK, ...args], { cwd: PLUGIN, signal });
  if (truncated || !stdout) {
    throw new ToolError(`The lookup failed${stderr ? `: ${stderr.trim().split('\n').pop().slice(0, 300)}` : '.'}`);
  }
  return { content: [{ type: 'text', text: stdout }], ...(code === 0 ? {} : { isError: true }) };
}

const TOOLS = [
  {
    name: 'playbook_search',
    description: 'Find up to three bundled Mega Pack procedures for a topic. Returns ids for playbook_read.',
    properties: {
      topic: { type: 'string', minLength: 1, maxLength: 8192, description: 'Plain topic words, such as "flaky tests".' },
      domain: { type: 'string', enum: DOMAINS, description: 'Only search this guide\'s procedures.' },
    },
    required: ['topic'],
    handler: ({ topic, domain }, signal) => pack(['playbook', ...(domain ? ['--domain', domain] : []), '--', topic], signal),
  },
  {
    name: 'playbook_read',
    description: 'Read one bundled Mega Pack procedure by its exact id.',
    properties: {
      id: { type: 'string', minLength: 1, maxLength: 200, description: 'An id from playbook_search, such as "superpowers:systematic-debugging".' },
    },
    required: ['id'],
    handler: ({ id }, signal) => pack(['playbook', '--show', '--', id], signal),
  },
  {
    name: 'route',
    description: 'Rank up to three Mega Pack guides for a task. Returns guide suffixes, such as "build" for megapack-build.',
    properties: {
      objective: { type: 'string', minLength: 1, maxLength: 8192, description: 'The task in plain words.' },
      context: { type: 'string', minLength: 1, maxLength: 256, description: 'Short project hint, such as "ios". Nothing sensitive.' },
    },
    required: ['objective'],
    handler: ({ objective, context }, signal) => pack(['route', ...(context ? [`--context=${context}`] : []), '--', objective], signal),
  },
];

/** What is wrong with a value, or undefined. Covers only the schema keywords used above. */
function problem(name, value, schema) {
  if (schema.type === 'array') {
    if (!Array.isArray(value)) return `${name} must be a list.`;
    if (value.length < schema.minItems || value.length > schema.maxItems) return `${name} must have ${schema.minItems} to ${schema.maxItems} items.`;
    return value.map(item => problem(`each item in ${name}`, item, schema.items)).find(Boolean);
  }
  if (typeof value !== 'string') return `${name} must be text.`;
  if (schema.enum) return schema.enum.includes(value) ? undefined : `${name} must be one of: ${schema.enum.join(', ')}.`;
  if (value.length < schema.minLength || value.length > schema.maxLength) return `${name} must be ${schema.minLength} to ${schema.maxLength} characters.`;
  if (value.includes('\0')) return `${name} must not contain a null character.`;
  return undefined;
}

function checkArguments({ properties, required }, args) {
  if (typeof args !== 'object' || args === null || Array.isArray(args)) throw new ToolError('arguments must be an object.');
  const names = Object.keys(properties);
  for (const name of Object.keys(args)) {
    if (!names.includes(name)) throw new ToolError(`Unknown argument "${name.slice(0, 100)}". Use: ${names.join(', ')}.`);
  }
  for (const name of names) {
    if (!Object.hasOwn(args, name)) {
      if (required.includes(name)) throw new ToolError(`${name} is required.`);
      continue;
    }
    const message = problem(name, args[name], properties[name]);
    if (message) throw new ToolError(message);
  }
}

const find = name => TOOLS.find(tool => tool.name === name);

const listTools = () => TOOLS.map(({ name, description, properties, required }) => ({
  name,
  description,
  inputSchema: { type: 'object', properties, ...(required.length ? { required } : {}), additionalProperties: false },
  annotations: { readOnlyHint: true, openWorldHint: false },
}));

/** Check the arguments and run the tool. A ToolError means the caller can correct something. */
async function callTool(name, args, signal) {
  const tool = find(name);
  checkArguments(tool, args);
  return tool.handler(args, signal);
}

module.exports = { callTool, hasTool: name => find(name) !== undefined, listTools };
