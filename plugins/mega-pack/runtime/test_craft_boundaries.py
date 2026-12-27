"""Synthetic checks for the craft operator runbook. No provider, project or score."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_motion_evidence import require_x264
from test_motion_work import BROWSER, blocks, guide, run_js


class CraftBoundaries(unittest.TestCase):
    def test_swatch_validation_precedes_retinting(self):
        converter, = blocks(guide('color-motion'))
        run_js(converter + '''
          const source=palette.map(row=>Object.freeze(row.slice(0,3)));
          const navy=Object.freeze([.16,.02,264]);
          for(const mode of ['locked','editable']) {
            const out=introTokens(mode,source,navy);
            assert.equal(out.text.oklch[2],out.primary.oklch[2]);
            assert.equal(out.background.hex,mode==='locked'?'#090d16':'#060f0f');
            assert.equal(out.background.oklch[2],mode==='locked'?264:190);
            assert(contrast(out.text.hex,out.background.hex)>4.5);
          }
          const rawGround=Object.freeze([.16,1,190]);
          for(const [slot,bad] of [[2,rawGround],[3,[.96,.08,264]],[0,[.62,1,190]],[1,[.8,1,80]]]) {
            assert.equal(swatch(...bad),null);
            const candidate=source.slice(); candidate[slot]=bad;
            assert.throws(()=>introTokens('editable',candidate),/gamut/,`accepted original role ${slot}`);
            if(slot!==2) assert.throws(()=>introTokens('locked',candidate,navy),/gamut/);
          }
          assert.throws(()=>introTokens('locked',source,rawGround),/gamut/);
          // The reverse matters too: a valid input can leave gamut when shifted to teal.
          const dark=[.10,.02,32];
          assert.equal(swatch(...dark),'#080201');
          assert.equal(swatch(...neutral(dark,190)),null);
          assert.throws(()=>introTokens('editable',[source[0],source[1],dark,source[3]]),/gamut/);
          // Only the selected ground participates. Don't validate an unused alternative or clamp a plate.
          const plate=Object.freeze([.16,.03,264]);
          const locked=introTokens('locked',[source[0],source[1],rawGround,source[3]],plate);
          assert.deepEqual(locked.background,{oklch:[.16,.03,264],hex:'#070d1a'});
          const editable=introTokens('editable',[source[0],source[1],[.16,0,264],[.96,.03,120]],rawGround);
          assert.deepEqual(editable.background.oklch,[.16,.005,190]);
          assert.deepEqual(editable.text.oklch,[.96,.02,190]);
          for(const bad of [[.16,-.02,190],[.16,.02,NaN],[.16,.02,'190'],[.16,.02],
                             [-.1,.02,190],[1.01,.02,190],[.16,.02,-1],[.16,.02,361]]) {
            assert.throws(()=>introTokens('editable',[source[0],source[1],bad,source[3]]),RangeError);
            assert.throws(()=>introTokens('locked',source,bad),RangeError);
          }
          assert.throws(()=>introTokens('locked',[...source,source[0]]),RangeError);
        ''')

    def test_spin_keys_preserve_direction_and_pulse_requires_consent(self):
        poses, = [block for block in blocks(guide('logo-animation')) if 'function idlePose' in block]
        run_js(poses + '''
          for(const opt of ['false',1,{},null])
            assert.deepEqual(idlePose(0,true,opt),{turn:0,opacity:1});
          for(const seconds of [0,2.8,8.4,14,28]) assert.deepEqual(idlePose(seconds,false),{turn:0,opacity:.85});
          for(const t of [-1,NaN,Infinity,'1.4']) assert.throws(()=>idlePose(t,false),RangeError);
          for(const i of [-1,.5,NaN,Infinity,2**53]) assert.throws(()=>loaderFrame(i,30,false),RangeError);
          assert(idlePose(8.4-1e-6,false).turn>.999 && idlePose(8.4+1e-6,false).turn<.001);
          for(const fps of [24,30,60000/1001]) {
            const {samples,rotationKeys,endKey}=loaderCycle(fps,false), n=samples.length;
            assert.deepEqual(rotationKeys,[[0,0],[n/2,360],[n,720]]);
            assert.deepEqual(samples[0],endKey);
            const validate=frames=>frames.every((f,i)=>{
              const j=i<n/2?0:1;
              const [a,x]=rotationKeys[j], [b,y]=rotationKeys[j+1];
              const projected=(x+(y-x)*(i-a)/(b-a))/360;
              const next=frames[(i+1)%frames.length];
              return Math.abs(projected%1-f.turn)<1e-8 && Math.abs((next.turn-f.turn+1)%1-2/n)<1e-8;
            });
            assert(validate(samples)); assert(!validate([...samples,endKey]));
            assert(loaderCycle(fps,true,true).rotationKeys.every(([,degrees])=>degrees===0));
          }
        ''')

    @unittest.skipUnless(BROWSER, 'Set MEGAPACK_TEST_PLAYWRIGHT to an approved absolute package path')
    def test_chrome_swatch_pixels_drift_and_false_pulse(self):
        self.assertTrue(Path(BROWSER).is_absolute())
        hero, loader = guide('color-motion'), guide('logo-animation')
        converter, = blocks(hero)
        markup = ''.join('<style>'+blocks(doc,'css')[0]+'</style>'+blocks(doc,'html')[0]
                         for doc in (hero,loader))
        run_js(converter + '''
          const {chromium}=require(process.env.MEGAPACK_TEST_PLAYWRIGHT);
          (async()=>{
            const browser=await chromium.launch({channel:'chrome',chromiumSandbox:true});
            try {
              for(const width of [320,1280]) {
                const p=await browser.newPage({offline:true,serviceWorkers:'block',viewport:{width,height:480},
                                              reducedMotion:'no-preference'});
                await p.route('**/*',r=>r.abort()); await p.setContent(examples.markup);
                const colors=[...Object.values(introTokens()),...Object.values(introTokens('editable'))];
                const pixels=await p.evaluate(colors=>{
                  const ctx=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
                  return colors.map(({oklch})=>{
                    ctx.fillStyle=`oklch(${oklch.join(' ')})`;ctx.fillRect(0,0,1,1);
                    return [...ctx.getImageData(0,0,1,1).data].slice(0,3);
                  });
                },colors);
                colors.forEach(({hex},i)=>Buffer.from(hex.slice(1),'hex').forEach((channel,j)=>
                  assert(Math.abs(pixels[i][j]-channel)<=1,'sRGB swatch drift')));
                const pan=()=>p.locator('.wash').evaluate(el=>{
                  const [animation]=el.getAnimations(); animation.pause();
                  return [0,3000,6000,12000,18000,24000].map(ms=>{
                    animation.currentTime=ms;return parseFloat(getComputedStyle(el).backgroundPositionX);
                  });
                });
                const slow=([a,b,c,d,e,f])=>a===0 && b>10 && b<15 && c===50 && d===100 && e===50 && f===0;
                assert(slow(await pan()));
                await p.locator('.wash').evaluate(el=>el.style.animationDuration='1.2s');
                assert(!slow(await pan()),'fast alternating drift must not pass the same timing probe');
                await p.emulateMedia({reducedMotion:'reduce'});
                const pulse=flag=>p.locator('.idle').evaluate((el,flag)=>{
                  el.dataset.pulse=flag;return el.querySelector('svg').getAnimations().map(a=>a.animationName);
                },flag);
                assert.deepEqual(await pulse('false'),[]); assert.deepEqual(await pulse('true'),['idle-light']);
                await p.close();
              }
            } finally {await browser.close()}
          })().catch(err=>{console.error(err);process.exitCode=1});
        ''', markup=markup)

    @unittest.skipUnless(BROWSER, 'Set MEGAPACK_TEST_PLAYWRIGHT to an approved absolute package path')
    def test_held_cup_changes_view_not_action(self):
        self.assertTrue(Path(BROWSER).is_absolute())
        scene = blocks(guide('javascript-animation-characters'),'html')[0]
        run_js('''
          const {chromium}=require(process.env.MEGAPACK_TEST_PLAYWRIGHT);
          (async()=>{
            const browser=await chromium.launch({channel:'chrome',chromiumSandbox:true});
            try {
              for (const width of [320,1280]) {
                const page=await browser.newPage({offline:true,serviceWorkers:'block',viewport:{width,height:640}});
                await page.route('**/*',r=>r.abort()); await page.setContent(examples.scene);
                const canvas=page.locator('canvas'), first=await canvas.evaluate(el=>el.toDataURL());
                await page.getByRole('button',{name:'Poses',exact:true}).click();
                const scan=()=>canvas.evaluate(el=>[0,1,2].map(tile=>{
                  const pixels=el.getContext('2d').getImageData(tile*300,0,300,450).data;
                  let nose=0, count=0, top=450, bottom=0, red=0;
                  for(let i=0;i<pixels.length;i+=4) {
                    const x=i/4%300,y=Math.floor(i/1200);
                    if(pixels[i]===218 && pixels[i+1]===129 && pixels[i+2]===86) {nose+=x;count++}
                    if(pixels[i]===200 && pixels[i+1]===65 && pixels[i+2]===41) {
                      red++;top=Math.min(top,y);bottom=Math.max(bottom,y);
                    }
                  }
                  return {x:nose/count,top,bottom,red};
                }));
                const reads=tiles=>tiles.every(({red,top,bottom,x},i)=>red>1000 && top===tiles[0].top &&
                  bottom===tiles[0].bottom && Number.isFinite(x) && (!i || x-tiles[i-1].x>15));
                const actual=await scan();assert(reads(actual),JSON.stringify(actual));
                await page.evaluate(()=>{
                  const drawCook=window.cook;
                  window.cook=(x,y,k,pose)=>drawCook(x,y,k,{...pose,view:0}); window.sheet();
                  window.cook=drawCook;
                });
                assert(!reads(await scan()),'three copies of the front view must fail');
                await page.getByRole('button',{name:'Film',exact:true}).click();
                assert.equal(await canvas.evaluate(el=>el.toDataURL()),first);
                assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
                await page.close();
              }
            } finally {await browser.close()}
          })().catch(err=>{console.error(err);process.exitCode=1});
        ''', scene=scene)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Needs local FFmpeg and ffprobe')
    def test_portrait_timeline_with_silent_stand_ins(self):
        require_x264()
        # No score, voice, external take or filter execution from Markdown. Verify the exact mixer graph.
        mix = ('[1:a]asplit=2[v][key];[key]apad=whole_dur=12.5[k];'
               '[2:a]afade=t=in:d=1.2,afade=t=out:st=11:d=1.5,volume=0.5[b];'
               '[b][k]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[d];'
               '[v][d]amix=inputs=2:duration=longest:normalize=0[m]')
        self.assertIn(mix, guide('generative-illustration'))
        with tempfile.TemporaryDirectory() as work:
            def ff(*args):
                subprocess.run(['ffmpeg','-nostdin','-n','-v','error',*args],cwd=work,timeout=30,check=True)

            def streams(name):
                return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams',
                                 '-of','json',name],cwd=work,timeout=20))['streams']

            ff('-f','lavfi','-i','color=s=1080x1350:r=30','-frames:v','375','-c:v','libx264','-threads','2',
               '-preset','ultrafast','-crf','18','-pix_fmt','yuv420p','assembled.mp4')
            master, = streams('assembled.mp4')
            ff('-i','assembled.mp4','-f','lavfi','-i','anullsrc=r=48000:cl=mono:d=8',
               '-f','lavfi','-i','anullsrc=r=48000:cl=mono:d=12.5','-filter_complex',mix,
               '-map','0:v:0','-map','[m]','-c:v','copy','-c:a','aac','mixed.mp4')
            video, audio = streams('mixed.mp4')
            for stream in [master,video]:
                self.assertEqual([stream[k] for k in ('width','height','pix_fmt','nb_read_frames','avg_frame_rate')],
                                 [1080,1350,'yuv420p','375','30/1'])
                self.assertEqual(float(stream['duration']),12.5)
            self.assertEqual(audio['codec_type'],'audio')
            self.assertAlmostEqual(float(audio['duration']),12.5,delta=.025)
