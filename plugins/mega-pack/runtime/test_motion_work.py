"""Exercise the bundled motion examples, not source kits, Adobe or a real Lottie player."""
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from unittest.mock import patch

import pack


BROWSER = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')


def guide(name):
    with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
        return pack.playbook('craft:' + name, show=True)['content']


def blocks(text, language='js'):
    return re.findall(r'^```' + language + r'\n(.*?)^```', text, re.M | re.S)


def run_js(program, **examples):
    # Only fixed, reviewed snippets from these guides. Never load a submitted script or URL.
    source = 'const assert = require("node:assert/strict");\nconst examples = ' + json.dumps(examples) + ';\n'
    with tempfile.TemporaryDirectory() as scratch:
        result = subprocess.run(['node', '--input-type=commonjs', '-'], input=source + program,
                                cwd=pack.BASE, capture_output=True, text=True, timeout=35,
                                env={**os.environ, 'TMPDIR': scratch})
    if result.returncode:
        raise AssertionError(result.stderr)


class MotionWork(unittest.TestCase):
    def test_complete_expressions_preserve_keys_then_replace_or_add_once(self):
        rig = guide('after-effects-rigging').split('### Repetition')[0]
        slide, bounce = rig.split('### One overshoot')
        run_js('''
          const vm = require('node:vm');
          const run = (src, time, extra={}) => vm.runInNewContext(src, {
            value:[40,80], numKeys:2, key:i=>({time:i===1 ? 1 : 3}), time,
            thisComp:{frameDuration:1/30}, ...extra
          });
          for (const expr of [examples.slide, examples.bounce]) {
            for (const t of [0,1,2,3]) assert.deepEqual(run(expr,t),[40,80]);
            for (const n of [0,1]) assert.deepEqual(run(expr,4,{numKeys:n}),[40,80]);
          }
          for (const t of [3.5,5.5,101.5]) {
            const p = run(examples.slide,t,{loopOut(mode) {
              assert.equal(mode,'cycle'); return [10+15*((t-1)%2),80];
            }});
            assert.deepEqual(p,[17.5,80]);
          }
          const speed = {velocityAtTime(t){assert(t>2.99 && t<3); return [120,-30]}};
          for (let i=1;i<5;i++) {
            const [x,y] = run(examples.bounce,3+i/30,speed);
            const gain = .065*Math.sin(2*Math.PI*3*i/30)*Math.exp(-6*i/30);
            assert(Math.abs(x-40-120*gain)<1e-9 && Math.abs(y-80+30*gain)<1e-9);
          }
          assert.deepEqual(run(examples.bounce,3.2,speed),[40,80]);
        ''', slide='\n'.join(blocks(slide)), bounce='\n'.join(blocks(bounce)))

    def test_selection_batch_changes_pixels_setting_and_closes_one_undo(self):
        batch = guide('after-effects-project').split('**Custom effect batch:**')[1]
        run_js('''
          const vm = require('node:vm');
          class CompItem {}
          const comp = new CompItem(), events=[], edits=[];
          const app = {project:{activeItem:comp},beginUndoGroup(){events.push('open')},
                       endUndoGroup(){events.push('close')}};
          const run = () => vm.runInNewContext(examples.script,{CompItem,app});
          const layer = i => ({property(name){
            assert.equal(name,'ADBE Effect Parade');
            return {canAddProperty:id=>id==='ADBE Gaussian Blur 2', addProperty(id){
              assert.equal(id,'ADBE Gaussian Blur 2');
              return {property(key){
                assert.equal(key,'ADBE Gaussian Blur 2-0001');
                return {setValue(v){edits.push([i,v])}};
              }};
            }};
          }});
          comp.selectedLayers = Array.from({length:12},(_,i)=>layer(i));
          comp.selectedLayers.push({locked:true},{property:()=>null});
          run();
          assert.deepEqual(edits,Array.from({length:12},(_,i)=>[i,12]));
          assert.deepEqual(events,['open','close']);
          app.project.activeItem={}; run(); app.project=null; run();
          assert.equal(events.length,2);
        ''', script='\n'.join(blocks(batch) + blocks(batch, 'jsx')))

    def test_export_paths_distinguish_native_support_from_two_pass_delivery(self):
        text = guide('after-effects')
        # Inspect the version decision and the bitrate budget, not a claim about installed codecs.
        rows = re.findall(r'^\| (22\.x|23\.0\+) \| ([^|]+) \| ([^|]+) \|$', text, re.M)
        self.assertEqual([(v, availability.startswith('Yes'), 'AME' in route)
                          for v, availability, route in rows], [('22.x', False, True), ('23.0+', True, True)])
        spec = re.search(r'Reels or similar portrait, (\d+)×(\d+) at (\d+) \| (\d+)–(\d+) / (\d+)', text)
        w,h,rate,low,high,cap = map(int, spec.groups())
        self.assertEqual((w/h,rate,cap), (9/16,30,20))
        self.assertEqual([round(15*(v+.256)/8,2) for v in (low,high)], [22.98,26.73])

    @unittest.skipUnless(shutil.which('ffmpeg'), 'Requires local FFmpeg')
    def test_editor_alpha_round_trip_and_flattened_upload(self):
        # In-memory codec check only: no project, AME preset or two-pass emulation.
        def ff(data, *args):
            return subprocess.run(['ffmpeg','-v','error','-nostdin',*args,'pipe:1'], input=data,
                                  capture_output=True, timeout=15, check=True).stdout

        text = guide('after-effects')
        profile = re.search(r'QuickTime → ProRes (\d+) → \*\*RGB \+ Alpha', text)[1]
        rgba = b''.join(bytes((255,255,255,a))*256 for a in [0,128,255])
        master = ff(rgba, '-f','rawvideo','-pix_fmt','rgba','-s','16x48','-i','pipe:0',
                    '-c:v','prores_ks','-profile:v',profile,'-pix_fmt','yuva444p10le',
                    '-movflags','+frag_keyframe+empty_moov','-f','mov')
        upload = ff(master, '-i','pipe:0','-filter_complex',
                    'color=black:s=16x48[bg];[bg][0:v]overlay=shortest=1',
                    '-c:v','libx264','-movflags','+frag_keyframe+empty_moov','-f','mp4')

        def decode(movie):
            return ff(movie, '-i','pipe:0','-pix_fmt','rgba','-f','rawvideo')

        empty, feather, solid = decode(master)[3::1024]
        self.assertEqual((empty, solid), (0, 255))
        self.assertAlmostEqual(feather, 128, delta=1)  # 8 → 10 → 8 bit rounding
        composite = decode(upload)
        self.assertEqual(list(composite[3::1024]), [255,255,255])
        for sample, expected in zip(composite[::1024], [0,128,255]):
            self.assertAlmostEqual(sample, expected, delta=3)  # lossy luma on a black matte

    def test_palette_has_one_primary_tinted_option_and_one_locked_plate(self):
        code, = blocks(guide('color-motion'))
        run_js(code + '''
          const [teal, amber, ground, text] = palette;
          assert.equal(palette.length,4);
          const delta = Math.abs((amber[2]-teal[2]+540)%360-180);
          assert(delta>=90 && delta<=180 && amber[0]>=.70 && amber[0]<=.85);
          assert(amber[1]>=.12 && amber[1]<=.18);
          for(const [,c,h] of [ground,text]) assert(c>=.005 && c<=.02 && h===teal[2]);
          assert.equal(ground[0],.16);
          assert.deepEqual(palette.map(p=>swatch(...p)),palette.map(p=>p[3]));
          assert.equal(swatch(.16,.02,264),'#090d16');
          for (const bg of [ground[3], '#090d16']) {
            for(const fg of [teal,amber,text]) assert(contrast(fg[3],bg)>4.5);
            assert(contrast(amber[3],teal[3])<3); // don't overlay these roles
          }
          assert(Math.abs(contrast('#000000','#2b6cff')-4.692)<.001);
          assert.equal(contrast('#ffffff','#000000'),21);
        ''')

    def test_lottie_vector_lockup_is_self_contained_and_symbol_leads(self):
        raw, = blocks(guide('logo-animation'), 'json')
        data = json.loads(raw)
        self.assertEqual([data[k] for k in ('ip','op','fr')], [0,48,30])
        self.assertFalse(data.get('assets') or data.get('fonts') or data.get('chars'))
        self.assertNotRegex(raw, r'"x"\s*:\s*"')  # expression strings, not numeric easing handles
        ring, letters = sorted(data['layers'], key=lambda layer: layer['ks']['o']['k'][0]['t'])
        for layer, first, last in [(ring,0,15), (letters,9,35)]:
            self.assertEqual((layer['ty'],layer['ip'],layer['op']), (4,0,48))
            self.assertEqual([(k['t'],k['s']) for k in layer['ks']['o']['k']], [(first,[0]),(last,[100])])
            self.assertTrue(all(layer['ks'][name]['a']==0 for name in ['a','p','r','s']))
            # The bounds below are in composition coordinates only for this flat, identity rig.
            self.assertNotIn('parent', layer)
            self.assertFalse({'gr', 'tr'} & {shape['ty'] for shape in layer['shapes']},
                             'Apply group transforms before comparing local geometry with the canvas')
            for name, expected in [('a', [0,0,0]), ('p', [0,0,0]), ('r', 0), ('s', [100,100,100])]:
                self.assertEqual(layer['ks'][name]['k'], expected, (layer['ind'], name))
        circle, = [s for s in ring['shapes'] if s['ty']=='el']
        x,y = circle['p']['k']
        w,h = circle['s']['k']
        self.assertEqual(w,h)
        self.assertGreater(min(x-w/2,y-h/2),0)
        edge = x+w/2
        outlines = [s['ks']['k'] for s in letters['shapes'] if s['ty']=='sh']
        self.assertEqual(len(outlines),4)
        for path in outlines:
            self.assertTrue(path['c'] and len(path['v'])==len(path['i'])==len(path['o']))
            xs,ys = zip(*path['v'])
            self.assertGreater(min(xs),edge)
            edge = max(xs)
            self.assertLess(edge,data['w'])
            self.assertTrue(0<min(ys)<y<max(ys)<data['h'])

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Requires local FFmpeg and ffprobe')
    def test_filled_wipe_export_and_decoded_sync_detect_timestamp_slip(self):
        text = guide('logo-animation')
        pose, = [code for code in blocks(text) if 'function wipePose' in code]
        encode, = blocks(text, 'sh')
        verify, = blocks(text, 'python')
        samples = json.loads(subprocess.check_output(['node','-'], text=True, timeout=10,
            input=pose+'\nconsole.log(JSON.stringify(Array.from({length:48},(_,i)=>wipePose(i))));'))
        self.assertEqual([i for i,p in enumerate(samples) if p['wipe']==0], list(range(7)))
        self.assertEqual([i for i,p in enumerate(samples) if p['wipe']==1], list(range(36,48)))
        self.assertEqual(samples[31]['scale'],1.04)
        self.assertTrue(all(samples[i]['scale']>samples[i+1]['scale'] for i in range(31,36)))
        self.assertTrue(all(p['scale']==1 for p in samples[36:]))
        # A white rectangle stands in for approved art. Its right edge reveals and its height settles.
        with tempfile.TemporaryDirectory() as folder:
            def ff(*args, stdin=None):
                return subprocess.run(['ffmpeg','-v','error','-nostdin','-n',*args], cwd=folder,
                                      input=stdin,capture_output=True,timeout=20,check=True).stdout

            def frame(p):
                half_width = round(120 * p['scale'])
                height = 2 * round(60 * p['scale'])
                visible = round(2 * half_width * p['wipe'])
                row = (bytes(200 - half_width) + bytes([255]) * visible).ljust(400, b'\0')
                return (row * height).center(400 * 200, b'\0')

            ff('-f','rawvideo','-pixel_format','gray','-video_size','400x200','-framerate','30',
               '-i','pipe:0','-start_number','0','wipe-%04d.png',stdin=b''.join(map(frame,samples)))
            with wave.open(str(Path(folder)/'cue.wav'),'wb') as wav:
                wav.setparams((1,2,48000,0,'NONE',''))
                wav.writeframes(bytes(9600)+b'\xff\x3f'+bytes(9598))  # isolated impulse at 100 ms
            cmd=shlex.split(encode.replace('\\\n',' '))
            self.assertEqual(cmd[0],'ffmpeg')
            subprocess.run(cmd,cwd=folder,capture_output=True,check=True,timeout=20)
            pixels=ff('-i','wipe.mov','-map','0:v:0','-pix_fmt','gray','-f','rawvideo','pipe:1')
            self.assertEqual(len(pixels),48*200*100)
            def ink(i):
                return sum(v>128 for v in pixels[i*20000:(i+1)*20000])
            self.assertTrue(ink(6)==0<ink(31)<ink(35)<ink(36)==ink(47))
            self.assertEqual(ink(36),120*60)

            def check():
                return subprocess.run([sys.executable,'-IB','-'],input=verify,text=True,cwd=folder,
                                      timeout=20,capture_output=True)
            aligned=check()
            self.assertEqual(aligned.returncode,0,aligned.stderr)
            self.assertRegex(aligned.stdout, r'[+-]0\.0 ms')
            Path(folder,'wipe.mov').rename(Path(folder,'aligned.mov'))
            ff('-i','aligned.mov','-itsoffset','0.050','-i','aligned.mov','-map','0:v:0',
               '-map','1:a:0','-c','copy','wipe.mov')
            slipped=check()
            self.assertNotEqual(slipped.returncode,0)
            self.assertIn('+50.0 ms',slipped.stdout)

    def test_splash_skips_playback_and_seeks_only_when_ready(self):
        logo = guide('logo-animation')
        splash, = [block for block in blocks(logo) if 'function mountSplash' in block]
        data, = blocks(logo, 'json')
        run_js(splash + '''
          for(const reduce of [true,false]) for(const loaded of [true,false]) {
            const pref=new EventTarget(), player=new EventTarget(), calls=[];
            pref.matches=reduce;
            Object.assign(player,{isLoaded:loaded,pause(){},
              goToAndStop(i,frames){assert.equal(frames,true); calls.push(i)},destroy(){calls.push('end')}});
            const dispose=mountSplash({loadAnimation(opts){
              assert.equal(opts.loop,false); assert.equal(opts.autoplay,!reduce);
              assert.equal(opts.animationData,examples.data);
              player.totalFrames=opts.animationData.op-opts.animationData.ip;
              assert.equal(opts.renderer,'svg'); return player;
            }},{},examples.data,pref);
            assert.deepEqual(calls,reduce && loaded ? [47]:[]);
            if (!reduce) {pref.matches=true; pref.dispatchEvent(new Event('change'))}
            if (!loaded) {
              assert.deepEqual(calls,[]); player.isLoaded=true; player.dispatchEvent(new Event('DOMLoaded'));
            }
            assert.deepEqual(calls,[47]);
            dispose(); pref.dispatchEvent(new Event('change')); player.dispatchEvent(new Event('DOMLoaded'));
            assert.deepEqual(calls,[47,'end']);
          }
        ''', data=json.loads(data))

    @unittest.skipUnless(BROWSER, 'Set MEGAPACK_TEST_PLAYWRIGHT to a trusted local Playwright package')
    def test_chrome_paints_color_feedback_drift_idle_and_reduced_states(self):
        self.assertTrue(Path(BROWSER).is_absolute())
        color, = blocks(guide('color-motion'), 'css')
        logo = guide('logo-animation')
        idle, = blocks(logo, 'css')
        mark, = blocks(logo, 'html')
        run_js('''
          const {chromium}=require(process.env.MEGAPACK_TEST_PLAYWRIGHT);
          (async()=>{
            const browser=await chromium.launch({channel:'chrome',args:['--disable-background-networking']});
            try {
              for(const width of [320,1280]) {
                const page=await browser.newPage({viewport:{width,height:480},offline:true,reducedMotion:'no-preference'});
                await page.route('**/*', route=>route.abort());
                const load=async css=>{
                  await page.setContent(`<style>.wash{height:120px}${css} ${examples.idle}</style>
                    <div class="wash"><button class="action">Preview</button></div>${examples.mark}`);
                  await page.evaluate(()=>document.fonts.ready);
                };
                // Sample the painted middle of the wash, away from the button, not its CSS string.
                const midpoint=async()=>{
                  await page.locator('.wash').evaluate(el=>{
                    const [pan]=el.getAnimations(); pan.pause(); pan.currentTime=6000;
                  });
                  const shot=await page.screenshot();
                  return page.evaluate(async data=>{
                    const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
                    const image=await createImageBitmap(new Blob([bytes],{type:'image/png'}));
                    const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d');
                    const rect=document.querySelector('.wash').getBoundingClientRect();
                    ctx.drawImage(image,innerWidth/2,rect.top+rect.height/2,1,1,0,0,1,1);
                    const rgb=ctx.getImageData(0,0,1,1).data.slice(0,3);
                    return Math.max(...rgb)-Math.min(...rgb);
                  },shot.toString('base64'));
                };
                const measure=()=>page.evaluate(()=>{
                  const button=document.querySelector('.action'), wash=document.querySelector('.wash');
                  const symbol=document.querySelector('.idle svg');
                  function freeze(node,ms) {
                    for(const a of node.getAnimations()) {a.pause(); a.currentTime=ms}
                    const s=getComputedStyle(node);
                    return [s.backgroundColor,s.backgroundPosition,s.transform,+s.opacity];
                  }
                  return {button:[0,100,200].map(t=>freeze(button,t)[0]),
                    pan:[0,6000,12000,18000,24000].map(t=>freeze(wash,t)[1]),
                    poses:[0,350,1400,2800].map(t=>freeze(symbol,t).slice(2)),
                    ring:getComputedStyle(button).outlineStyle,overflow:document.body.scrollWidth>innerWidth};
                });
                const goodFade=({button:[start,mid,end]})=>{
                  assert.equal(start,'rgb(43, 108, 255)'); assert.equal(end,'rgb(255, 176, 46)');
                  assert.notEqual(mid,start); assert.notEqual(mid,end);
                };
                await load(examples.color.replace(/@property[^}]+}/,'').replace('in oklch shorter hue','in srgb'));
                assert(await midpoint()<15); // approximately #958e97, with dithering
                await page.keyboard.press('Tab');
                const broken=await measure(); assert.throws(()=>goodFade(broken),assert.AssertionError);
                assert.equal(new Set(broken.button).size,1); // untyped property jumped
                await load(examples.color);
                assert(await midpoint()>60); // the approved path stays chromatic
                await page.keyboard.press('Tab');
                const view=await measure(); goodFade(view);
                assert.equal(view.ring,'solid'); assert(!view.overflow);
                assert.deepEqual(view.pan,['0% 50%','50% 50%','100% 50%','50% 50%','0% 50%']);
                const [start,quarter,peak,end]=view.poses;
                assert.deepEqual(start,end); assert.equal(start[1],.85); assert.equal(peak[1],1);
                assert.equal(quarter[0],'matrix(0, 1, -1, 0, 0, 0)');
                await page.emulateMedia({reducedMotion:'reduce'});
                const still=await measure(); assert(still.poses.every(([r,a])=>r==='none' && a===1));
                assert.equal(new Set(still.pan).size,1); assert.equal(new Set(still.button).size,1);
                await page.locator('.idle').evaluate(n=>n.toggleAttribute('data-pulse',true));
                const opt=await measure(); assert(opt.poses.every(([r])=>r==='none'));
                assert.deepEqual(opt.poses.map(x=>x[1]).filter((_,i)=>i!==1),[.96,1,.96]);
                await page.getByRole('checkbox',{name:'Stop animation'}).check();
                assert((await measure()).poses.every(([r,a])=>r==='none' && a===1));
                await page.emulateMedia({reducedMotion:'no-preference'});
                assert((await measure()).poses.every(([r,a])=>r==='none' && a===1));
                await page.close();
              }
            } finally {await browser.close()}
          })().catch(err=>{console.error(err);process.exitCode=1});
        ''', color=color, idle=idle, mark=mark)
