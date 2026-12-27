#!/usr/bin/env node
// Extract one already authorized, local SSE capture. No network, provider or player.
import {closeSync, constants, fstatSync, lstatSync, openSync, readSync, writeFileSync} from 'node:fs';
import {extname} from 'node:path';
import {spawnSync} from 'node:child_process';
import {localFile, stage} from '../../local.mjs';

class InvalidCapture extends Error {}
function requireThat(ok, reason) {
  if (!ok) throw new InvalidCapture(reason);
}

function readCapture(name) {
  const file = localFile(name), before = lstatSync(file);
  requireThat(constants.O_NOFOLLOW && before.isFile() && before.nlink === 1 && before.size > 0 && before.size <= (32 << 20),
    'Expected one unlinked, nonempty capture of at most 32 MiB.');
  const fd = openSync(file, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
  try {
    // Read only the checked descriptor and cap the read even if the file grows.
    const unchanged = () => {
      const s = fstatSync(fd);
      requireThat(s.isFile() && s.nlink === 1 && s.dev === before.dev && s.ino === before.ino &&
        s.size === before.size && s.ctimeMs === before.ctimeMs, 'Capture changed during import.');
    };
    unchanged();
    const raw = Buffer.alloc(before.size);
    for (let offset = 0; offset < raw.length;) {
      const n = readSync(fd, raw, offset, raw.length - offset);
      requireThat(n, 'Incomplete capture.');
      offset += n;
    }
    unchanged();
    try { return new TextDecoder('utf-8', {fatal: true}).decode(raw); }
    catch { throw new InvalidCapture('Invalid UTF-8 capture.'); }
  } finally { closeSync(fd); }
}

function parseRecord(body) {
  // JSON.parse keeps only the last duplicate. Count source members outside strings
  // and compare with the parsed tree; this catches escaped key aliases too.
  let quoted = false, members = 0, depth = 0, separators = 0;
  for (let i = 0; i < body.length; i++) {
    const c = body[i];
    if (quoted && c === '\\') i++;
    else if (c === '"') quoted = !quoted;
    else if (!quoted) {
      if (c === ':') members++;
      if (c === '{' || c === '[') depth++;
      if (c === '}' || c === ']') depth--;
      if (c === ',') separators++;
      requireThat(depth <= 12 && separators <= 512, 'JSON record exceeds structural limits.');
    }
  }
  let row;
  try {
    row = JSON.parse(body, (_, value) => {
      if (value && typeof value === 'object' && !Array.isArray(value)) members -= Object.keys(value).length;
      return value;
    });
  } catch { throw new InvalidCapture('Invalid JSON record.'); }
  requireThat(!members, 'Duplicate JSON member.');
  return row;
}

function fields(obj, allowed) {
  return obj && typeof obj === 'object' && !Array.isArray(obj) && Object.keys(obj).every(k => allowed.includes(k));
}

function accounting(obj) {
  return obj && typeof obj === 'object' && !Array.isArray(obj) && Object.entries(obj).every(([key, value]) =>
    !['error','errors','choices','audio','data'].includes(key) &&
    (value == null || typeof value === 'boolean' || Number.isFinite(value) || accounting(value)));
}

function decode(text) {
  // Buffer.from alone silently discards junk, short groups and everything after padding.
  const data = Buffer.from(text, 'base64');
  requireThat(data.length && data.toString('base64') === text, 'Invalid or noncanonical base64.');
  return data;
}

function extract(text, separate, format) {
  const parts = [];
  let ended = false, stopped = false, pending = false, usage = false, responseId, audioId, model, provider;
  // One forward pass, no array of lines. CRLF is a single SSE line ending.
  for (let offset = 0; offset < text.length;) {
    const start = offset;
    while (offset < text.length && text[offset] !== '\r' && text[offset] !== '\n') offset++;
    requireThat(offset < text.length, 'Incomplete SSE line.');
    const line = text.slice(start, offset);
    if (text[offset++] === '\r' && text[offset] === '\n') offset++;
    if (!line) { pending = false; continue; }
    requireThat(!ended, 'Unexpected SSE content or data after [DONE].');
    if (line.startsWith(':')) continue;
    requireThat(!pending && line.startsWith('data:'), 'Expected one data line per SSE event, separated by blank lines.');
    pending = true;
    const body = line.slice(line.startsWith('data: ') ? 6 : 5);
    if (body === '[DONE]') { ended = true; continue; }
    const row = parseRecord(body);
    requireThat(fields(row, ['id','object','created','model','provider','system_fingerprint','service_tier','choices','usage']) &&
      (row.object === undefined || row.object === 'chat.completion.chunk') &&
      (row.created === undefined || Number.isSafeInteger(row.created)) &&
      [row.model,row.provider,row.system_fingerprint,row.service_tier].every(v => v == null || typeof v === 'string') &&
      Array.isArray(row.choices) && row.choices.length <= 1, 'Failed or ambiguous response.');
    model ??= row.model;
    provider ??= row.provider;
    requireThat((row.model == null || row.model === model) && (row.provider == null || row.provider === provider),
      'Mixed response sources.');
    if (row.id !== undefined) {
      responseId ??= row.id;
      requireThat(typeof row.id === 'string' && row.id.trim() && row.id === responseId, 'Mixed or invalid response IDs.');
    }
    if (row.usage != null) {
      requireThat(!usage && accounting(row.usage) && (stopped || row.choices[0]?.finish_reason === 'stop'),
        'Expected one usage record at or after stop.');
      usage = true;
    }
    if (!row.choices.length) {
      requireThat(row.usage != null, 'Missing usage record.');
      continue;
    }
    const [choice] = row.choices;
    requireThat(!stopped && fields(choice, ['index','delta','finish_reason','native_finish_reason','logprobs']) &&
      choice.logprobs == null && (choice.index === undefined || choice.index === 0), 'Expected a single ordered choice.');
    stopped = choice.finish_reason === 'stop';
    requireThat((choice.finish_reason == null || stopped) && (choice.native_finish_reason == null ||
      (stopped && ['STOP','stop'].includes(choice.native_finish_reason))), 'The response did not finish normally.');
    const {delta} = choice;
    requireThat(fields(delta, ['role','content','audio','refusal']) && delta.refusal == null &&
      (delta.role === undefined || delta.role === 'assistant') && (delta.content == null || delta.content === ''), 'Invalid response delta.');
    if (delta.audio === undefined) continue;
    const {audio} = delta;
    requireThat(fields(audio, ['id','data','transcript','expires_at','format']) &&
      (audio.transcript === undefined || typeof audio.transcript === 'string') &&
      (audio.expires_at === undefined || Number.isSafeInteger(audio.expires_at)), 'Invalid audio record.');
    requireThat(audio.format === undefined || audio.format === format, 'Conflicting audio format.');
    if (audio.id !== undefined) {
      audioId ??= audio.id;
      requireThat(typeof audio.id === 'string' && audio.id.trim() && audio.id === audioId, 'Mixed or invalid audio IDs.');
    }
    if (audio.data === undefined && (audio.id || typeof audio.transcript === 'string')) continue;
    requireThat(typeof audio.data === 'string' && audio.data.length && parts.length < 100000, 'Missing audio data or too many chunks.');
    parts.push(separate ? decode(audio.data) : audio.data);
  }
  requireThat(!pending && ended && stopped && parts.length, 'Incomplete or empty capture.');
  return {chunks: parts.length, bytes: separate ? Buffer.concat(parts) : decode(parts.join(''))};
}

function validate(bytes, format) {
  if (format === 'wav') {
    requireThat(bytes.length >= 44 && bytes.toString('latin1', 0, 4) === 'RIFF' && bytes.toString('latin1', 8, 12) === 'WAVE' &&
      bytes.readUInt32LE(4) === bytes.length - 8, 'Expected a complete RIFF/WAVE file with a known length.');
  } else {
    // Check Layer III frame boundaries too: decoders can conceal a truncated trailing frame.
    let offset = 0, frames = 0;
    if (bytes.toString('latin1', 0, 3) === 'ID3') {
      const size = bytes.subarray(6, 10);
      requireThat([2,3,4].includes(bytes[3]) && bytes[4] !== 255 && size.length === 4 && size.every(b => b < 128),
        'Invalid ID3 header.');
      offset = 10 + size.reduce((n,b) => n * 128 + b, 0);
    }
    while (offset + 4 <= bytes.length) {
      const header = bytes.readUInt32BE(offset);
      const version = (header >>> 19) & 3, rate = (header >>> 10) & 3, index = (header >>> 12) & 15;
      requireThat(header >>> 21 === 2047 && ((header >>> 17) & 3) === 1 && version !== 1 && rate < 3 && index > 0 && index < 15,
        'Expected MPEG Layer III frames with standard bit rates.');
      const kbps = (version === 3 ? [0,32,40,48,56,64,80,96,112,128,160,192,224,256,320] : [0,8,16,24,32,40,48,56,64,80,96,112,128,144,160])[index];
      const hz = [44100,48000,32000][rate] / (version === 3 ? 1 : version === 2 ? 2 : 4);
      offset += Math.floor((version === 3 ? 144000 : 72000) * kbps / hz) + ((header >>> 9) & 1);
      frames++;
    }
    requireThat(frames && offset === bytes.length, 'Incomplete MP3 frame or trailing data.');
  }
  // Force one demuxer and pipe-only input. Never probe as a playlist or follow media references.
  const check = spawnSync('ffmpeg', ['-nostdin', '-v', 'error', '-xerror', '-protocol_whitelist', 'pipe', '-f', format,
    '-i', 'pipe:0', '-map', '0:a:0', '-ac', '1', '-ar', '8000', '-f', 's16le', 'pipe:1'],
    {input: bytes, maxBuffer: 32 * 1024 * 1024, timeout: 30000, env: {PATH: process.env.PATH}});
  requireThat(!check.error && check.status === 0 && check.stdout.length >= 2 && !check.stderr.length,
    'Local ffmpeg could not decode the full audio within the validation limits.');
}

try {
  const [input, output, ...options] = process.argv.slice(2);
  requireThat(input && output && options.includes('--authorized') && new Set(options).size === options.length &&
    options.every(o => ['--authorized','--separate'].includes(o)),
    'Usage: node import-audio.mjs capture.sse new.mp3|new.wav --authorized [--separate]');
  // Leaf names only: no unchecked parent directory can redirect a read or publish.
  const leaf = name => /^[\p{L}\p{N}][\p{L}\p{N} ._-]*$/u.test(name);
  const format = extname(output).slice(1).toLowerCase();
  requireThat(leaf(input) && extname(input).toLowerCase() === '.sse' && leaf(output) && ['mp3','wav'].includes(format) &&
    !/(^|[ ._-])(env|secrets?|credentials?|passwords?|tokens?|keys?)[ ._-]/i.test(input),
    'Use a local capture.sse and a fresh .mp3 or .wav filename, without directories.');
  const batch = stage([output]);
  const {bytes, chunks} = extract(readCapture(input), options.includes('--separate'), format);
  validate(bytes, format);
  writeFileSync(batch.file(output), bytes, {flag:'wx', mode:0o600});
  batch.publish();
  console.log(`Verified ${format}: ${bytes.length} bytes from ${chunks} chunks.`);
} catch (error) {
  console.error(error instanceof InvalidCapture ? error.message : 'Cannot open a regular local capture or publish a fresh output.');
  process.exitCode = 1;
}
