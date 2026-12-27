'use strict';
// Exercise the exact shipped examples in private offline jobs. No downloads or source catalog.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync,spawnSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');
const media = path.resolve(__dirname,'../runtime/media');
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const browserOnly = {skip:!engine && 'Set MEGAPACK_TEST_PLAYWRIGHT to a trusted local Playwright package'};
function missingTools(names,probe=spawnSync) {
  return names.filter(name=>{
    const result=probe(name,['-version'],{encoding:'utf8',timeout:10000});
    if(result.error?.code==='ENOENT') return true;
    if(result.error) throw result.error;
    assert.equal(result.status,0,`${name} -version failed: ${result.stderr}`);
    return false;
  });
}
function requireMedia(t,...names) {
  const missing=missingTools(names);
  if(missing.length) t.skip(`Unavailable: ${missing.join(', ')}`);
  return missing.length===0;
}
const cache = new Map();
function section(alias) {
  if (!cache.has(alias)) {
    const read = JSON.parse(execFileSync('python3',['-IB',path.resolve(media,'../pack.py'),'playbook','--show','--',`craft:${alias}`]));
    assert.equal(read.status,'matched',alias);
    cache.set(alias,read.content);
  }
  return cache.get(alias);
}
function pageSource(suffix, marker) {
  const blocks = [...section('javascript-animation-'+suffix).matchAll(/^```html\n([\s\S]*?)\n```/gm)];
  const html = blocks.find(m=>m[1].includes(marker))?.[1];
  assert.ok(html,`missing runnable ${marker} page`);
  assert.doesNotMatch(html, /https?:|\bsrc\s*=|@import|\bfetch\(|\bMath\.random\b|createOscillator/);
  return html;
}
function job(t) {
  section('javascript-animation');
  const cwd = fs.mkdtempSync(path.join(require('node:os').tmpdir(),'.canvas-evidence-'));
  t.after(()=>fs.rmSync(cwd,{recursive:true,force:true}));
  const env = {HOME:cwd,TMPDIR:cwd,PATH:process.env.PATH,MEGAPACK_TRUST_PAGE:'1',MEGAPACK_PLAYWRIGHT:engine};
  const file = name => path.join(cwd,name);
  const put = (name,text) => fs.writeFileSync(file(name),text,{mode:0o600,flag:'wx'});
  function run(bin,args,status=0) {
    const result = spawnSync(bin,args,{cwd,env,timeout:90000,maxBuffer:8<<20});
    assert.ifError(result.error);
    assert.equal(result.status,status,`${bin} ${args.join(' ')}: ${result.stderr} ${result.stdout.subarray(0,850)}`);
    return result.stdout;
  }
  const kit = (script,...args)=>run(process.execPath,[path.join(media,'javascript-animation/scripts',script+'.mjs'),...args]);
  const probe = name=>JSON.parse(run('ffprobe',['-v','error','-protocol_whitelist','file','-count_frames','-show_entries',
    'stream=codec_type,codec_name,width,height,nb_read_frames,r_frame_rate,duration','-of','json',name])).streams;
  const rgb = (name,frames)=>run('ffmpeg',['-v','error','-protocol_whitelist','file','-i',name,'-an','-vf',
    `select=${frames.map(f=>`eq(n\\,${f})`).join('+')}`,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1']);
  return {cwd,env,file,put,run,kit,probe,rgb};
}
async function chrome(t,env) {
  const browser = await require(engine).chromium.launch({channel:'chrome',chromiumSandbox:true,env});
  t.after(()=>browser.close());
  const context = await browser.newContext({offline:true,serviceWorkers:'block',reducedMotion:'reduce'});
  const errors=[];
  context.on('request',r=>{if(!r.url().startsWith('file:')) errors.push(r.resourceType());});
  context.on('weberror',error=>errors.push(error.error().message));
  t.after(()=>assert.deepEqual(errors,[]));
  return context;
}
function assertMovie(streams,width,height,count,sound) {
  assert.deepEqual(streams.map(s=>s.codec_name),sound?['h264','aac']:['h264']);
  const v=streams[0];
  assert.deepEqual([v.width,v.height,v.r_frame_rate,+v.nb_read_frames],[width,height,'30/1',count]);
  for(const s of streams) assert.ok(Math.abs(+s.duration-count/30)<.04,JSON.stringify(s));
}

test('only missing tools can skip an export; a broken installed binary remains a failure',()=>{
  const absent=()=>({error:Object.assign(Error('missing'),{code:'ENOENT'})});
  assert.deepEqual(missingTools(['ffmpeg'],absent),['ffmpeg']);
  assert.deepEqual(missingTools(['ffprobe'],()=>({status:0})),[]);
  for(const name of ['ffmpeg','ffprobe']){
    assert.throws(()=>missingTools([name],()=>({status:2,stderr:'broken'})),/broken/);
    assert.throws(()=>missingTools([name],()=>({error:Error('not executable')})),/not executable/);
  }
  assert.throws(()=>missingTools(['ffmpeg','ffprobe'],bin=>bin==='ffmpeg'?absent():{status:1,stderr:'broken'}),/broken/);
});

test('operators get an isolated pose command, a credited film and a paired delivery in the exact reads',()=>{
  assert.ok(section('javascript-animation-characters').includes('lantern.html poses --stills 0'));
  assert.ok(section('javascript-animation-techniques').includes('marks.html ink.mp4'));
  assert.ok(section('javascript-animation-review').includes('piece.mp4 --cues-file piece.cues.json'));
  pageSource('characters','function hedgehog(');
  pageSource('techniques','INK_CREDIT');
  pageSource('review','window.SCORE');
});

test('the actual frame-zero export isolates all poses; side projection and a detached grip are distinguishable',browserOnly,async t=>{
  if(!requireMedia(t,'ffmpeg'))return;
  const {put,kit,rgb,env,file}=job(t);
  const source=pageSource('characters','function hedgehog(');
  put('lantern.html',source);
  kit('render','lantern.html','poses','--stills','0');
  const image=rgb('poses-0000.jpg',[0]);
  assert.equal(image.length,900*360*3);
  // The far mitt must break the left silhouette in front and three-quarter views only.
  const farPaws=[130,430,730].map(x=>{
    let pixels=0;
    for(let y=196;y<252;y++) for(let u=x-110;u<x-55;u++){
      const j=(y*900+u)*3;
      if(image[j]>232 && image[j+1]>197 && image[j+1]<240 && image[j+2]>130 && image[j+2]<195)pixels++;
    }
    return pixels;
  });
  assert.ok(farPaws[0]>180 && farPaws[1]>180 && farPaws[2]<10,`far paw pixels: ${farPaws}`);
  for(let cell=0;cell<3;cell++){
    let dark=0,lamp=0;
    for(let i=3*cell*300;i<image.length;i+=3){
      if(Math.floor(i/3%900/300)!==cell) continue;
      if(image[i]<100 && image[i+1]<95 && image[i+2]<100)dark++;
      if(image[i]>210 && image[i+1]>120 && image[i+1]<205 && image[i+2]<90)lamp++;
    }
    assert.ok(dark>4000 && lamp>300,JSON.stringify({cell,dark,lamp}));
  }
  const release=source.replace(/\/\/ BEGIN POSE SHOT[\s\S]*?\/\/ END POSE SHOT/,'');
  assert.notEqual(release,source);
  put('story.html',release);
  put('detached.html',release.replace('ctx.translate(...paw)','ctx.translate(paw[0]+50,paw[1])'));
  const context=await chrome(t,env);
  const page=await context.newPage();
  await page.goto(pathToFileURL(file('lantern.html')).href);
  const rearLimbDiff=await page.evaluate(()=>{
    const pixels=()=>new Uint32Array(ctx.getImageData(0,0,900,360).data.buffer);
    const before=pixels(), projectPoint=project;
    // Tuck just the far paw into the body; the entire profile should remain identical.
    project=(x,z,a)=>x===-91?0:projectPoint(x,z,a);
    draw(0);
    const after=pixels(), changed=[0,0,0];
    for(let i=0;i<before.length;i++) if(before[i]!==after[i]) changed[Math.floor((i%900)/300)]++;
    return changed;
  });
  assert.ok(rearLimbDiff[0]>500 && rearLimbDiff[1]>500 && rearLimbDiff[2]===0,`rear limb changes: ${rearLimbDiff}`);
  async function check(name){
    await page.goto(pathToFileURL(file(name)).href+'?render');
    const evidence=await page.evaluate(()=>{
      const ctx=document.querySelector('canvas').getContext('2d');
      const grips=[];
      for(const frame of [0,59,60,119,120,179,60]){
        window.draw(frame);
        const {x,y}=window.GRIP;
        const [r,g,b]=ctx.getImageData(Math.round(x),Math.round(y)+36,1,1).data;
        grips.push([x,y,r>210 && g>120 && g<205 && b<90]);
      }
      const widths=[0,Math.PI/4,Math.PI/2].map(a=>project(30,24,a)-project(-30,24,a));
      return {grips,widths,frames:window.FRAMES};
    });
    assert.equal(evidence.frames,180);
    assert.deepEqual(evidence.widths.map(Math.round),[60,42,0]);
    assert.deepEqual(evidence.grips[2],evidence.grips.at(-1));
    assert.ok(evidence.grips.every(g=>g[2]),'lamp separated from projected grip');
  }
  await check('story.html');
  await assert.rejects(check('detached.html'),/lamp separated/);
  await check('story.html');
});

test('ink credit travels with the page; the complete decoded movie draws and holds the contour',browserOnly,async t=>{
  if(!requireMedia(t,'ffmpeg','ffprobe'))return;
  const {put,kit,rgb,probe,env,file}=job(t);
  put('marks.html',pageSource('techniques','INK_CREDIT'));
  const context=await chrome(t,env);
  const page=await context.newPage();
  await page.setViewportSize({width:320,height:700});
  await page.goto(pathToFileURL(file('marks.html')).href);
  const credit=await page.locator('#credit').innerText();
  assert.match(credit,/ink.*two passes.*1\.6.*9 px.*0\.3/i);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),320);
  kit('render','marks.html','ink.mp4');
  assertMovie(probe('ink.mp4'),800,320,90,false);
  const frames=[15,45,74,75,89], data=rgb('ink.mp4',frames), stride=800*320*3;
  assert.equal(data.length,stride*frames.length);
  const counts=frames.map((_,i)=>{
    let ink=0,hatch=0;
    for(let j=i*stride;j<(i+1)*stride;j+=3){
      if(j/3%800>=400)continue;
      if(data[j]<105)ink++;
      else if(data[j]<210)hatch++;
    }
    return {ink,hatch};
  });
  assert.ok(counts[0].ink===0 && counts[1].ink>300 && counts[2].ink>1.5*counts[1].ink);
  assert.ok(counts[3].hatch>counts[2].hatch+3000 && Math.abs(counts[4].ink-counts[3].ink)<120);
});

test('live foley waits for a gesture, survives denial, pauses and replays without overlapping sources',browserOnly,async t=>{
  const {env,put,file}=job(t);
  const source=pageSource('review','window.SCORE');
  put('piece.html',source); put('quiet.html',source.replace('const SOUND=true','const SOUND=false'));
  const context=await chrome(t,env);
  await context.addInitScript(()=>{
    window.starts=[]; window.contexts=0;
    const AC=window.AudioContext;
    window.AudioContext=class extends AC {
      constructor(...args){super(...args); window.contexts++;}
      resume(){if(window.deny) return Promise.reject(Error('blocked for test')); return super.resume();}
    };
    const active=new Set(), proto=AudioBufferSourceNode.prototype, start=proto.start, stop=proto.stop;
    proto.start=function(...args){
      window.starts.push({offset:args[1],overlap:active.size,nonzero:this.buffer.getChannelData(0).some(v=>v!==0)});
      active.add(this);
      const meter=this.context.createAnalyser(); this.connect(meter);
      const samples=new Float32Array(meter.fftSize);
      window.peak=()=>{ meter.getFloatTimeDomainData(samples); return Math.max(...samples); };
      return start.apply(this,args);
    };
    proto.stop=function(...args){active.delete(this);return stop.apply(this,args);};
  });
  for(const [width,name] of [[320,'piece.html'],[1280,'quiet.html']]){
    const sound=name==='piece.html', page=await context.newPage();
    await page.setViewportSize({width,height:700});
    await page.goto(pathToFileURL(file(name)).href);
    const button=page.getByRole('button');
    assert.deepEqual(await page.evaluate(()=>[window.contexts,window.starts.length,typeof window.SCORE,document.documentElement.scrollWidth]),
      [0,0,sound?'function':'undefined',width]);
    await page.keyboard.press('Tab');
    assert.ok(await button.evaluate(el=>el.matches(':focus-visible') && el.offsetHeight>=44));
    const still=await page.evaluate(()=>document.querySelector('canvas').toDataURL());
    if(sound){
      await page.evaluate(()=>{window.deny=true;});
      await page.keyboard.press('Enter');
      await page.getByRole('status').getByText(/blocked/i).waitFor({timeout:3000});
      assert.equal(await page.evaluate(()=>window.starts.length),0);
      assert.ok(await page.evaluate(()=>document.querySelector('canvas').toDataURL())===still);
      await page.evaluate(()=>{window.deny=false;});
    }
    await page.keyboard.press('Enter');
    await page.waitForFunction(()=>Number(document.querySelector('canvas').dataset.frame)>2,null,{timeout:3000});
    await button.click();
    assert.equal(await button.innerText(),'Resume');
    const paused=await page.evaluate(()=>+document.querySelector('canvas').dataset.frame);
    await button.click();
    await page.waitForFunction(f=>+document.querySelector('canvas').dataset.frame>f+1,paused,{timeout:3000});
    if(sound){
      // Simulate a delayed paint callback, not a stopped audio clock. The contact at 4s
      // must not play a second time when the user pauses just after it and resumes.
      const stale=await page.evaluate(()=>{cancelAnimationFrame(raf);return +ctx.canvas.dataset.frame;});
      assert.ok(stale<120);
      await page.waitForFunction(()=>window.peak()>.025,null,{timeout:6000});
      await page.waitForFunction(()=>ac.currentTime-origin>4.12,null,{timeout:2500});
      const pause=await page.evaluate(()=>{
        const clock=ac.currentTime-origin;
        button.click();
        return {clock,position,frame:+ctx.canvas.dataset.frame};
      });
      assert.ok(pause.position>=4.12 && Math.abs(pause.clock-pause.position)<.05,JSON.stringify(pause));
      assert.equal(pause.frame,Math.floor(pause.position*30));
      await button.click();
      assert.equal(await page.evaluate(()=>window.starts.at(-1).offset),pause.position);
      await page.waitForFunction(f=>+ctx.canvas.dataset.frame>f+4,pause.frame,{timeout:2000});
      assert.equal(await page.evaluate(()=>window.peak()),0);
    }
    // Advance only the final wait. All gesture, buffer, clock and stop calls above are real.
    await page.evaluate(()=>{origin-=20;});
    await page.getByRole('button',{name:'Replay'}).waitFor({timeout:2000});
    await button.click();
    await page.waitForFunction(()=>+document.querySelector('canvas').dataset.frame<30,null,{timeout:2000});
    const starts=await page.evaluate(()=>window.starts);
    if(sound){
      assert.equal(starts.length,4);
      assert.ok(starts.every(s=>s.nonzero && s.overlap===0));
      assert.ok(starts[0].offset===0 && starts[1].offset>0 && starts[2].offset>=4.12 && starts[3].offset===0);
    }else assert.deepEqual(await page.evaluate(()=>[window.contexts,window.starts.length]),[0,0]);
    await page.close();
  }
});

test('render the exact 20-second pair, verify foley at the decoded contacts and reject a displaced cue or unwanted stream',browserOnly,t=>{
  if(!requireMedia(t,'ffmpeg','ffprobe'))return;
  const {put,kit,run,probe,rgb,file}=job(t);
  section('soundtrack');
  const source=pageSource('review','window.SCORE');
  put('piece.html',source); put('quiet.html',source.replace('const SOUND=true','const SOUND=false'));
  kit('asset-audit','piece.html');
  kit('layout-check','piece.html','--every','0.03333333333333333','--min','1');
  kit('render','piece.html','piece.mp4');
  const streams=probe('piece.mp4');
  assertMovie(streams,640,360,600,true);
  assert.throws(()=>assertMovie(streams,640,360,600,false));
  const cues=JSON.parse(fs.readFileSync(file('piece.cues.json')));
  assert.deepEqual(cues,[0,4,9,15]);
  const sync=path.join(media,'soundtrack/scripts/sync-check.mjs');
  const check=(name,status)=>run(process.execPath,[sync,'piece.mp4','--cues-file',name],status).toString();
  assert.match(check('piece.cues.json',0),/3\/3 visual events/);
  put('displaced.json','[3.7]');
  assert.match(check('displaced.json',1),/OFF-BEAT|STARTLE/);
  const pcm=run('ffmpeg',['-v','error','-protocol_whitelist','file','-i','piece.mp4','-vn','-ac','1','-ar','12000','-f','s16le','pipe:1']);
  const energy=t=>{
    let total=0;
    for(let i=Math.round(t*12000);i<Math.round(t*12000)+120;i++)total+=pcm.readInt16LE(i*2)**2;
    return Math.sqrt(total/120);
  };
  assert.ok(energy(.5)<3);
  for(const t of cues.slice(1)) assert.ok(energy(t)>energy(t-.15)*1.5 && energy(t+.35)<5,`missing contact at ${t}`);
  const pictures=rgb('piece.mp4',[119,120,269,270,449,450]);
  const size=640*360*3;
  assert.equal(pictures.length,6*size);
  for(let i=0;i<6;i+=2){
    let changed=0;
    for(let j=i*size;j<(i+1)*size;j+=3) if(Math.abs(pictures[j]-pictures[j+size])>50) changed++;
    assert.ok(changed>500,`no visible cut at ${cues[i/2+1]}`);
  }
  kit('render','quiet.html','quiet.mp4');
  assertMovie(probe('quiet.mp4'),640,360,600,false);
  assert.ok(!fs.existsSync(file('quiet.wav')));
});
