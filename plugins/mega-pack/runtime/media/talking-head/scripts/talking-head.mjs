#!/usr/bin/env node
// Changed from iart-ai/talking-head-skills@eac1f6b (MIT)
import { parseArgs } from 'node:util';
import { resolve } from 'node:path';
import { cloneVoice, generate, recover } from './pipeline.mjs';
import { providers, requireKeys } from './providers.mjs';

const help = `Talking Head Skills — fal H3 + ElevenLabs

prepare-person --consent --video inputs/me.mov --out inputs/person
               [--frame-times 2,8,14] [--audio-start 0] [--audio-duration 60]
clone-voice --name NAME --sample voice.wav --out voice.json --consent
generate --plan plan.json --out runs/intro [--dry-run]
         [--max-video-seconds 30] [--wait-seconds 1200]
         [--retry-tts SCENE | --retry-transcription SCENE]
render --manifest runs/intro/film.json [--artwork visuals.mjs] [--out film.mp4]
recover --out runs/intro --scene intro --request-id ID

For paid clone-voice or non-dry generate, also pass --allow-paid after authorisation.
For render, inspect the artwork module first and then pass --trust-artwork.
Node 22+, ffmpeg/ffprobe. Set FAL_KEY and ELEVENLABS_API_KEY.
For prepare-person, --consent confirms permission to extract the speaker's image
and voice for local review only. No keys, uploads or charges. Use a reviewed SDR
MOV/MP4 with audio and a fresh folder under the working directory (parent must
exist). Needs ffmpeg and ffprobe with fd: support. Discard blinking or blurred
frames and listen to voice.wav; nothing is automatically approved.
Run the SAME generate command to resume. A timeout never resubmits H3.
Only generate accepts --dry-run; it validates local inputs without uploads or paid requests.
--max-video-seconds caps H3 output seconds, not dollar spend or TTS.
Clone your own voice or one you have permission to use; --consent records that.
Keys and input media are sent only to the relevant provider. Do not commit run folders.
`;
try {
  const { values: v, positionals, tokens } = parseArgs({ tokens: true, options: {
    'allow-paid': { type: 'boolean' }, 'trust-artwork': { type: 'boolean' },
    help: { type: 'boolean' }, consent: { type: 'boolean' }, 'dry-run': { type: 'boolean' },
    name: { type: 'string' }, sample: { type: 'string' }, out: { type: 'string' }, plan: { type: 'string' },
    video: { type: 'string' }, 'frame-times': { type: 'string' }, 'audio-start': { type: 'string' }, 'audio-duration': { type: 'string' },
    manifest: { type: 'string' }, artwork: { type: 'string' }, scene: { type: 'string' }, 'request-id': { type: 'string' },
    'max-video-seconds': { type: 'string', default: '30' }, 'wait-seconds': { type: 'string', default: '1200' },
    'retry-tts': { type: 'string' }, 'retry-transcription': { type: 'string' },
  }, allowPositionals: true });
  const command = positionals[0];
  const retries = tokens.filter(token => token.kind === 'option' && ['retry-tts', 'retry-transcription'].includes(token.name));
  if (v.help || !command) console.log(help);
  else if (positionals.length !== 1) throw new Error('Supply exactly one command.');
  else if (retries.length && (retries.length !== 1 || command !== 'generate' || v['dry-run'])) {
    throw new Error('Use one retry flag only with a non-dry generate command.');
  }
  else if (v['dry-run'] && command !== 'generate') throw new Error('Only generate supports --dry-run.');
  else if ((command === 'clone-voice' || (command === 'generate' && !v['dry-run'])) && !v['allow-paid']) {
    throw new Error('Authorised uploads and provider charges require --allow-paid. For a local check use generate --dry-run.');
  } else if (command === 'prepare-person') {
    const allowed = new Set(['video', 'out', 'consent', 'frame-times', 'audio-start', 'audio-duration']);
    for (const token of tokens) {
      if (token.kind === 'option' && !allowed.delete(token.name)) {
        throw new Error(`Unexpected or repeated --${token.name}; prepare-person is local only.`);
      }
    }
    const { preparePerson } = await import('./prepare-person.mjs');
    const seconds = text => /^(?:\d+\.?\d*|\.\d+)$/.test(text.trim()) ? Number(text) : NaN;
    const result = await preparePerson({
      consent: v.consent, video: v.video, out: v.out,
      frameTimes: v['frame-times']?.split(',').map(seconds),
      audioStart: v['audio-start'] === undefined ? undefined : seconds(v['audio-start']),
      audioDuration: v['audio-duration'] === undefined ? undefined : seconds(v['audio-duration']),
    });
    console.log(JSON.stringify(result, null, 2));
  } else if (command === 'clone-voice') {
    if (!process.env.ELEVENLABS_API_KEY) throw new Error('Set ELEVENLABS_API_KEY.');
    const result = await cloneVoice({ name: v.name, sample: v.sample, out: v.out, consent: v.consent }, providers());
    console.log(`Voice ID: ${result.voice_id}${result.requires_verification ? '\nComplete voice verification in ElevenLabs before generating.' : ''}`);
  } else if (command === 'generate') {
    if (!v.plan || !v.out) throw new Error('Supply --plan and --out.');
    if (!v['dry-run']) requireKeys();
    const result = await generate({ planFile: resolve(v.plan), out: resolve(v.out), dryRun: v['dry-run'], maxVideoSeconds: Number(v['max-video-seconds']), waitSeconds: Number(v['wait-seconds']), retryTts: v['retry-tts'], retryTranscription: v['retry-transcription'] }, providers());
    console.log(v['dry-run'] ? JSON.stringify(result, null, 2) : `Generated ${result.scenes.length} scenes. Review ${resolve(v.out, 'verification.json')}, edit visuals.mjs, then run render.`);
  } else if (command === 'render') {
    if (!v['trust-artwork']) throw new Error('Render executes local JS. Inspect the artwork before passing --trust-artwork.');
    if (!v.manifest) throw new Error('Supply --manifest.');
    const { renderFilm } = await import('./render.mjs');
    console.log(JSON.stringify(await renderFilm({ manifestFile: v.manifest, artwork: v.artwork, out: v.out }), null, 2));
  } else if (command === 'recover') {
    if (!v.out || !v.scene) throw new Error('Supply --out and --scene.');
    await recover({ out: v.out, scene: v.scene, requestId: v['request-id'] }); console.log('Request adopted. Resume the original generate command.');
  } else throw new Error(`Unknown command: ${command}`);
} catch (e) { console.error(e.message); process.exitCode = 1; }
