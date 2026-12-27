// Changed from iart-ai/talking-head-skills@eac1f6b (MIT)
import { writeFile, readFile, mkdir, open, unlink, copyFile, access, readdir, lstat } from 'node:fs/promises';
import { checkWords, localFile } from '../../local.mjs';
import { constants } from 'node:fs';
import { resolve, dirname, basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { ENDPOINT, TTS_MODEL, loadPlan, optionalJSON, saveJSON, probe, shotDuration, spokenPrompt, alignmentWords, speechComparison, vtt, hash } from './core.mjs';

export async function withLock(path, work) {
  await mkdir(dirname(path), { recursive: true });
  if (!(await lstat(dirname(path))).isDirectory()) throw new Error('Refusing a linked output directory.');
  let lock;
  try { lock = await open(path, 'wx', 0o600); }
  catch (e) {
    if (e.code !== 'EEXIST') throw e;
    throw new Error(`Another run owns ${path}. If its process has stopped, remove only this lock file and resume.`);
  }
  try { await lock.writeFile(`${process.pid}\n`); return await work(); }
  finally { await lock.close(); await unlink(path); }
}
const exists = async path => { try { await access(path); return true; } catch { return false; } };
const requestIdValid = id => typeof id === 'string' && /^[a-zA-Z0-9_-]{1,150}$/.test(id);
const pendingMessage = phase => `${phase} was started but its response was not saved. Check the provider dashboard before retrying; it may already have been billed.`;

// Probe the upload buffer, not a path that can change between inspection and use.
function probeSample(bytes) {
  const { streams } = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-protocol_whitelist', 'pipe',
    '-show_entries', 'stream=codec_type', '-of', 'json', '-i', 'pipe:0'], {input: bytes}));
  return {audio: streams.some(s => s.codec_type === 'audio'), video: streams.some(s => s.codec_type === 'video')};
}

export async function cloneVoice({ name, sample, out, consent }, api, runtime = {}) {
  if (consent !== true) throw new Error('Voice cloning requires --consent: use your own voice or one you have permission to clone.');
  if (!name?.trim() || !sample || !out) throw new Error('Supply --name, --sample and --out.');
  sample = localFile(sample);
  if ((await lstat(sample)).size > 32 * 1024 * 1024) throw new Error('Use a short audio-only sample under 32 MiB.');
  const bytes = await readFile(sample);
  const media = (runtime.probe || probeSample)(bytes);
  if (media.video) throw new Error('Use an audio-only sample, not a video. Extract the audio locally first.');
  if (!media.audio) throw new Error('The voice sample has no audio track.');
  const fingerprint = hash(JSON.stringify({ name, sample: hash(bytes) }));
  return withLock(`${out}.lock`, async () => {
    const previous = await optionalJSON(out);
    if (previous) {
      if (previous.fingerprint !== fingerprint) throw new Error('This output belongs to a different clone. Use another --out path.');
      if (previous.voice_id) return previous;
      throw new Error(`${pendingMessage('Cloning')} Find the voice in ElevenLabs and use its voice_id in your plan.`);
    }
    const state = { name, fingerprint, status: 'submitting', consent: true };
    await saveJSON(out, state);
    const result = await api.clone(name, sample, bytes);
    if (!result.voice_id) throw new Error('Clone response has no voice_id. Check ElevenLabs before retrying.');
    Object.assign(state, { status: 'created', voice_id: result.voice_id, requires_verification: !!result.requires_verification });
    await saveJSON(out, state, {replace: true});
    return state;
  });
}

async function verifiedBytes(path, digest) {
  if (!digest || (await lstat(path)).nlink !== 1) throw new Error('Unowned or aliased media.');
  const bytes = await readFile(localFile(path));
  if (hash(bytes) !== digest) throw new Error(`Saved media changed: ${basename(path)}`);
  return bytes;
}

