// Original Web Audio scaffold, not a recording or a preset tune. Paste into the page
// only for a requested template. window.SCORE = ac => buildScore(ac, {dur: DUR, cues: window.CUES, playBar});
// playBar(ac, {start, length, scene, index, count}) schedules the project's own material.
function buildScore(ac, {dur, cues = [], bar = 2.5, playBar} = {}) {
  if (![dur, bar].every(n => Number.isFinite(n) && n > 0) || dur / bar > 100000 || !cues.every(Number.isFinite)) {
    throw new Error('Supply positive duration and target bar length, and finite cue times in seconds.');
  }
  const cuts = [0, ...new Set(cues.filter(t => t > 0 && t < dur).sort((a, b) => a - b)), dur];
  const origin = ac.currentTime;
  for (let scene = 0; scene < cuts.length - 1; scene++) {
    const span = cuts[scene + 1] - cuts[scene];
    const count = Math.max(1, Math.round(span / bar));
    const length = span / count;
    for (let index = 0; index < count; index++) {
      const start = origin + cuts[scene] + length * index;
      if (playBar) playBar(ac, {start, length, scene, index, count});
      else {
        // Quiet timing pulse for animatics; replace it before mastering.
        const tone = ac.createOscillator(), level = ac.createGain();
        const end = start + Math.min(0.08, length);
        tone.frequency.value = 160;
        level.gain.setValueAtTime(0, start);
        level.gain.linearRampToValueAtTime(0.035, start + (end - start) / 8);
        level.gain.linearRampToValueAtTime(0, end);
        tone.connect(level).connect(ac.destination);
        tone.start(start); tone.stop(end);
      }
    }
  }
}
