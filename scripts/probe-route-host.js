'use strict';
// Opt-in local QA: node scripts/probe-route-host.js. Supply only trusted absolute paths.
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const {once} = require('node:events');

function input(name) {
  const value = process.env[name];
  assert.ok(value && path.isAbsolute(value), `${name} must be an absolute directory`);
  return fs.realpathSync(value);
}
const plugin = input('MEGAPACK_TEST_PLUGIN');
const modules = input('MEGAPACK_TEST_NEXT_MODULES');
const playwright = input('MEGAPACK_TEST_PLAYWRIGHT');
const root = fs.mkdtempSync(path.join(__dirname, '../.route-host-'));
const gate = path.join(root, 'release');
const env = {HOME:root, TMPDIR:root, PATH:path.dirname(process.execPath), CI:'1', NODE_ENV:'production',
  NEXT_TELEMETRY_DISABLED:'1', NEXT_IGNORE_INCORRECT_LOCKFILE:'1', NEXT_DISABLE_SWC_WASM:'1', npm_config_offline:'true'};

function fixture() {
  const write = (file, content) => fs.writeFileSync(path.join(root, file), content);
  for (const dir of ['app/trails','app/crossings','node_modules/@types']) fs.mkdirSync(path.join(root, dir), {recursive:true});
  // Keep the fixture's module directory and build caches local. Require a working native compiler up front.
  require(path.join(modules, `@next/swc-${process.platform}-${process.arch}`));
  for (const pkg of ['next','motion','react','react-dom','typescript','@types/node','@types/react']) {
    fs.symlinkSync(fs.realpathSync(path.join(modules, pkg)), path.join(root, 'node_modules', pkg), 'dir');
  }
  write('package.json', '{"private":true}');
  write('next.config.js', 'module.exports = {experimental:{cpus:2}};');
  const doc = fs.readFileSync(path.join(plugin, 'collections/webmotion/dom-motion.md'), 'utf8');
  const blocks = [...doc.matchAll(/^```tsx\r?\n([\s\S]*?)^```\r?$/gm)].map(match => match[1]);
  for (const [file,marker] of [['stage','export function Stage('], ['section-shell','export function SectionShell('],
    ['layout',"import { SectionShell } from './section-shell'"]]) {
    const matches = blocks.filter(code => code.includes(marker));
    assert.equal(matches.length, 1, `expected exactly one ${file} snippet`);
    write(`app/${file}.tsx`, matches[0]);
  }
  // Same component, same navigation, wrong owner: Next re-keys the template on sibling changes.
  write('app/template.tsx', `import { SectionShell } from './section-shell';
    export default function Template({children}: {children:React.ReactNode}) {
      return <section id="control"><SectionShell>{children}</SectionShell></section>;
    }`);
  write('app/trails/page.tsx', `'use client';
    import Link from 'next/link';
    import {useState, useEffect} from 'react';
    export default function Trails() {
      const [ready, setReady] = useState(false);
      useEffect(() => setReady(true), []);
      return <main><h1>Trails</h1>{ready && <Link href="/crossings" prefetch={false}>Crossings</Link>}</main>;
    }`);
  write('app/crossings/loading.tsx', `export default function Loading() { return <p role="status">Loading crossings</p>; }`);
  write('app/crossings/page.tsx', `import {existsSync} from 'node:fs';
    import {setTimeout as delay} from 'node:timers/promises';
    export const dynamic = 'force-dynamic';
    export default async function Crossings() {
      const deadline = Date.now() + 15000;
      while (!existsSync('release')) {
        if (Date.now() > deadline) throw new Error('stream was never released');
        await delay(25);
      }
      return <main><h1>Crossings</h1></main>;
    }`);
}

// Require a fully settled banner before measuring either navigation, including the first.
function settled(title) {
  const host = document.querySelector('body > div[aria-hidden="true"]');
  return host?.textContent === title && host.childElementCount === 1 && !document.querySelector('[role="status"]') &&
    host.getClientRects().length && getComputedStyle(host.firstElementChild).opacity === '1' &&
    !host.getAnimations({subtree:true}).length && document.querySelector('#control > div[aria-hidden="true"]')?.textContent === title;
}

// Install before the action, not after the navigation promise: exit lasts only 140 ms.
function observe(from) {
  const banner = parent => parent.querySelector(':scope > div[aria-hidden="true"]');
  const owner = banner(document.body), control = banner(document.querySelector('#control'));
  const old = owner.firstElementChild;
  if (owner.textContent !== from || control.textContent !== from) throw Error('unexpected starting banners');
  const trace = {frames:0, stable:true};
  let previous = 0;
  const sample = () => {
    if (!old.isConnected) return;
    const opacity = Number(getComputedStyle(old).opacity);
    if (opacity > 0 && opacity < previous && old.getClientRects().length) trace.frames++;
    previous = opacity;
    if (owner.textContent !== from || old.textContent !== from || owner.childElementCount !== 1) trace.stable = false;
    requestAnimationFrame(sample);
  };
  sample();
  window.result = () => {
    const survived = (original, parent) => original.isConnected && original === banner(parent);
    return {...trace, owner:survived(owner,document.body), control:survived(control,document.querySelector('#control')),
      replaced:!old.isConnected, fits:document.documentElement.scrollWidth <= innerWidth};
  };
}

