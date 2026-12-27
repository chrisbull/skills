// Changed from iart-ai/talking-head-skills@eac1f6b (MIT)
import { spawnSync } from 'node:child_process';
import { closeSync, constants, fstatSync, lstatSync, mkdirSync, openSync, readSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';

const MiB = 1024 * 1024, maxPixels = 4096 * 2304, rate = 44100;
const videoCodecs = ['h264', 'hevc', 'mpeg4', 'mjpeg', 'prores'];
const audioCodecs = ['aac', 'alac', 'mp3', 'pcm_s16le', 'pcm_s24le', 'pcm_s32le', 'pcm_s16be', 'pcm_s24be', 'pcm_f32le'];
const codecList = [...videoCodecs, ...audioCodecs].join(',');
const system = { PATH: '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin' };

// The reviewed working directory is the boundary. Never normalize away a link or '..'.
function projectPath(name) {
  const root = process.cwd();
  if (typeof name !== 'string' || !name.trim() || /[:\\\x00-\x1f]/.test(name)) throw new Error('Supply local --video and --out paths.');
  const parts = (name.startsWith(`${root}/`) ? name.slice(root.length + 1) : name.replace(/^\.\//, '')).split('/');
  if (parts.some(p => !p || p.startsWith('.') || /(^|[ ._-])(env|secrets?|credentials?|passwords?|tokens?|private[-_]?keys?)([ ._-]|$)/i.test(p))) {
    throw new Error('Use ordinary local project paths, not hidden, sensitive or external paths.');
  }
  let parent = root;
  for (const part of parts.slice(0, -1)) {
    parent = join(parent, part);
    if (!lstatSync(parent, {throwIfNoEntry: false})?.isDirectory()) throw new Error('Use an existing parent directory without links.');
  }
  return join(parent, parts.at(-1));
}

// Each decoder receives only a regular file descriptor or in-memory JPEGs. No input
// path, inherited FFREPORT, project executables, external tracks or auto-detected playlists.
function media(tool, input, args, maxBuffer, purpose) {
  const pipe = Buffer.isBuffer(input);
  const result = spawnSync(tool, ['-v', 'error', '-max_alloc', String(128 * MiB),
    ...tool === 'ffmpeg' ? ['-nostdin', '-xerror', '-abort_on', 'empty_output', '-filter_threads', '2'] : [],
    '-threads', '2', '-max_pixels', String(maxPixels), '-max_streams', '16',
    '-protocol_whitelist', pipe ? 'pipe' : 'fd',
    ...pipe ? ['-f', 'mjpeg'] : ['-f', 'mov', '-enable_drefs', '0', '-use_absolute_path', '0', '-codec_whitelist', codecList],
    ...args], {env: system, stdio: [pipe ? 'pipe' : input, 'pipe', 'pipe'], input: pipe ? input : undefined,
    timeout: 30000, killSignal: 'SIGKILL', maxBuffer});
  if (result.error || result.status !== 0 || result.stderr.length || !result.stdout.length) {
    throw new Error(`Cannot ${purpose}. Check the recording and local ${tool} with fd: support.`);
  }
  return result.stdout;
}

function recording(source) {
  const file = lstatSync(source, {throwIfNoEntry: false});
  if (!/\.(mov|mp4)$/i.test(source) || !file?.isFile() || file.nlink !== 1 || file.size < 16 || file.size > 512 * MiB) {
    throw new Error('Use a regular, unlinked MOV or MP4 recording up to 512 MiB.');
  }
  return (tool, args, limit, purpose) => {
    // Reopen for a fresh seek position, checking the identity before every pass.
    const fd = openSync(source, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
    try {
      const current = fstatSync(fd), header = Buffer.alloc(8);
      if (!current.isFile() || current.nlink !== 1 || current.dev !== file.dev || current.ino !== file.ino ||
          current.size !== file.size || current.ctimeMs !== file.ctimeMs || readSync(fd, header, 0, 8, 0) !== 8 ||
          header.toString('latin1', 4) !== 'ftyp') throw new Error('Expected the same reviewed MOV or MP4 recording.');
      return media(tool, fd, args, limit, purpose);
    } finally { closeSync(fd); }
  };
}

function inspect(read) {
  const fields = 'format=start_time,duration:stream=index,codec_name,codec_type,width,height,time_base,start_time,duration,nb_frames,channels,sample_rate,' +
    'color_transfer,color_space,color_primaries:stream_disposition=attached_pic:stream_side_data=side_data_type';
  const data = JSON.parse(read('ffprobe', ['-show_entries', fields, '-of', 'json', 'fd:'], 128 * 1024, 'inspect recording'));
  const picture = data.streams.find(s => s.codec_type === 'video' && !s.disposition?.attached_pic);
  const sound = data.streams.find(s => s.codec_type === 'audio');
  if (!picture) throw new Error('The recording has no video track.');
  if (!sound) throw new Error('The recording has no audio track. Supply a recording with speech.');
  if (['smpte2084', 'arib-std-b67'].includes(picture.color_transfer) || /^bt2020/.test(picture.color_space) ||
      picture.color_primaries === 'bt2020' || picture.side_data_list?.some(s => /DOVI|HDR|Mastering display/i.test(s.side_data_type))) {
    throw new Error('HDR or wide-gamut recording detected. Export an SDR copy first.');
  }
  const duration = Number(data.format.duration), origin = Number(data.format.start_time ?? 0);
  if (!(duration > 0 && duration <= 600) || !videoCodecs.includes(picture.codec_name) ||
      !audioCodecs.includes(sound.codec_name) || ![picture.width, picture.height].every(n => n >= 16 && n <= 4096) ||
      picture.width * picture.height > maxPixels || Number(picture.nb_frames) > 72000 ||
      !(sound.channels >= 1 && sound.channels <= 8 && sound.sample_rate >= 8000 && sound.sample_rate <= 192000)) {
    throw new Error('Unsupported recording. Export a standard SDR clip up to 10 minutes and 4096×2304 pixels.');
  }
  // Input -ss is relative to the container origin, not to each stream's first packet.
  // Keep ffprobe's microsecond precision when comparing decimal boundary times.
  function track(stream) {
    const offset = Number(stream.start_time ?? origin) - origin;
    const length = Number(stream.duration ?? duration);
    const start = Math.max(0, Math.round(offset * 1e6) / 1e6);
    const end = Math.min(duration, Math.round((offset + length) * 1e6) / 1e6);
    if (!(length > 0 && length <= 600 && start < end)) throw new Error('Invalid recording track interval.');
    return {index: stream.index, start, end, timeBase: stream.time_base};
  }
  return {picture: track(picture), sound: track(sound), duration, origin};
}

function defaultFrames(read, picture, origin, from, to) {
  // Presentation timestamps handle reordered and variable-rate pictures. The track
  // end is not a frame, and the last frame may be much earlier than a nominal tick.
  const {packets} = JSON.parse(read('ffprobe', ['-select_streams', String(picture.index), '-show_packets',
    '-show_entries', 'packet=pts,flags:packet_side_data=', '-of', 'json=compact=1', 'fd:'], 8 * MiB, 'read frame times'));
  if (!Array.isArray(packets) || packets.length > 72000) throw new Error('Invalid or oversized video frame list.');
  // Use integer ticks: ffprobe's six-decimal pts_time can round across a selection boundary.
  const [unit, scale] = String(picture.timeBase).split('/').map(Number);
  if (![unit, scale].every(n => Number.isSafeInteger(n) && n > 0)) throw new Error('Invalid video frame clock.');
  // ffprobe reports the movie origin in microseconds. Compare on the same
  // 12-decimal clock as the selection, keeping PTS rational until after the
  // half-open interval check (e.g. 2.007 * 1000 is not exactly 2007 in JS).
  const micros = Math.round(origin * 1e6);
  if (!Number.isSafeInteger(micros)) throw new Error('Invalid movie origin.');
  const rate = BigInt(scale), originTicks = BigInt(micros) * rate;
  const boundary = seconds => BigInt(seconds.toFixed(12).replace('.', '')) * rate;
  const first = boundary(from), limit = boundary(to);
  const available = new Map();
  for (const {pts, flags} of packets) {
    if (flags?.includes('D')) continue; // Discarded pre-roll is not a candidate.
    if (!Number.isSafeInteger(pts) || !Number.isSafeInteger(pts * unit)) throw new Error('Invalid video frame time.');
    const ticks = BigInt(pts * unit) * 1000000n - originTicks;
    const instant = ticks * 1000000n;
    if (instant >= first && instant < limit) available.set(Number(ticks) / (scale * 1e6), pts);
  }
  const choices = [];
  for (const fraction of [0.1, 0.5, 0.9]) {
    if (!available.size) break;
    const target = from + (to - from) * fraction;
    let nearest;
    for (const time of available.keys()) {
      if (nearest === undefined || Math.abs(time - target) < Math.abs(nearest - target)) nearest = time;
    }
    choices.push({time: nearest, pts: available.get(nearest)});
    available.delete(nearest);
  }
  if (!choices.length) throw new Error('No video frame starts in this interval. Select a wider interval or specify --frame-times.');
  return choices.sort((a, b) => a.time - b.time);
}

const jpegArgs = ['-map_metadata', '-1', '-frames:v', '1', '-threads', '1', '-q:v', '2', '-c:v', 'mjpeg', '-f', 'image2pipe', 'pipe:1'];
function jpeg(bytes) {
  if (bytes.length < 100 || bytes.readUInt16BE(0) !== 0xffd8 || bytes.readUInt16BE(bytes.length - 2) !== 0xffd9) {
    throw new Error('Invalid JPEG frame.');
  }
  return bytes;
}

function contactSheet(images) {
  // Decode the actual exported JPEGs, not a second selection of source frames.
  const cols = Math.min(images.length, 3), rows = Math.ceil(images.length / cols);
  const filter = `scale=320:320:force_original_aspect_ratio=decrease,pad=320:320:(ow-iw)/2:(oh-ih)/2,tile=${cols}x${rows}`;
  const sheet = jpeg(media('ffmpeg', Buffer.concat(images), ['-i', 'pipe:0', '-vf', filter, ...jpegArgs], 4 * MiB, 'tile frames'));
  const info = JSON.parse(media('ffprobe', sheet, ['-count_frames', '-show_entries', 'stream=width,height,nb_read_frames',
    '-of', 'json', 'pipe:0'], 16384, 'verify contact sheet')).streams[0];
  if (info?.width !== cols * 320 || info.height !== rows * 320 || Number(info.nb_read_frames) !== 1) throw new Error('Invalid contact sheet.');
  return sheet;
}

function voiceSample(read, track, start, length) {
  // Seek after opening: a MOV input seek can skip early audio before the first video keyframe.
  const pcm = read('ffmpeg', ['-i', 'fd:', '-ss', String(start), '-t', String(length), '-map', `0:${track}`, '-ac', '1',
    '-ar', String(rate), '-c:a', 'pcm_s16le', '-f', 's16le', 'pipe:1'], 6 * MiB, 'extract audio');
  const duration = pcm.length / (2 * rate);
  if (pcm.length % 2 || Math.abs(duration - length) > Math.min(0.03, length * 0.03)) throw new Error('Incomplete audio interval.');
  // A non-seekable WAV muxer cannot finalize the sizes. Write them from the actual PCM count.
  const header = Buffer.alloc(44);
  header.write('RIFF'); header.writeUInt32LE(36 + pcm.length, 4); header.write('WAVEfmt ', 8);
  header.writeUInt32LE(16, 16); header.writeUInt16LE(1, 20); header.writeUInt16LE(1, 22);
  header.writeUInt32LE(rate, 24); header.writeUInt32LE(rate * 2, 28);
  header.writeUInt16LE(2, 32); header.writeUInt16LE(16, 34); header.write('data', 36); header.writeUInt32LE(pcm.length, 40);
  return {bytes: Buffer.concat([header, pcm]), duration};
}

export async function preparePerson({ consent, video, out, frameTimes, audioStart, audioDuration }) {
  if (consent !== true) throw new Error('Confirm permission to prepare this presenter’s picture and voice locally with --consent.');
  const source = projectPath(video), folder = projectPath(out);
  if (lstatSync(folder, {throwIfNoEntry: false})) throw new Error('Output folder already exists. Choose a fresh --out folder.');
  const read = recording(source);
  const {picture, sound, duration, origin} = inspect(read);
  if (audioStart === undefined) audioStart = sound.start;
  if (!Number.isFinite(audioStart) || audioStart < sound.start || audioStart >= sound.end) throw new Error('--audio-start must be inside the audio track (seconds).');
  const length = audioDuration ?? Math.min(60, sound.end - audioStart);
  if (!Number.isFinite(length) || length <= 0 || length > 60 || audioStart + length > sound.end + 0.000001) {
    throw new Error('--audio-duration must be positive, at most 60 seconds and fit the audio track.');
  }
  // Keep the overlap half-open even for sums like 1.8 + 0.1 = 1.9000000000000001.
  const from = Math.max(picture.start, audioStart), to = Math.min(picture.end, Number((audioStart + length).toFixed(12)));
  if (!frameTimes && from >= to) throw new Error('Audio selection does not overlap the video. Specify --frame-times.');
  const defaults = frameTimes == null ? defaultFrames(read, picture, origin, from, to) : null;
  const times = frameTimes ?? defaults.map(f => f.time);
  if (!Array.isArray(times) || !times.length || times.length > 9 || times.some(t => !Number.isFinite(t) || t < picture.start || t >= picture.end)) {
    throw new Error('--frame-times must contain 1–9 comma-separated timestamps inside the video track (seconds).');
  }
  const frames = times.map((time, i) => ({file: `portrait-${String(i + 1).padStart(2, '0')}.jpg`, time}));
  const images = frames.map(({time}, i) => {
    // Seek just before the chosen timestamp, then require the exact presentation
    // tick. Never substitute a later frame on decode failure.
    const seek = defaults ? ['-copyts', '-ss', Math.max(0, time - 0.001).toFixed(6)] : ['-ss', String(time)];
    const select = defaults ? ['-vf', `select=eq(pts\\,${defaults[i].pts})`] : [];
    return jpeg(read('ffmpeg', [...seek, '-i', 'fd:', '-map', `0:${picture.index}`, ...select, ...jpegArgs], 16 * MiB, 'extract frame'));
  });
  const audio = voiceSample(read, sound.index, audioStart, length);
  const sheet = contactSheet(images);
  const result = {
    source: relative(folder, source), source_duration: duration, frames, images: frames.map(f => f.file),
    voice_sample: 'voice.wav', audio_start: audioStart, audio_duration: audio.duration, contact_sheet: 'frames.jpg',
    review: 'Local candidates only. Discard blinking or blurred frames; listen to voice.wav for clean speech from one speaker. No uploads or provider calls.',
  };

  // Publish only validated bytes. Exclusive mkdir reserves the whole set; the manifest is last.
  if (projectPath(out) !== folder) throw new Error('Output path changed.');
  mkdirSync(folder, {mode: 0o700});
  const save = (name, bytes) => writeFileSync(join(folder, name), bytes, {flag: 'wx', mode: 0o600});
  frames.forEach(({file}, i) => save(file, images[i]));
  save(result.voice_sample, audio.bytes);
  save(result.contact_sheet, sheet);
  save('person.json', `${JSON.stringify(result, null, 2)}\n`);
  return result;
}
