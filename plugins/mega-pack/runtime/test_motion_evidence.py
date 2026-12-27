"""Exercise operator checks with controlled media and host doubles, never installed projects."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_motion_work import BROWSER, blocks, guide, run_js


def require_x264():
    encoders = subprocess.check_output(['ffmpeg', '-hide_banner', '-v', 'error', '-encoders'],
                                       text=True, timeout=10)
    entries = (line.split() for line in encoders.splitlines())
    if not any(len(row) > 1 and row[0].startswith('V') and row[1] == 'libx264' for row in entries):
        raise unittest.SkipTest('Local FFmpeg has no libx264 encoder')


class MotionEvidence(unittest.TestCase):
    def test_rig_probe_detects_replaced_keys_and_double_counting(self):
        rig = guide('after-effects-rigging')
        probe, = blocks(rig, 'jsx')
        slide, bounce = rig.split('### Repetition')[0].split('### One overshoot')
        run_js('''
          const vm=require('node:vm');
          class CompItem {}
          function property(name, fault) {
            const slide=name==='ADBE Position';
            if(!slide) assert.equal(name,'ADBE Scale');
            const at=t=>slide ? [40+30*Math.min(t,2),80] : Array(2).fill(60+20*Math.min(t,2));
            return {expressionEnabled:true, expressionError:'', valueAtTime(time,pre) {
              const value=at(time);
              if(pre) return value;
              const out=vm.runInNewContext(slide ? examples.slide : examples.bounce, {
                value,time,numKeys:2,key:n=>({time:2*(n-1)}),thisComp:{frameDuration:1/30},
                velocityAtTime:()=>[20,20],loopOut:()=>at(time%2)
              });
              if(slide && fault==='double' && time>2) return out.map((v,i)=>v+value[i]);
              if(!slide && fault==='offset') return out.map((v,i)=>v-value[i]);
              if(fault==='disabled') return value;
              return out;
            }};
          }
          function test(fault) {
            const comp=Object.assign(new CompItem(),{frameRate:30,duration:3,selectedLayers:[{
              property(id){assert.equal(id,'ADBE Transform Group');return {property:n=>property(n,fault)}}
            }]});
            let passed=false;
            vm.runInNewContext(examples.probe,{CompItem,app:{project:{activeItem:comp}},alert(){passed=true}});
            assert(passed);
          }
          test();
          for(const fault of ['double','offset','disabled']) assert.throws(()=>test(fault),/mismatch/);
        ''', probe=probe, slide='\n'.join(blocks(slide)), bounce='\n'.join(blocks(bounce)))

    def test_write_guard_fails_closed_and_never_changes_preferences(self):
        guard, = blocks(guide('after-effects-project').split('**Custom effect batch:**')[0], 'jsx')
        run_js('''
          const vm=require('node:vm');
          for(const flag of [0,1,2,'1',undefined,'throws']) {
            const calls=[];
            const preferences=new Proxy({}, {get(_,key){
              calls.push(key);
              return (section,name)=>{
                assert.equal(section,'Main Pref Section');
                assert.equal(name,'Pref_SCRIPTING_FILE_NETWORK_SECURITY');
                if(flag==='throws') throw Error('unknown build');
                return flag;
              };
            },set(){calls.push('mutation');return false}});
            const run=()=>vm.runInNewContext(examples.guard,{app:{preferences}});
            if(flag===1) run(); else assert.throws(run,/write/i);
            assert.deepEqual(calls,['getPrefAsLong']);
          }
        ''', guard=guard)

    def test_encoder_probe_distinguishes_optional_x264_from_tool_failure(self):
        rgb_only = ' V....D libx264rgb   libx264 H.264 RGB\n'
        with patch.object(subprocess, 'check_output', return_value=rgb_only):
            with self.assertRaisesRegex(unittest.SkipTest, 'libx264'):
                require_x264()
        with patch.object(subprocess, 'check_output', return_value=rgb_only+' V....D libx264 H.264\n'):
            require_x264()
        with patch.object(subprocess, 'check_output', side_effect=subprocess.CalledProcessError(1,'ffmpeg')):
            with self.assertRaises(subprocess.CalledProcessError):
                require_x264()

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Needs FFmpeg and ffprobe')
    def test_portrait_check_separates_probed_frames_from_operator_evidence(self):
        require_x264()
        # Two synthetic portrait frames, not an assertion that Adobe produced the encode.
        movie = subprocess.check_output([
            'ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=s=1080x1920:r=30',
            '-frames:v','2','-c:v','libx264','-pix_fmt','yuv420p','-movflags','frag_keyframe+empty_moov',
            '-f','mp4','pipe:1'], timeout=15)
        probe = json.loads(subprocess.check_output([
            'ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_streams',
            '-of','json','pipe:0'], input=movie, timeout=15))['streams'][0]
        self.check_portrait(probe)

    def test_portrait_contract_without_optional_encoder(self):
        self.check_portrait(dict(codec_name='h264', width=1080, height=1920, sample_aspect_ratio='1:1',
                                 field_order='progressive', avg_frame_rate='30/1', nb_read_frames='2'))

    def check_portrait(self, probe):
        source, = blocks(guide('after-effects'), 'python')
        final = dict(ae_major=22, native_h264=False, engine='AME', two_pass=True, review=False)
        review = dict(ae_major=23, native_h264=True, engine='RQ', two_pass=False, review=True)
        invalid_records = [dict(review, ae_major=22), dict(review, native_h264=False),
                           dict(review, review=False), dict(final, two_pass=False),
                           dict(final, two_pass=False, review='no')]
        invalid_streams = [dict(probe, **{field:value}) for field,value in [
            ('width',1920), ('height',1080), ('codec_name','prores'), ('sample_aspect_ratio','2:1'),
            ('field_order','tt'), ('avg_frame_rate','30000/1001'), ('nb_read_frames','1')]]
        cases = [(probe, final), (probe, review)] + [(probe, r) for r in invalid_records]
        cases.extend((s, final) for s in invalid_streams)
        fixture = '''
import json, sys
for stream, record in json.load(sys.stdin):
    try:
        print(check_reel(stream, 2, **record))
    except ValueError:
        print('rejected')
'''
        lines = subprocess.check_output([sys.executable,'-IB','-c',source+fixture],
                                        input=json.dumps(cases),text=True,timeout=10).splitlines()
        self.assertEqual(lines, [str(2/30)]*2 + ['rejected']*(len(cases)-2))

    def test_palette_issues_one_usable_ground_without_retinting_the_plate(self):
        converter, = blocks(guide('color-motion'))
        run_js(converter + '''
          const original=JSON.stringify(palette), locked=introTokens(), editable=introTokens('editable');
          assert.deepEqual(locked.background,{oklch:[.16,.02,264],hex:'#090d16'});
          assert.deepEqual(editable.background,{oklch:[.16,.015,190],hex:'#060f0f'});
          assert.equal(JSON.stringify(palette),original);
          const plate=Object.freeze([.21,.012,245]);
          assert.deepEqual(introTokens('locked',palette,plate).background.oklch,plate);
          assert.deepEqual(Object.keys(locked).sort(),['accent','background','primary','text']);
          for(const key of ['primary','accent','text']) assert.deepEqual(locked[key],editable[key]);
          // The original .08 swatch is already out of gamut. Retinting must not hide this.
          assert.equal(swatch(.16,.08,32),null);
          assert.throws(()=>introTokens('editable',[[.62,.08,170],[.8,.14,70],[.16,.08,32],[.96,0,82]]),/gamut/);
          assert.equal(swatch(.16,.03,32),'#180806');
          const custom=introTokens('editable',[[.62,.08,170],[.8,.14,70],[.16,.03,32],[.96,0,82]]);
          assert.deepEqual(custom.background.oklch,[.16,.02,170]);
          assert.deepEqual(custom.text.oklch,[.96,.005,170]);
          assert(contrast(custom.text.hex,custom.background.hex)>4.5);
          assert.throws(()=>introTokens('maybe'));
          assert.throws(()=>introTokens('editable',[[.9,.4,190],...palette.slice(1)]),/gamut/);
          assert.throws(()=>introTokens('editable',[...palette.slice(0,3),[.18,.01,190]]),/contrast/);
        ''')

    def test_closed_loader_keys_are_not_extra_encoded_frames(self):
        poses, = [s for s in blocks(guide('logo-animation')) if 'function idlePose' in s]
        run_js(poses + '''
          for(const fps of [0,1,1.99,241,Infinity]) {
            assert.throws(()=>loaderCycle(fps,false),RangeError);
            assert.throws(()=>loaderFrame(0,fps,false),RangeError);
          }
          for(const fps of [2,24,30,60000/1001,240]) {
            const n=2*Math.round(fps*1.4);
            for(const [reduce,opt,low] of [[false,false,.85],[true,false,1],[true,true,.96]]) {
              const {samples,endKey,duration}=loaderCycle(fps,reduce,opt);
              assert.equal(samples.length,n); assert.equal(duration,n/fps);
              assert.deepEqual(samples[0],endKey); assert.equal(samples[0].opacity,low);
              assert.equal(samples[n/2].opacity,1);
              for(const [i,p] of samples.entries()) {
                assert(p.opacity>=low && p.opacity<=1);
                if(reduce) assert.equal(p.turn,0);
                else assert(Math.abs((samples[(i+1)%n].turn-p.turn+1)%1-2/n)<1e-8);
              }
            }
          }
          const low=loaderCycle(2,false);
          assert.equal(low.samples.length,6);
          assert.equal(new Set(low.samples.slice(0,3).map(p=>p.turn)).size,3);
        ''')

    @unittest.skipUnless(BROWSER, 'Set MEGAPACK_TEST_PLAYWRIGHT to a trusted local package')
    def test_chrome_painted_drift_pause_and_opt_in_loader(self):
        self.assertTrue(Path(BROWSER).is_absolute())
        hero, logo = guide('color-motion'), guide('logo-animation')
        page = '\n'.join('<style>'+blocks(t,'css')[0]+'</style>'+blocks(t,'html')[0] for t in (hero,logo))
        poses, = [s for s in blocks(logo) if 'function idlePose' in s]
        run_js(poses + '''
          const {chromium}=require(process.env.MEGAPACK_TEST_PLAYWRIGHT);
          (async()=>{
            const browser=await chromium.launch({channel:'chrome',chromiumSandbox:true});
            try {
              for(const width of [320,1280]) {
                const p=await browser.newPage({offline:true,serviceWorkers:'block',viewport:{width,height:480},
                                              reducedMotion:'no-preference'});
                await p.route('**/*',route=>route.abort());
                await p.setContent(examples.page); await p.evaluate(()=>document.fonts.ready);
                const wash=p.locator('.wash'), button=wash.getByRole('button');
                assert.equal(await wash.evaluate(el=>el.getAnimations()[0].effect.getTiming().duration),12000);
                await button.focus(); await p.keyboard.press('Space');
                assert.equal(await wash.evaluate(el=>el.getAnimations()[0].playState),'paused');
                const paint=async ms=>{
                  await wash.evaluate((el,t)=>{el.getAnimations()[0].currentTime=t},ms);
                  return wash.screenshot();
                };
                const drift=async()=>!(await paint(0)).equals(await paint(12000));
                await button.evaluate(b=>b.getAnimations().forEach(a=>a.finish()));
                assert(await drift());
                await wash.evaluate(el=>el.style.backgroundSize='100% 100%');
                assert.equal(await drift(),false,'a gradient with no travel must fail the same paint check');
                await wash.evaluate(el=>el.style.removeProperty('background-size'));
                assert(await drift());
                // Stop on the return leg. The button changes under reduce, so compare only the wash.
                const box=await wash.boundingBox();
                const strip=()=>p.screenshot({clip:{...box,height:48}});
                await paint(17500);
                const held=await strip();
                for (const reducedMotion of ['reduce','no-preference']) {
                  await p.emulateMedia({reducedMotion});
                  await p.waitForFunction(reduce=>document.querySelector('.action').disabled===reduce,
                                          reducedMotion==='reduce');
                  assert(held.equals(await strip()),'paused gradient jumped across preference change');
                  assert.deepEqual(await wash.evaluate(el=>{
                    const [a]=el.getAnimations();return [a.playState,Math.round(a.currentTime)];
                  }),['paused',17500]);
                }
                const position=()=>wash.evaluate(el=>parseFloat(getComputedStyle(el).backgroundPositionX));
                const heldX=await position();
                await button.click();
                await p.waitForFunction(()=>document.querySelector('.wash').getAnimations()[0].currentTime>17600,
                                        null,{timeout:2000});
                assert.equal(await wash.evaluate(el=>el.getAnimations()[0].playState),'running');
                assert((await position())<heldX,'resume must keep moving toward the start');
                const sample=async reduced=>{
                  const values=await p.locator('.idle svg').evaluate(el=>Array.from({length:85},(_,i)=>{
                    for(const a of el.getAnimations()){a.pause();a.currentTime=i*1000/30}
                    const style=getComputedStyle(el);
                    return [+style.opacity,style.transform];
                  }));
                  for(const [i,[opacity,transform]] of values.entries()) {
                    assert(Math.abs(opacity-loaderFrame(i,30,reduced,true).opacity)<1e-5,`${i}: ${opacity}`);
                    if(reduced) assert.equal(transform,'none');
                  }
                };
                await sample(false); await p.emulateMedia({reducedMotion:'reduce'});
                assert.deepEqual(await wash.evaluate(el=>el.getAnimations().map(a=>a.playState)),['paused']);
                assert.equal(await p.locator('.idle svg').evaluate(el=>el.getAnimations().length),0);
                await p.getByRole('checkbox',{name:'Allow gentle pulse'}).check();
                await sample(true);
                await p.getByRole('checkbox',{name:'Stop animation'}).check();
                assert.equal(await p.locator('.idle svg').evaluate(el=>el.getAnimations().length),0);
                assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
                await p.close();
              }
            } finally {await browser.close()}
          })().catch(e=>{console.error(e);process.exitCode=1});
        ''', page=page)