// Even a valid file digest does not authorize resubmission. If a stage was lost,
// require reconciliation of this run before doing paid work for ANY scene.
function checkProgress({id, kind}, job, files) {
  const has = suffix => Object.hasOwn(files, `${id}.${suffix}`);
  const require = ok => {
    if (!ok) throw new Error(`${id}: inconsistent saved stage. Check provider history before retrying.`);
  };
  for (const [key, response] of [['tts', 'tts.json'], ['transcription', 'transcript.json']]) {
    if (!Object.hasOwn(job, key)) require(!has(response));
    else {
      const status = job[key]?.status;
      require(['submitting', 'saved', 'done'].includes(status));
      require(status === 'submitting' || has(response));
    }
  }
  if (has('mp3')) require(has('tts.json') && ['saved', 'done'].includes(job.tts?.status));
  if (job.tts?.status === 'done') require(has('mp3'));
  if (has('reference.mp3') || job.audioUrl || has('request.json') || Object.hasOwn(job, 'fal')) {
    require(kind === 'talking' && job.tts?.status === 'done');
  }
  if (Object.hasOwn(job, 'fal')) {
    require(has('request.json') && ['submitting', 'queued', 'completed'].includes(job.fal?.status));
    if (job.fal.status !== 'submitting') require(requestIdValid(job.fal.request_id));
    require((job.fal.status === 'completed') === Boolean(job.fal.result?.video?.url));
  } else require(!has('request.json'));
  if (has('mp4')) require(job.fal?.status === 'completed');
  if (job.transcription || job.mediaDuration) require(has('mp4'));
}

