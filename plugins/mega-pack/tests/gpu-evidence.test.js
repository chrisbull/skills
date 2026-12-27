const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const guide = fs.readFileSync(path.join(__dirname, '../collections/webmotion/webgl.md'), 'utf8');
function snippet(name) {
  const matches = [...guide.matchAll(/^```js\n([\s\S]*?)^```$/gm)]
    .filter(([, source]) => source.includes(`function ${name}(`));
  assert.equal(matches.length, 1, `expected one portable ${name} example`);
  return matches[0][1];
}
const network = () => ['seeded', 'connect', 'profileLinks'].map(snippet).join('\n');

test('the quadratic control and grid preserve the exact spatial links, including the crowded worst case', () => {
  const {pairScan, connect, field} = vm.runInNewContext(`${network()}\n({pairScan, connect, field})`);
  const nodes = field(1280, 540);
  assert.equal(nodes.length, 2000);
  for (const n of [300, 2000]) {
    const edges = new Map();
    const sample = nodes.slice(0, n);
    const tested = pairScan(sample, 120, (i, j, alpha) => {
      assert.ok(i < j && alpha > 0 && alpha <= 1);
      edges.set(i * n + j, alpha);
    });
    assert.equal(tested, n === 300 ? 44850 : 1999000);
    assert.ok(edges.size > n);
    const candidates = connect(sample, 120, (i, j, alpha) => {
      const key = i * n + j;
      assert.equal(alpha, edges.get(key));
      edges.delete(key);
    });
    assert.equal(edges.size, 0);
    assert.ok(candidates < tested / 3, 'the sparse fixture must prune real distance tests');
  }
  const cluster = Array(300).fill({x: 1, y: 1});
  assert.equal(connect(cluster, 120, () => {}), 44850, 'a single crowded cell cannot prune the scan');
});

test('measured search budget counts misses and excludes warmup; no particle count implies a miss', async () => {
  // Give every method the same synthetic cost per frame, independent of scan order.
  for (const {measured, p50, p95, over} of [
    {measured: [3, 5, 1, 4, 2], p50: 3, p95: 5, over: 0},
    {measured: [19, 21, 17, 20, 18], p50: 19, p95: 21, over: 5},
    // At 20 samples the nearest-rank p95 is not the maximum.
    {measured: [20, 1, 19, 2, 18, 3, 17, 4, 16, 5, 15, 6, 14, 7, 13, 8, 12, 9, 11, 10], p50: 10, p95: 19, over: 4},
  ]) {
    const schedule = [0, 90, 80, ...measured]; // Warmups must not bias percentiles or misses.
    let frame = 0, ms = 0, duration;
    const {profileLinks, field} = vm.runInNewContext(`${network()}\n({profileLinks, field})`, {
      requestAnimationFrame(callback) { duration = schedule[frame++]; callback(ms); },
      performance: {now: () => ms += duration},
    });
    const rows = await profileLinks(field(320, 540).slice(0, 300), {samples: measured.length});
    assert.equal(frame, schedule.length);
    assert.equal(rows.length, 3);
    for (const row of rows) {
      assert.equal(row.samples, measured.length);
      assert.equal(row.p50, p50); assert.equal(row.p95, p95);
      assert.equal(row.over, over);
    }
    await assert.rejects(profileLinks([], {samples: 0}), /samples/);
  }
});

