'use strict';
// Exercise what an exact, enabled read returns, without a catalogue or a network.
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const vm = require('node:vm');
const {execFileSync} = require('node:child_process');
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const cache = new Map();
function section(suffix) {
  const id = 'craft:javascript-animation' + suffix;
  if (!cache.has(id)) {
    const read = JSON.parse(execFileSync('python3', ['-IB', path.resolve(__dirname, '../runtime/pack.py'),
      'playbook', '--show', '--', id], {encoding:'utf8'}));
    assert.equal(read.status, 'matched', id);
    cache.set(id, read.content);
  }
  return cache.get(id);
}
function example(suffix) {
  const block = section(suffix).match(/^```html\n(<!doctype html>[\s\S]*?)\n```/im);
  assert.ok(block, `missing standalone HTML in javascript-animation${suffix}`);
  return block[1];
}
for (const suffix of ['', '-characters', '-techniques']) {
  test(`exact canvas${suffix} read supplies a complete inline page`, () => {
    const html = example(suffix);
    assert.match(html, /<canvas\b[^>]+aria-label=/i);
    assert.doesNotMatch(html, /<img\b|\bsrc\s*=|https?:|\bfetch\(|@import|\bDate\b|Math\.random/);
    const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];
    new vm.Script(code);
  });
}

function directorGate() {
  const source = section('-review').match(/```js\n([\s\S]*?function checkDirection\([\s\S]*?)\n```/);
  assert.ok(source, 'missing executable director gate');
  return vm.runInNewContext(`${source[1]}\ncheckDirection`, {}, {timeout:1000});
}

test('director gate compares observed cuts and sound contacts, including explicit silence', () => {
  const check = directorGate();
  const board = {BPM:120, SHOTS:[
    {beat:0, framing:'wide', hits:[[0,'open','rest'],[1,'lift','tap']]},
    {beat:4, framing:'insert', hits:[[4,'land','knock']]}],
    EVENTS:[[0,'open'],[.5,'lift'],[2,'land']]};
  const seen = [
    {name:'open', framing:'wide', frame:0, heard:'rest', soundFrame:null},
    {name:'lift', framing:'wide', frame:15, heard:'tap', soundFrame:15},
    {name:'land', framing:'insert', frame:60, heard:'knock', soundFrame:60}];
  const run = (observed, cues=[0,.5,2]) => check(board, cues, 30, observed);
  assert.doesNotThrow(() => run(seen));
  for (const [record,key] of [[board.SHOTS[0].hits[1],1],[board.EVENTS[1],1],[seen[1],'name']]) {
    const saved = record[key];
    delete record[key];
    assert.throws(() => run(seen), /name/i);
    record[key] = saved;
  }
  assert.throws(() => run(seen.slice(1)), /missing|count/i);
  assert.throws(() => run(seen,[0,2]), /cue/i);
  assert.throws(() => run(seen.map(row => ({...row, framing:'wide'}))), /fram/i);
  assert.throws(() => run([seen[0], {...seen[1],soundFrame:17}, seen[2]]), /sound/i);
  assert.throws(() => run([{...seen[0],heard:undefined}, ...seen.slice(1)]), /sound/i);
  assert.throws(() => run([seen[0], {...seen[1],heard:'rest'}, seen[2]]), /sound/i);
  board.SHOTS[1].framing = 'wide';
  assert.throws(() => run(seen.map(row => ({...row, framing:'wide'}))), /variety|fram/i);
});

