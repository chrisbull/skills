#!/usr/bin/env node
// Extract one already authorized, local SSE capture. No network, provider or player.
import {readFileSync, statSync, writeFileSync} from 'node:fs';
import {extname} from 'node:path';
import {spawnSync} from 'node:child_process';
import {localFile, stage} from '../../local.mjs';

function requireThat(ok, reason) {
  if (!ok) throw new Error(reason);
}

function decode(text) {
  // Buffer.from alone silently discards junk, short groups and everything after padding.
  const data = Buffer.from(text, 'base64');
  requireThat(data.length && data.toString('base64') === text, 'Invalid or noncanonical base64.');
  return data;
}

function extract(text, separate) {
  const parts = [];
  let ended = false, stopped = false, responseId, audioId;
  for (const line of text.split(/\r\n?|\n/)) {
    if (!line.trim() || line.startsWith(':')) continue;
    requireThat(!ended && line.startsWith('data:'), 'Expected one SSE data record per line and nothing after [DONE].');
    const body = line.slice(5).trim();
    if (body === '[DONE]') { ended = true; continue; }
    let row;
    try { row = JSON.parse(body); } catch { throw Error('Invalid JSON record.'); }
    requireThat(row && !row.error && Array.isArray(row.choices) && row.choices.length <= 1, 'Failed or ambiguous response.');
    if (row.id != null) {
      responseId ??= row.id;
      requireThat(typeof row.id === 'string' && row.id === responseId, 'Mixed response IDs.');
    }
    if (!row.choices.length) continue; // accounting metadata, not audio
    const [choice] = row.choices;
    requireThat(!stopped && choice && !choice.error && (choice.index === undefined || choice.index === 0), 'Expected a single ordered choice.');
    requireThat(choice.finish_reason == null || choice.finish_reason === 'stop', 'The response did not finish normally.');
    stopped = choice.finish_reason === 'stop';
    const {delta} = choice;
    requireThat(delta && typeof delta === 'object' && !Array.isArray(delta) && !delta.error && !delta.refusal, 'Invalid response delta.');
    if (delta.audio === undefined) continue;
    const {audio} = delta;
    requireThat(audio && typeof audio === 'object' && !Array.isArray(audio) && !audio.error, 'Invalid audio record.');
    if (audio.id != null) {
      audioId ??= audio.id;
      requireThat(typeof audio.id === 'string' && audio.id === audioId, 'Mixed audio IDs.');
    }
    if (audio.data === undefined && (audio.id || typeof audio.transcript === 'string')) continue;
    requireThat(typeof audio.data === 'string' && audio.data.length && parts.length < 100000, 'Missing audio data or too many chunks.');
    parts.push(separate ? decode(audio.data) : audio.data);
  }
  requireThat(ended && stopped && parts.length, 'Incomplete or empty capture.');
  return separate ? Buffer.concat(parts) : decode(parts.join(''));
}

function validate(bytes, format) {
  if (format === 'wav') {
    requireThat(bytes.length >= 44 && bytes.toString('ascii', 0, 4) === 'RIFF' && bytes.toString('ascii', 8, 12) === 'WAVE' &&
      bytes.readUInt32LE(4) === bytes.length - 8, 'Expected a complete RIFF/WAVE file with a known length.');
  } else {
    // Check Layer III frame boundaries too: decoders can conceal a truncated trailing frame.
    let offset = 0, frames = 0;
    if (bytes.toString('ascii', 0, 3) === 'ID3') {
      const size = bytes.subarray(6, 10);
      requireThat(size.length === 4 && size.every(b => b < 128), 'Invalid ID3 header.');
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
  requireThat(input && output && options.includes('--authorized') && options.every(o => ['--authorized','--separate'].includes(o)),
    'Usage: node import-audio.mjs capture.sse new.mp3|new.wav --authorized [--separate]');
  const file = localFile(input), format = extname(output).slice(1).toLowerCase();
  requireThat(['mp3','wav'].includes(format) && statSync(file).size <= 32 * 1024 * 1024, 'Expected MP3 or WAV output and a capture of at most 32 MiB.');
  const batch = stage([output]);
  const bytes = extract(readFileSync(file, 'utf8'), options.includes('--separate'));
  validate(bytes, format);
  writeFileSync(batch.file(output), bytes, {flag:'wx', mode:0o600});
  batch.publish();
  console.log(`Verified ${format}: ${bytes.length} bytes.`);
} catch (error) {
  console.error(error.code ? 'Could not access fresh local paths or run the decoder.' : error.message);
  process.exitCode = 1;
}