async function exercise(browser, origin, width) {
  const page = await browser.newPage({viewport:{width,height:640}, serviceWorkers:'block', acceptDownloads:false});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.setDefaultTimeout(10000);
  await page.route('**/*', route => new URL(route.request().url()).origin === origin ? route.continue() : route.abort());
  fs.rmSync(gate, {force:true});
  await page.goto(`${origin}/trails`);
  const link = page.getByRole('link', {name:'Crossings'});
  await link.waitFor();
  await page.waitForFunction(settled, 'Trail guide');
  for (const back of [false,true]) {
    const [from,to] = back ? ['Ferry guide','Trail guide'] : ['Trail guide','Ferry guide'];
    await page.evaluate(observe, from);
    if (back) await page.goBack();
    else {
      const [stream] = await Promise.all([
        page.waitForResponse(r => new URL(r.url()).pathname === '/crossings' &&
          r.headers()['content-type']?.includes('text/x-component')),
        link.click(),
        page.getByRole('status').filter({hasText:'Loading crossings'}).waitFor(),
      ]);
      assert.equal(stream.request().timing().responseEnd, -1, 'expected an open component stream');
      assert.equal(await page.getByRole('heading', {name:'Crossings'}).count(), 0);
      assert.ok(await page.evaluate(() => window.result().owner), 'layout owner lost while loading');
      fs.writeFileSync(gate, '');
      await stream.finished();
    }
    await page.waitForURL(origin + (back ? '/trails' : '/crossings'));
    await page.getByRole('heading', {name:back ? 'Trails' : 'Crossings'}).waitFor();
    await page.waitForFunction(settled, to);
    const {frames, ...checks} = await page.evaluate(() => window.result());
    assert.deepEqual(checks, {stable:true,owner:true,control:false,replaced:true,fits:true});
    assert.ok(frames > 0, `no in-flight exit observed for ${from}`);
    assert.deepEqual(errors, []);
    console.log(`${width}px ${back ? 'Back' : 'Link + loading'}: layout retained, template remounted; ${from} stable for ${frames} exit frames → ${to}`);
  }
  await page.close();
}

let child, browser;
function run(args) {
  child = spawn(process.execPath, args, {cwd:root, env, detached:true, stdio:['ignore','pipe','pipe','ipc']});
  let log = '';
  for (const pipe of [child.stdout,child.stderr]) pipe.on('data', chunk => { log = (log + chunk).slice(-2000); });
  return once(child, 'exit').then(([code]) => {
    if (code !== 0) throw Error(`Next exited (${code}): ${log}`);
  });
}
async function main() {
  fixture();
  await run([path.join(modules,'next/dist/bin/next'), 'build','--webpack']);
  const exit = run(['-e', `const app = require('next')({dev:false, webpack:true, hostname:'127.0.0.1'});
    app.prepare().then(() => {
      const server = require('node:http').createServer(app.getRequestHandler());
      server.listen(0, '127.0.0.1', () => process.send(server.address().port));
    });`]);
  const [port] = await Promise.race([once(child,'message'),exit]);
  process.env.TMPDIR = root; // Playwright allocates the ephemeral Chrome profile in the calling process.
  browser = await require(playwright).chromium.launch({channel:'chrome',chromiumSandbox:true,env,
    args:['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'],timeout:15000});
  const version = pkg => require(path.join(modules, pkg, 'package.json')).version;
  console.log(`Node ${process.version}; Next ${version('next')}; React ${version('react')}; Motion ${version('motion')}; Playwright ${require(path.join(playwright,'package.json')).version}; Chrome ${browser.version()}`);
  for (const width of [320,1280]) await exercise(browser, `http://127.0.0.1:${port}`, width);
}

function stop() {
  if (!child?.pid || child.exitCode !== null || child.signalCode) return;
  try { process.kill(-child.pid, 'SIGKILL'); } // Only the probe's detached Next process group.
  catch (error) { if (error.code !== 'ESRCH') throw error; }
}
const deadline = setTimeout(() => { console.error('Route probe timed out'); process.exit(1); }, 120000);
process.on('exit', () => {
  try { stop(); } finally { fs.rmSync(root, {recursive:true,force:true,maxRetries:3}); }
});
for (const signal of ['SIGINT','SIGTERM','SIGHUP']) process.once(signal, () => process.exit(1));
main().catch(error => { console.error(error.message); process.exitCode = 1; }).finally(async () => {
  stop();
  await browser?.close();
  clearTimeout(deadline);
});