test('director gate validates names, chronology and clocks without mistaking rounding for drift', () => {
  const check = directorGate();
  const run = ({beat=5, name='turn', bpm=90, fps=30, event=beat*(60/bpm), cue=event,
    frame=Math.round(beat*60/bpm*fps)}={}) => {
    const board = {BPM:bpm, SHOTS:[{beat:0,framing:'wide',hits:[[0,'open','rest'],[beat,name,'rest']]}],
      EVENTS:[[0,'open'],[event,name]]};
    const seen = ['open',name].map((n,i)=>({name:n,framing:'wide',frame:i?frame:0,heard:'rest',soundFrame:null}));
    check(board,[0,cue],fps,seen);
  };
  assert.notEqual(5*(60/90),5*60/90);
  assert.doesNotThrow(() => run());
  assert.throws(() => run({event:5*60/90+.001,cue:5*60/90}), /picture/i);
  assert.throws(() => run({frame:101}), /picture/i);
  for (const name of [null,'','  ',17]) assert.throws(() => run({beat:3,name}), /name/i);
  for (const v of [0,-1,Infinity,NaN,'30']) {
    assert.throws(() => run({bpm:v}), /rate|BPM/i);
    assert.throws(() => run({fps:v}), /rate|FPS/i);
  }
  for (const v of [-1,NaN,Infinity,'3']) {
    assert.throws(() => run({beat:v}), /beat/i);
    assert.throws(() => run({event:v,cue:5*60/90}), /event/i);
    assert.throws(() => run({cue:v}), /cue/i);
  }
  const outOfOrder = {BPM:120, SHOTS:[{beat:4,framing:'wide',hits:[[4,'first','rest'],[2,'late','rest']]}],
    EVENTS:[[2,'first'],[1,'late']]};
  const seen = outOfOrder.EVENTS.map(([time,name])=>({name,frame:time*30,framing:'wide',heard:'rest',soundFrame:null}));
  assert.throws(() => check(outOfOrder,[2,1],30,seen), /beat|order/i);
});

test('simultaneous actions tolerate seconds rounding, not cumulative reversals or reversed beats', () => {
  const check = directorGate(), t = 5*60/90, equivalent = 5*(60/90);
  function run(beats, times, cues) {
    const hits = beats.map((beat,i)=>[beat,`action-${i}`,'rest']);
    const board = {BPM:90, SHOTS:[{beat:beats[0],framing:'wide',hits}],
      EVENTS:hits.map(([,name],i)=>[times[i],name])};
    const seen = hits.map(([beat,name])=>({name,frame:Math.round(beat*60/90*30),
      framing:'wide',heard:'rest',soundFrame:null}));
    check(board,cues,30,seen);
  }
  assert.ok(equivalent<t);
  assert.doesNotThrow(() => run([5,5],[t,equivalent],[t]));
  const drift = [t+.7e-6,t,t-.7e-6]; // Adjacent deltas pass; the total reversal must fail.
  assert.throws(() => run([5,5,5],drift,[t]), /order.*event/i);
  const beats = [5,5+1e-7,5+2e-7], times = beats.map(beat=>beat*60/90);
  assert.doesNotThrow(() => run(beats,times,[t+.3e-6,t,t+.1e-6]));
  assert.throws(() => run(beats,times,drift), /order.*cue/i);
  assert.throws(() => run([5,5-1e-7],[t,t],[t,equivalent]), /order.*beat/i);
  assert.throws(() => run([0],[-1e-7],[0]), /event/i);
  assert.throws(() => run([0],[0],[-1e-7]), /cue/i);
});

