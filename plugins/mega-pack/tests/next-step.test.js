const { test } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const visual = path.resolve(__dirname, '../toolkit/visual');
const playwright = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const option = '<ve-opt value="fix-auth" default>Fix the failing auth test</ve-opt>';
const ask = `<ve-ask id="next" q="Where do we start?">${option}</ve-ask>`;
const source = body => `<!doctype html><html><head><title>Project recap</title></head>
<body><main><h1>Next step</h1>${body}</main></body></html>`;

function run(input, args = ['-'], error, script = 'render.py') {
  const p = spawnSync('python3', ['-IB', path.join(visual, script), ...args], {
    input, encoding: 'utf8', env: { PATH: process.env.PATH }, timeout: 5000,
  });
  assert.ifError(p.error);
  assert.equal(p.status, error ? 1 : 0, p.stderr);
  if (error) {
    assert.match(p.stderr, error);
    assert.equal(p.stdout, '');
  }
  return p.stdout;
}

test('a single suggested Next step is optional, with a scalar receipt only for its explicit code', () => {
  const src = source(ask);
  const html = run(src);
  assert.match(html, /<fieldset id="next"><legend>Where do we start\?<\/legend>/);
  assert.match(html, /<label><input type="checkbox" name="next" value="fix-auth"[^>]*><span>Fix the failing auth test · Suggested<\/span><code>next=fix-auth<\/code><\/label>/);
  assert.doesNotMatch(html, /<form|<script|\bchecked\b|\brequired\b|\bonchange=/i);
  assert.deepEqual(JSON.parse(run(src, ['reply'])), { next: null });
  assert.deepEqual(JSON.parse(run(src, ['reply', 'next=fix-auth'])), { next: 'fix-auth' });
  for (const codes of [['next=unknown'], ['next='], ['next=fix-auth', 'next=fix-auth']]) {
    run(src, ['reply', ...codes], /answer/);
  }
});

test('the one-option exception excludes other IDs, multi, malformed options and starter decisions', () => {
  for (const invalid of [
    ask.replace('id="next"', 'id="pick"'), ask.replace('id="next"', 'id="Next"'),
    ask.replace(' default', ''), ask.replace('<ve-ask ', '<ve-ask multi '),
    ask.replace('<ve-opt ', '<ve-opt multi '), ask.replace(option, ''),
    ask.replaceAll('ve-opt', 'span'), ask.replace(' value="fix-auth"', ''),
    ask.replace('fix-auth', 'fix auth'), ask.replace('Fix the failing auth test', ' '),
    ask.replace('Fix the failing auth test', '<strong>Fix</strong>'), ask.replace(option, option + option),
  ]) run(source(invalid), ['-'], /invalid question|invalid or duplicate option/);
  const claim = { id: 'auth', proposal: 'Repair sign-in', check: 'Run the auth test',
    evidence: { unknown: 'Cause not confirmed' }, decision: { id: 'next', question: 'Start?',
      options: [{ id: 'fix-auth', label: 'Repair' }], suggested: 'fix-auth' } };
  run(JSON.stringify({ title: 'Next step', claims: [claim] }), ['plan'], /options: expected 2–12 entries/, 'start.py');
});

test('ordinary choices retain radios, multi-select checkboxes and their original reply types', () => {
  const pair = ask.replace('</ve-ask>', '<ve-opt value="review">Review</ve-opt></ve-ask>');
  const multi = pair.replace('id="next"', 'id="scope" multi').replace(' default', '');
  const src = source(pair + multi);
  const html = run(src);
  assert.equal(html.match(/type="radio" name="next"/g).length, 2);
  assert.equal(html.match(/type="checkbox" name="scope"/g).length, 2);
  assert.deepEqual(JSON.parse(run(src, ['reply'])), { next: null, scope: [] });
  assert.deepEqual(JSON.parse(run(src, ['reply', 'next=review', 'scope=review', 'scope=fix-auth'])),
    { next: 'review', scope: ['review', 'fix-auth'] });
  run(src, ['reply', 'next=review', 'next=fix-auth'], /multiple answers/);
});

test('Next can be toggled, copied and cleared without a submission at 320 and 1280 px',
  { skip: !playwright && 'requires approved local Playwright and Chrome' }, async t => {
    assert.ok(path.isAbsolute(playwright) && ['playwright', 'playwright-core'].includes(path.basename(playwright)));
    const src = source(ask);
    const html = run(src);
    const browser = await require(playwright).chromium.launch({ channel: 'chrome' });
    t.after(() => browser.close());
    for (const width of [320, 1280]) {
      const page = await browser.newPage({ viewport: { width, height: 760 }, offline: true, javaScriptEnabled: false });
      await page.setContent(html);
      await page.evaluate(() => document.fonts.ready);
      const box = page.getByRole('checkbox', { name: /Fix the failing auth test/ });
      assert.equal(await box.isChecked(), false);
      await page.keyboard.press('Tab');
      assert.ok(await box.evaluate(el => el.matches(':focus-visible')));
      await page.keyboard.press('Space');
      assert.equal(await box.isChecked(), true);
      const code = page.locator('fieldset label code');
      // Read the selected text in this page without writing to the system clipboard.
      const copied = await code.evaluate(el => {
        const selection = window.getSelection();
        selection.selectAllChildren(el);
        return selection.toString();
      });
      assert.equal(await box.isChecked(), true);
      assert.equal(copied, 'next=fix-auth');
      assert.deepEqual(JSON.parse(run(src, ['reply', copied])), { next: 'fix-auth' });
      await box.press('Space');
      assert.equal(await box.isChecked(), false);
      assert.deepEqual(JSON.parse(run(src, ['reply'])), { next: null });
      await page.locator('fieldset label span').click();
      assert.equal(await box.isChecked(), true);
      await box.click();
      assert.equal(await box.isChecked(), false);
      const fit = await page.locator('fieldset label').evaluate(el => {
        const input = el.querySelector('input').getBoundingClientRect();
        const text = el.querySelector('span').getBoundingClientRect();
        const code = el.querySelector('code').getBoundingClientRect();
        return input.right < text.left && code.top >= text.bottom && code.right <= el.getBoundingClientRect().right &&
          document.documentElement.scrollWidth <= innerWidth;
      });
      assert.ok(fit, `choice and code should fit without overlap at ${width}px`);
      await page.close();
    }
  });