const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;
test('sandboxed Chrome measures both searches and distinguishes compile, link, black and coverage at both sizes',
  {skip: !engine && 'requires approved local Playwright and Chrome', timeout: 45000}, async t => {
    assert.ok(path.isAbsolute(engine) && ['playwright-core', 'playwright'].includes(path.basename(engine)));
    const browser = await require(engine).chromium.launch({channel: 'chrome', chromiumSandbox: true});
    t.after(() => browser.close());
    const page = await browser.newPage({offline: true, serviceWorkers: 'block', deviceScaleFactor: 1});
    await page.setContent('<style>body{margin:0}canvas{display:block}</style><canvas id="dots"></canvas><canvas id="quad"></canvas>');
    await page.addScriptTag({content: [network(), snippet('checkProgram'), snippet('probeQuad')].join('\n')});
    t.diagnostic(`Chrome ${browser.version()}, CSS px, DPR 1, seed 42, radius 120`);
    for (const width of [320, 1280]) {
      await page.setViewportSize({width, height: 540});
      const {runs, visible, controls} = await page.evaluate(async () => {
        const dots = document.querySelector('#dots'), quad = document.querySelector('#quad');
        dots.style.display = 'block';
        for (const canvas of [dots, quad]) { canvas.width = innerWidth; canvas.height = innerHeight; }
        const nodes = field(innerWidth, innerHeight), runs = [];
        for (const n of [300, 2000]) runs.push(...await profileLinks(nodes.slice(0, n)));
        const ctx = dots.getContext('2d', {willReadFrequently: true});
        const visible = () => ctx.getImageData(0, 0, dots.width, dots.height).data.reduce(
          (total, byte, i) => total + (i % 4 === 3 && byte > 0), 0);
        const blank = visible();
        const counts = drawLinks(ctx, nodes.slice(0, 300), 120);
        const ink = visible();
        dots.style.display = 'none';
        const controls = {};
        for (const [label, source] of Object.entries(quadControls)) {
          const result = probeQuad(quad, source);
          // Check distant corners as well as the example's centre pixel before Chrome presents the buffer.
          const gl = quad.getContext('webgl2'), corners = [];
          for (const x of [0, quad.width - 1]) for (const y of [0, quad.height - 1]) {
            const rgba = new Uint8Array(4);
            gl.readPixels(x, y, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, rgba); corners.push([...rgba]);
          }
          controls[label] = {...result, corners};
        }
        return {runs, visible: {blank, ink, counts}, controls};
      });
      t.diagnostic(`${width}x540: ${visible.ink} ink pixels at 300; method dots tests links p50/p95 ms over-budget`);
      for (const row of runs) t.diagnostic(`${row.name} ${row.n} ${row.tested} ${row.links} ` +
        `${row.p50.toFixed(1)}/${row.p95.toFixed(1)} ${row.over}/${row.samples}`);
      assert.equal(visible.blank, 0); assert.ok(visible.ink > 1000);
      assert.equal(visible.counts.tested, runs[2].tested); assert.equal(visible.counts.drawn, runs[2].links);
      for (const [i, n] of [[0, 300], [3, 2000]]) {
        const [directed, pair, grid] = runs.slice(i, i + 3);
        assert.equal(directed.tested, n * (n - 1)); assert.equal(directed.links, pair.links);
        assert.equal(pair.tested, n * (n - 1) / 2); assert.ok(grid.tested < pair.tested);
        assert.equal(pair.links, grid.links); assert.ok(grid.links > n);
        for (const row of [directed, pair, grid]) {
          assert.ok(Number.isFinite(row.p95) && row.p95 >= row.p50 && row.p50 >= 0);
          assert.ok(Number.isInteger(row.over) && row.over >= 0 && row.over <= 20);
        }
      }
      const {syntax, mismatch, black, magenta, discard} = controls;
      assert.equal(syntax.fragmentOK, false); assert.equal(syntax.linked, false);
      assert.match(syntax.log, /fragment: .+/i);
      assert.equal(mismatch.vertexOK, true); assert.equal(mismatch.fragmentOK, true);
      assert.equal(mismatch.linked, false); assert.match(mismatch.log, /link: .+/i);
      for (const valid of [black, magenta, discard]) {
        assert.equal(valid.linked, true); assert.equal(valid.log, '');
      }
      for (const [label, result] of Object.entries(controls)) {
        const expected = label === 'magenta' ? [255, 0, 255, 255] : label === 'discard' ? [0, 255, 0, 255] : [0, 0, 0, 255];
        assert.deepEqual(result.pixel, expected, label);
        for (const corner of result.corners) assert.deepEqual(corner, expected, label);
      }
      t.diagnostic(`${width}px: ${syntax.log.split('\n')[0]} | ${mismatch.log.split('\n')[0]}`);
    }
  });
