// Original fixed-tempo Web Audio scaffold, not a preset track. Paste into the page
// for a requested template. Sections are [firstBar, endBarExclusive, layerNames];
// events are [seconds, name]. Replace the timing click with the project's play function.
function buildGroove(ac, {dur, bpm, sections = [], events = [], play} = {}) {
  if (![dur, bpm].every(n => Number.isFinite(n) && n > 0) || dur * bpm / 60 > 100000) {
    throw new Error('Use positive seconds and BPM with at most 100000 beats.');
  }
  const beat = 60 / bpm, origin = ac.currentTime, hits = [];
  for (const [from, to, layers] of sections) {
    if (!Number.isSafeInteger(from) || !Number.isSafeInteger(to) || from < 0 || to <= from || !Array.isArray(layers)) {
      throw new Error('Sections require whole bar boundaries and a list of layers.');
    }
    for (let i = 4 * from; i < 4 * to && i * beat < dur; i++) {
      for (const name of layers) hits.push({name, time: i * beat, beat: i, kind: 'layer'});
    }
  }
  for (const [time, name] of events) {
    if (!Number.isFinite(time) || time < 0) throw new Error('Use a nonnegative event time in seconds.');
    if (time < dur) hits.push({name, time, kind: 'event'});
  }
  const times = new Set();
  for (const hit of hits.sort((a, b) => a.time - b.time)) {
    const start = origin + hit.time, length = Math.min(beat, dur - hit.time);
    if (play) play(ac, {...hit, start, length});
    else if (!times.has(start)) {
      times.add(start);
      const click = ac.createOscillator(), gain = ac.createGain();
      const end = start + Math.min(0.03, length);
      click.frequency.value = 300;
      gain.gain.setValueAtTime(0.025, start);
      gain.gain.linearRampToValueAtTime(0, end);
      click.connect(gain).connect(ac.destination);
      click.start(start); click.stop(end);
    }
  }
}