test('story-only edit keeps a playable page and deterministic render entry point', {skip:!engine}, async t => {
  const story = example('-characters').replace(/<button id="sheet">Poses<\/button>/,'')
    .replace(/function sheet\(\)\{[\s\S]*?\n\}/,'');
  assert.doesNotMatch(story, /id="sheet"|function sheet\(/);
  const browser = await require(engine).chromium.launch({channel:'chrome'});
  t.after(() => browser.close());
  const page = await browser.newPage({offline:true,viewport:{width:320,height:800}});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.setContent(story);
  assert.deepEqual(errors,[]);
  assert.equal(await page.getByRole('button').count(),1);
  const initial = await page.evaluate(() => document.querySelector('canvas').toDataURL());
  await page.getByRole('button',{name:'Play'}).click();
  await page.waitForFunction(() => +document.querySelector('input').value>0,null,{timeout:3000});
  await page.getByRole('button',{name:'Pause'}).click();
  await page.getByRole('slider').press('End');
  const final = await page.evaluate(() => document.querySelector('canvas').toDataURL());
  assert.ok(final!==initial);
  await page.getByRole('slider').press('Home');
  assert.ok(initial===await page.evaluate(() => document.querySelector('canvas').toDataURL()));
  await page.setViewportSize({width:1280,height:800});
  await page.goto('data:text/html;charset=utf-8,'+encodeURIComponent(story)+'?render');
  assert.deepEqual(await page.evaluate(() => [location.search,window.FPS,window.FRAMES,typeof window.draw,
    window.LAYOUT?.length]),['?render',30,180,'function',2]);
  assert.ok(final===await pixels(page,179));
  assert.ok(initial===await pixels(page,0));
  assert.deepEqual(errors,[]);
});

async function pixels(page, frame) {
  return page.evaluate(frame => {
    window.draw(frame);
    return document.querySelector('canvas').toDataURL();
  }, frame);
}
// Sample the actual screenshot, not just outlineWidth: a clipped ring is not visible.
async function visibleFocus(page) {
  const png = await page.screenshot();
  return page.evaluate(async data => {
    const target = document.activeElement;
    if (!target.matches(':focus-visible')) return false;
    const {left,top,right,bottom} = target.getBoundingClientRect();
    const bitmap = await createImageBitmap(new Blob([Uint8Array.from(atob(data), c => c.charCodeAt(0))]));
    const ctx = new OffscreenCanvas(bitmap.width,bitmap.height).getContext('2d');
    ctx.drawImage(bitmap,0,0);
    const strip = ctx.getImageData(Math.ceil(left), Math.floor(top)-4, Math.floor(right-left)-1, 1).data;
    let ring = 0;
    for (let i=0; i<strip.length; i+=4) if (strip[i]<60 && strip[i+1]<110 && strip[i+2]>130) ring++;
    return bottom <= innerHeight && ring > (right-left)*.8;
  }, png.toString('base64'));
}

for (const width of [320,1280]) {
  test(`offline canvas reads paint and respond at ${width}px`, {skip:!engine}, async t => {
    const browser = await require(engine).chromium.launch({channel:'chrome'});
    t.after(() => browser.close());
    const page = await browser.newPage({viewport:{width,height:800},offline:true,reducedMotion:'reduce'});
    const failures = [];
    page.on('pageerror', e => failures.push(e.message));
    page.on('request', request => failures.push(request.url()));
    for (const suffix of ['', '-characters', '-techniques']) {
      await page.goto('about:blank');
      await page.setContent(example(suffix));
      assert.deepEqual(failures, []);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      const slider = page.getByRole('slider');
      assert.ok(await slider.getAttribute('aria-label'));
      const last = await page.evaluate(() => window.FRAMES-1);
      const still = await pixels(page, last);
      const first = await pixels(page, 0);
      assert.ok(first !== still && still.length>3000, `${suffix}: changed, nontrivial ink`);
      assert.ok(still === await pixels(page, last), `${suffix}: identical reverse seek`);
      await pixels(page, 0);
      await page.keyboard.press('Tab');
      assert.ok(await visibleFocus(page), `focus ring ${suffix}`);
      const removed = await page.addStyleTag({content:':focus-visible{outline:none!important}'});
      assert.equal(await visibleFocus(page),false,'the same probe catches a missing ring');
      await removed.evaluate(el=>el.remove());
      assert.ok(await visibleFocus(page));
      if (suffix !== '-techniques') {
        await page.keyboard.press('Enter');
        await page.waitForFunction(() => Number(document.querySelector('input').value)>1, null, {timeout:3000});
        await page.keyboard.press('Enter');
        await page.getByRole('button', {name:'Play',exact:true}).waitFor({timeout:2000});
      }
      await slider.focus();
      await page.keyboard.press('End');
      assert.equal(await slider.inputValue(),String(last));
      assert.ok(await page.evaluate(() => document.querySelector('canvas').toDataURL()) === still);
      if (suffix !== '-techniques') {
        await page.getByRole('button',{name:'Replay',exact:true}).click();
        await page.waitForFunction(() => {
          const input = document.querySelector('input');
          return +input.value>0 && +input.value<+input.max;
        }, null, {timeout:3000});
        await page.getByRole('button',{name:'Pause',exact:true}).click();
        await slider.focus();
      }
      await page.keyboard.press('Home');
      await page.keyboard.press('ArrowRight');
      assert.equal(await slider.inputValue(),'1');
      if (!suffix) {
        const result = await page.evaluate(() => {
          const {BPM,SECTIONS,SHOTS,EVENTS} = window.STORYBOARD;
          const canvas = document.querySelector('canvas');
          const ctx = canvas.getContext('2d');
          // Measure the continuous central dough column independently of layout metadata.
          function column(frame) {
            window.draw(frame);
            const d = ctx.getImageData(310,0,1,540).data;
            let n=0;
            for(let i=0;i<d.length;i+=4) if(d[i]===221 && d[i+1]===157 && d[i+2]===85)n++;
            return n;
          }
          const rows = SHOTS.every(s => s.camera && s.framing && s.action && s.blocking && s.transition && s.hits.length);
          const hits = SHOTS.flatMap(s=>s.hits);
          const cuts = SHOTS.map(s=>s.beat*60/BPM*FPS);
          const observed = [];
          for (const f of [0,119,120,269,270,449,450,599]) {
            window.draw(f);
            if (!window.LAYOUT.some(b=>b.kind==='text') || window.LAYOUT.some(b=>b.x<0 || b.y<0 || b.x+b.w>canvas.width || b.y+b.h>canvas.height)) throw Error(`layout at ${f}`);
            observed.push(canvas.toDataURL());
          }
          return {BPM,SECTIONS,rows,cuts,events:EVENTS,cues:window.CUES,
            actions:hits.map(([beat,name])=>[beat*60/BPM,name]), rests:hits.every(h=>h[2]==='rest'),
            changed:[2,4,6].every(i=>observed[i]!==observed[i-1]),hold:observed[6]===observed[7],
            start:column(0),end:column(599)};
        });
        assert.equal(last,599);
        assert.deepEqual(result.cuts,[0,120,270,450]);
        assert.equal(result.BPM,120);
        assert.deepEqual(result.SECTIONS,[]);
        assert.deepEqual(result.events,result.actions);
        assert.deepEqual(result.cues,result.events.map(e=>e[0]));
        assert.ok(result.rows && result.rests && result.changed && result.hold);
        assert.deepEqual([result.start,result.end],[110,220]);
      } else if (suffix === '-characters') {
        const {board,cues,heights} = await page.evaluate(() => {
          const ctx = document.querySelector('canvas').getContext('2d');
          const heights = [0,105,165,179].map(f=>{
            window.draw(f);
            const rgba = ctx.getImageData(0,0,900,450).data;
            for(let j=0;j<rgba.length;j+=4) {
              if (rgba[j]===200 && rgba[j+1]===65 && rgba[j+2]===41) return Math.floor(j/3600);
            }
            throw Error(`missing cup at frame ${f}`);
          });
          return {board:window.STORYBOARD,cues:window.CUES,heights};
        });
        assert.ok(heights[0]>heights[2] && heights[2]>heights[1]+50 && heights[2]===heights[3], JSON.stringify(heights));
        const observations = [['greet',0,'wide'],['lift',60,'medium'],['settle',105,'medium'],
          ['turn',120,'wide'],['hold',165,'wide']].map(([name,frame,framing])=>({name,frame,framing,heard:'rest',soundFrame:null}));
        directorGate()(board,cues,30,observations);
        await page.getByRole('button',{name:'Poses',exact:true}).click();
        const poses = await page.evaluate(() => {
          const canvas = document.querySelector('canvas'), ctx = canvas.getContext('2d');
          const w = canvas.width/3;
          return [0,1,2].map(i=>{
            const data=ctx.getImageData(i*w,0,w,canvas.height).data;
            let dark=0, cup=0;
            for(let j=0;j<data.length;j+=4){
              if(data[j]<80 && data[j+1]<90 && data[j+2]<90)dark++;
              if(data[j]>175 && data[j+1]<100 && data[j+2]<75)cup++;
            }
            return {dark,cup};
          });
        });
        assert.ok(poses.every(p=>p.dark>500 && p.cup>180), JSON.stringify(poses));
        assert.equal(new Set(poses.map(p=>p.dark)).size,3,'different pose silhouettes');
        await page.getByRole('button',{name:'Film',exact:true}).click();
        assert.ok(first === await pixels(page,0));
      } else {
        const ink = await page.evaluate(() => [15,45,75,45].map(frame=>{
          window.draw(frame);
          const canvas = document.querySelector('canvas'), ctx=canvas.getContext('2d');
          const data=ctx.getImageData(0,0,canvas.width,canvas.height).data;
          let pen=0, guide=0, fill=0;
          for(let i=0;i<data.length;i+=4){
            if((i/4)%canvas.width < canvas.width/2){ if(data[i]<100)pen++; }
            else if(data[i]<70)guide++;
            else if(data[i]<160)fill++;
          }
          return {pen,guide,fill};
        }));
        assert.deepEqual(ink[1],ink[3]);
        assert.ok(ink[0].pen===0 && ink[1].pen>300 && ink[2].pen>ink[1].pen*1.4, JSON.stringify(ink));
        assert.ok(ink[0].guide>150 && ink[2].guide===0 && ink[2].fill>12000, JSON.stringify(ink));
      }
      assert.deepEqual(failures, []);
    }
  });
}
