// Keep removed sources out of the distribution, not just out of the search results.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');

const root = path.resolve(__dirname, '../plugins/mega-pack');
const craft = ['lower-thirds', 'kinetic-typography'];
const removed = [
  'generative-illustration', 'javascript-animation', 'javascript-animation-characters',
  'javascript-animation-review', 'javascript-animation-techniques', 'soundtrack',
  'after-effects', 'after-effects-rigging', 'after-effects-performance', 'after-effects-project',
  'animation-principles', 'beat-sync-editing', 'color-motion', 'logo-animation',
  'motion-art-direction', 'motion-background', 'remotion-video', 'shot-composition',
];

test('removed collections, handbooks and tools are absent; shared tools stay bundled', () => {
  const paths = ['collections/hundredx', 'toolkit/hundredx',
    ...['illustration', 'javascript-animation', 'soundtrack', 'after-effects', 'beat-sync-editing']
      .map(name => `runtime/media/${name}`),
    ...removed.map(name => `runtime/media/handbook/${name}.json`)];
  assert.deepEqual(paths.filter(file => fs.existsSync(path.join(root, file))), []);
  for (const rel of ['toolkit/visual/shots.mjs', 'toolkit/visual/evidence.mjs',
    'runtime/media/lower-thirds/scripts/render.mjs', 'runtime/media/handbook/lottie-animation.json']) {
    assert.ok(fs.lstatSync(path.join(root, rel)).isFile(), rel);
  }
});

test('shipped files do not direct users back to retired collections or kits', () => {
  const stale = /\bhundredx\b|\b100x-engineer-skill\b|\b(?:generative-illustration|javascript-animation|motion-design)-skills\b|runtime\/media\/(?:illustration|javascript-animation|soundtrack|after-effects|beat-sync-editing)\b/i;
  const aliases = new RegExp(`\\bcraft:(?:${removed.join('|')})\\b`, 'i');
  for (const file of fs.readdirSync(root, {recursive: true})) {
    assert.doesNotMatch(file, stale);
    if (!/\.(md|py|sh|js|mjs|cjs|json|yaml|txt)$/.test(file)) continue;
    const body = fs.readFileSync(path.join(root, file), 'utf8');
    assert.ok(!stale.test(body) && !aliases.test(body), file);
  }
});

test('neither search nor exact reads can expose retired procedures or their support files', () => {
  const ids = ['hundredx:100x', 'hundredx:100x-setup', 'hundredx:100x-ref-feature-details',
    ...removed.map(name => `craft:${name}`)];
  const result = JSON.parse(execFileSync('python3', ['-IB', '-c', `
import json, sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path('runtime').resolve()))
import pack
def enabled(include_books=False):
    return (set(), set(), set(), set()) if include_books else (set(), set())
with patch.object(pack, 'policy', enabled):
    leaked = []
    for key in json.load(sys.stdin):
        route = pack.route(key)
        if (route['status'] != 'unknown' or route.get('domains') or route.get('own_skills') or
                any(pack.playbook(key, **kwargs) != {'status':'unknown', 'matches':[]}
                    for kwargs in ({}, {'show':True}, {'show':True, 'reference':'overview'}))):
            leaked.append(key)
    print(json.dumps(dict(leaked=leaked, books=list(pack.BOOKS),
        craft=[entry['id'] for entry in pack.book_entries('craft')])))
`], {cwd: root, input: JSON.stringify(ids), encoding: 'utf8'}));
  assert.deepEqual(result.leaked, []);
  assert.ok(!result.books.includes('hundredx'));
  assert.deepEqual(result.craft.sort(), craft.map(name => `craft:${name}`).sort());
});