export async function generate({ planFile, out, maxVideoSeconds = 30, waitSeconds = 1200, retryTts, retryTranscription, dryRun = false }, api, runtime = {}) {
  const { plan, images, fingerprint } = await loadPlan(planFile);
  if (!Number.isFinite(maxVideoSeconds) || !Number.isFinite(waitSeconds) || !(maxVideoSeconds >= 5) || !(waitSeconds >= 0)) throw new Error('Invalid time limit.');
  if (retryTts !== undefined && retryTranscription !== undefined) throw new Error('Retry only one operation at a time.');
  const retry = retryTts !== undefined ? retryTts : retryTranscription;
  if (retry !== undefined && (dryRun || !plan.scenes.some(s => s.id === retry))) throw new Error('A retry requires a known scene and a non-dry run.');
  if (dryRun) return { scenes: plan.scenes.map(s => ({ id: s.id, kind: s.kind, text: s.text })), images: images.length, endpoint: ENDPOINT, tts_model: TTS_MODEL, maxVideoSeconds, paidRequests: 0 };
  const measure = runtime.probe || probe;
  const sleep = runtime.sleep || (ms => new Promise(r => setTimeout(r, ms)));
  const log = runtime.log || console.log;
  out = resolve(out);
  return withLock(resolve(out, '.lock'), async () => {
    const stateFile = resolve(out, 'state.json');
    const previous = await optionalJSON(stateFile);
    const entries = await readdir(out);
    if (!previous && entries.some(n => n !== '.lock')) throw new Error('Use an empty output folder. Unowned files must never be uploaded.');
    const state = previous || { version: 2, fingerprint, plan, images: [], scenes: {}, files: {} };
    const record = value => value && typeof value === 'object' && !Array.isArray(value);
    if (state.version !== 2 || !record(state.files) || !record(state.scenes) || !Array.isArray(state.images) || state.fingerprint !== fingerprint) {
      throw new Error('Plan, image contents or saved format changed. Do not resubmit; inspect the existing run first.');
    }
    state.scenes = Object.assign(Object.create(null), state.scenes);
    state.files = Object.assign(Object.create(null), state.files);
    for (const scene of plan.scenes) {
      const {id} = scene;
      if (!previous) state.scenes[id] = {};
      if (!Object.hasOwn(state.scenes, id) || !record(state.scenes[id])) throw new Error('Corrupt scene map. Check provider history before retrying.');
      checkProgress(scene, state.scenes[id], state.files);
    }
    if (retry !== undefined) {
      const stage = retryTts !== undefined ? 'tts' : 'transcription';
      const response = `${retry}.${stage === 'tts' ? 'tts' : 'transcript'}.json`;
      // The response may already be on disk even if the next status write was interrupted.
      if (state.scenes[retry][stage]?.status !== 'submitting' || Object.hasOwn(state.files, response) || entries.includes(response)) {
        throw new Error('A retry requires one pending operation with no saved response. Check the original run and resume without retry flags.');
      }
    }
    const verified = (path, digest = state.files[basename(path)]) => verifiedBytes(path, digest);
    // Never infer ownership from a filename. Check the complete run before further requests.
    const names = ['film.json', 'speech.vtt', 'verification.json'];
    for (const scene of plan.scenes) for (const suffix of ['mp3', 'mp4', 'reference.mp3', 'tts.json', 'transcript.json', 'request.json']) names.push(`${scene.id}.${suffix}`);
    for (const name of names) {
      if (Object.hasOwn(state.files, name)) await verified(resolve(out, name));
      else if (entries.includes(name)) throw new Error(`Unowned existing file: ${name}`);
    }
    if (previous && (await lstat(stateFile)).nlink !== 1) throw new Error('Refusing an aliased state file.');
    let saved = !!previous;
    const save = async () => { await saveJSON(stateFile, state, {replace: saved}); saved = true; };
    const store = async (path, data) => {
      const name = basename(path), bytes = Buffer.isBuffer(data) ? data : Buffer.from(data);
      if (Object.hasOwn(state.files, name)) {
        await verified(path);
        if (state.files[name] !== hash(bytes)) throw new Error(`Refusing to overwrite ${name}`);
        return;
      }
      await writeFile(path, bytes, {flag: 'wx', mode: 0o600});
      state.files[name] = hash(bytes); await save();
    };
    const storeJSON = (path, value) => store(path, JSON.stringify(value, null, 2) + '\n');
    await save();
    // Finish all speech first: actual lengths, not estimated word counts, decide whether H3 can fit.
    for (const scene of plan.scenes) {
      const job = state.scenes[scene.id];
      const audioPath = resolve(out, `${scene.id}.mp3`);
      if (job.tts?.status === 'submitting' && state.files[`${scene.id}.tts.json`]) { job.tts = { status: 'saved' }; await save(); }
      // Never clear a pending marker between authorizing a retry and recording the next attempt.
      if (job.tts?.status === 'submitting' && retryTts !== scene.id) throw new Error(`${scene.id}: ${pendingMessage('TTS')} Use --retry-tts ${scene.id} only after checking.`);
      if (!job.tts || job.tts.status === 'submitting') {
        log(`${scene.id}: synthesizing speech`);
        job.tts = { status: 'submitting' }; await save();
        const response = await api.tts(plan.voice_id, scene.text);
        // Save the response immediately so a later disk/probe failure cannot repeat paid TTS.
        await storeJSON(resolve(out, `${scene.id}.tts.json`), response);
        job.tts = { status: 'saved' }; await save();
      }
      if (job.tts.status === 'saved') {
        const response = await optionalJSON(resolve(out, `${scene.id}.tts.json`));
        const bytes = Buffer.from(response?.audio_base64 || '', 'base64');
        if (bytes.length < 100) throw new Error(`${scene.id}: unusable TTS audio; response retained.`);
        await store(audioPath, bytes);
        const media = measure(audioPath);
        if (!media.audio) throw new Error(`${scene.id}: TTS output contains no audio.`);
        job.tts = { status: 'done', duration: media.duration, words: alignmentWords(response.normalized_alignment || response.alignment, media.duration) }; await save();
      }
      if (!await exists(audioPath)) throw new Error(`${scene.id}: saved audio is missing. Restore it; do not regenerate the whole run.`);
      if (scene.kind === 'talking') job.duration = shotDuration(job.tts.duration);
    }
    const seconds = plan.scenes.filter(s => s.kind === 'talking').reduce((sum, s) => sum + state.scenes[s.id].duration, 0);
    if (seconds > maxVideoSeconds) throw new Error(`Plan needs ${seconds}s of H3, exceeding --max-video-seconds ${maxVideoSeconds}. TTS is saved. Increase the limit to resume if intended.`);
    log(`H3 total: ${seconds}s; narration: ${plan.scenes.filter(s => s.kind === 'motion').length} scenes.`);
    const deadline = Date.now() + waitSeconds * 1000;
    for (const scene of plan.scenes.filter(s => s.kind === 'talking')) {
      const job = state.scenes[scene.id];
      const videoPath = resolve(out, `${scene.id}.mp4`);
      if (!job.fal) {
        for (let i = state.images.length; i < images.length; i++) { state.images[i] = await api.upload(images[i].path, await verified(images[i].path, images[i].digest)); await save(); }
        if (!job.audioUrl) {
          let reference = resolve(out, `${scene.id}.mp3`);
          if (job.tts.duration < 2) {
            // fal requires at least two seconds of reference audio. Pad locally; never buy another TTS take just for this limit.
            reference = resolve(out, `${scene.id}.reference.mp3`);
            if (!state.files[basename(reference)]) {
              const padded = execFileSync('ffmpeg', ['-v', 'error', '-protocol_whitelist', 'pipe', '-i', 'pipe:0', '-af', 'apad', '-t', '2.1', '-c:a', 'libmp3lame', '-f', 'mp3', 'pipe:1'],
                {input: await verified(resolve(out, `${scene.id}.mp3`))});
              await store(reference, padded);
            }
          }
          job.audioUrl = await api.upload(reference, await verified(reference)); await save();
        }
        const input = { prompt: spokenPrompt(scene.text, plan.language, images.length), duration: job.duration, aspect_ratio: plan.aspect_ratio, resolution: plan.resolution, reference_image_urls: state.images, reference_audio_urls: [job.audioUrl], prompt_expansion_mode: 'disabled', enable_safety_checker: true };
        // The request digest and its pending marker must land in the same state snapshot.
        job.fal = { status: 'submitting' };
        await storeJSON(resolve(out, `${scene.id}.request.json`), input);
        log(`${scene.id}: submitting ${job.duration}s to H3`);
        const response = await api.submit(input);
        if (!requestIdValid(response?.request_id)) throw new Error(`${scene.id}: H3 returned no valid request ID. Check fal and use recover.`);
        job.fal = { status: 'queued', request_id: response.request_id }; await save();
      }
      if (job.fal.status === 'submitting') throw new Error(`${scene.id}: ${pendingMessage('H3')} Use recover with the request ID from fal.`);
      if (!job.fal.result) {
        for (;;) {
          const status = await api.status(job.fal.request_id);
          if (status.status === 'COMPLETED') break;
          if (!['IN_QUEUE', 'IN_PROGRESS'].includes(status.status)) throw new Error(`${scene.id}: unexpected H3 status ${status.status}. Request retained.`);
          if (Date.now() >= deadline) throw new Error('Waiting limit reached. Run the same generate command to resume the existing request.');
          log(`${scene.id}: ${status.status}`); await sleep(15_000);
        }
        const result = await api.result(job.fal.request_id);
        if (!result.video?.url) throw new Error(`${scene.id}: H3 result has no video. Request retained.`);
        job.fal.result = result; job.fal.status = 'completed'; await save();
      }
      if (!state.files[basename(videoPath)]) {
        const bytes = await api.download(job.fal.result.video.url);
        if (!Buffer.isBuffer(bytes) || !bytes.length) throw new Error('No video bytes returned.');
        await store(videoPath, bytes);
      }
      const media = measure(videoPath);
      if (!media.audio || !media.video) throw new Error(`${scene.id}: H3 output must contain both picture and sound.`);
      job.mediaDuration = media.duration;
      if (job.transcription?.status === 'submitting' && state.files[`${scene.id}.transcript.json`]) { job.transcription = { status: 'saved' }; await save(); }
      if (job.transcription?.status === 'submitting' && retryTranscription !== scene.id) throw new Error(`${scene.id}: ${pendingMessage('Transcription')} Use --retry-transcription ${scene.id} after checking.`);
      if (!job.transcription || job.transcription.status === 'submitting') {
        job.transcription = { status: 'submitting' }; await save();
        const transcript = await api.transcribe(videoPath, await verified(videoPath));
        await storeJSON(resolve(out, `${scene.id}.transcript.json`), transcript);
        job.transcription = { status: 'saved' }; await save();
      }
      if (job.transcription.status === 'saved') {
        const transcript = await optionalJSON(resolve(out, `${scene.id}.transcript.json`));
        const cues = Array.isArray(transcript?.words) ? transcript.words : [];
        const words = cues.filter(w => w?.type === 'word').map(w => ({ text: w.text, start: w.start, end: w.end }));
        try { checkWords(words, media.duration); }
        catch { throw new Error(`${scene.id}: invalid measured word timings. Response saved; inspect it before retrying.`); }
        job.transcription = { status: 'done', words, comparison: speechComparison(scene.text, transcript.text || words.map(w => w.text).join(' ')) }; await save();
      }
    }
    let offset = 0;
    const scenes = plan.scenes.map(scene => {
      const job = state.scenes[scene.id], talking = scene.kind === 'talking';
      const duration = talking ? job.mediaDuration : job.tts.duration;
      const item = { ...scene, start: offset, duration, media: `${scene.id}.${talking ? 'mp4' : 'mp3'}`, words: talking ? job.transcription.words : job.tts.words, ...(talking ? { comparison: job.transcription.comparison } : {}) };
      offset += duration; return item;
    });
    const manifest = { version: 1, aspect_ratio: plan.aspect_ratio, fps: 30, duration: offset, scenes };
    await storeJSON(resolve(out, 'film.json'), manifest);
    await store(resolve(out, 'speech.vtt'), `WEBVTT\n\n${scenes.map(s => vtt(s.words, s.start)).join('\n')}`);
    await storeJSON(resolve(out, 'verification.json'), { note: 'Transcription checks wording, not voice likeness or lip sync. Listen and watch before delivery.', scenes: scenes.filter(s => s.comparison).map(s => ({ id: s.id, ...s.comparison })) });
    const artwork = resolve(out, 'visuals.mjs');
    if (!await exists(artwork)) await copyFile(fileURLToPath(new URL('../templates/visuals.mjs', import.meta.url)), artwork, constants.COPYFILE_EXCL);
    return manifest;
  });
}

export async function recover({ out, scene, requestId }) {
  if (!requestIdValid(requestId) || requestId.length < 8) throw new Error('Supply the fal request ID from its dashboard.');
  if (typeof scene !== 'string' || !/^[a-z][a-z0-9-]{0,39}$/.test(scene)) throw new Error('Supply the original scene ID.');
  return withLock(resolve(out, '.lock'), async () => {
    const file = resolve(out, 'state.json'), state = await optionalJSON(file);
    const job = state?.scenes && Object.hasOwn(state.scenes, scene) && state.scenes[scene];
    if (state?.version !== 2 || !state.files || job?.fal?.status !== 'submitting' || job.fal.request_id) throw new Error('Recovery only applies to an H3 submission with an unknown result.');
    checkProgress({id: scene, kind: 'talking'}, job, state.files);
    const name = `${scene}.request.json`;
    await verifiedBytes(resolve(out, name), state.files[name]);
    job.fal = { status: 'queued', request_id: requestId }; await saveJSON(file, state, {replace: true});
  });
}
