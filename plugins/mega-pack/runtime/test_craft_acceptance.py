"""Offline operator exercises. No installed source skills, project material or provider calls."""
from array import array
import base64
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_art_evidence import BIRD, TOOL
from test_motion_evidence import require_x264
from test_motion_work import BROWSER, blocks, guide, run_js


MEDIA = TOOL.parents[1]
CHROME = unittest.skipUnless(BROWSER, 'Set MEGAPACK_TEST_PLAYWRIGHT to an approved absolute package path')


class CraftAcceptance(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = {'PATH': os.environ['PATH'], 'TMPDIR': folder.name, 'HOME': folder.name}

    def command(self, *args, ok=True, browser=False):
        env = self.env.copy()
        if browser:
            self.assertTrue(Path(BROWSER).is_absolute())
            env.update(MEGAPACK_PLAYWRIGHT=BROWSER, MEGAPACK_TRUST_PAGE='1')
        p = subprocess.run(args, cwd=self.root, env=env, capture_output=True, text=True, timeout=60)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
        else:
            self.assertNotEqual(p.returncode, 0, args)
        return p

    def test_review_is_bound_to_the_art_and_removal_choice(self):
        bird = self.root / 'art.svg'
        bird.write_text(BIRD)
        review = (sys.executable, '-IB', TOOL, 'review', 'art.svg', 'review.svg', '--remove', '0')
        for flags in [(), ('--a',), ('--authorized', '--remove', '2')]:
            self.command(*review, *flags, ok=False)
            self.assertFalse((self.root / 'review.svg').exists())
        receipt = json.loads(self.command(*review, '--authorized').stdout)
        self.assertEqual(receipt['remove'], [0])
        self.assertEqual((self.root / 'review.svg').stat().st_mode & 0o777, 0o600)
        strip = (sys.executable, '-IB', TOOL, 'strip', 'art.svg', 'cut.svg', '--review', receipt['review'])
        # Another white candidate, an extra selection, or even the same index on a changed drawing is stale.
        for match, indices in [(BIRD, ['1']), (BIRD, ['0', '3']),
                               (BIRD.replace('cx="96"', 'cx="97"'), ['0'])]:
            bird.write_text(match)
            args = [s for i in indices for s in ('--remove', i)]
            self.assertIn('review', self.command(*strip, *args, ok=False).stderr.lower())
            self.assertFalse((self.root / 'cut.svg').exists())
        bird.write_text(BIRD)
        self.command(*strip, '--remove', '0')
        self.assertEqual(bird.read_text(), BIRD)
        self.assertNotIn('fill="white"', (self.root / 'cut.svg').read_text())
        self.assertIn('id="canopy"', (self.root / 'cut.svg').read_text())
        for size in ['width="50%" height="100%"', 'width="20"', 'width="0" height="40"']:
            bird.write_text(BIRD.replace('viewBox=', size + ' viewBox='))
            refused = self.command(sys.executable, '-IB', TOOL, 'review', 'art.svg', 'ambiguous.svg',
                                   '--authorized', '--remove', '0', ok=False)
            self.assertIn('width and height', refused.stderr)
            self.assertFalse((self.root / 'ambiguous.svg').exists())

    @CHROME
    def test_proof_pixels_distinguish_backing_canopy_and_glint(self):
        # A transformed group is important: isolating a shape must not drop its ancestors.
        grouped = BIRD.replace('<path id=', '<g transform="translate(-4 3)"><path id=').replace('</svg>', '</g></svg>')
        (self.root / 'art.svg').write_text(grouped)
        sheets = []
        for index in [0, 1, 3]:
            name = f'option-{index}.svg'
            self.command(sys.executable, '-IB', TOOL, 'review', 'art.svg', name, '--authorized', '--remove', str(index))
            sheets.append(base64.b64encode((self.root / name).read_bytes()).decode())
        # Render the actual output separately. A square viewBox need not mean a square image.
        pairs = []
        for mode in ('none', 'xMidYMid meet', 'xMaxYMin slice'):
            art = (f'<svg xmlns="http://www.w3.org/2000/svg" width="240px" height="120" '
                   f'viewBox="0 0 100 100" preserveAspectRatio="{mode}">'
                   '<rect width="100" height="100" fill="white"/>'
                   '<rect x="20" y="10" width="60" height="30" fill="#152f37"/>'
                   '<rect x="10" y="80" width="20" height="10" fill="#f8f8f2"/></svg>')
            (self.root / 'art.svg').write_text(art)
            i = len(pairs)
            files = [f'review-{i}.svg', f'cut-{i}.svg']
            receipt = json.loads(self.command(sys.executable, '-IB', TOOL, 'review', 'art.svg', files[0],
                                              '--authorized', '--remove', '0').stdout)
            self.command(sys.executable, '-IB', TOOL, 'strip', 'art.svg', files[1], '--remove', '0',
                         '--review', receipt['review'])
            pairs.append([base64.b64encode((self.root / name).read_bytes()).decode() for name in files])
        run_js('''
          const {chromium}=require(process.env.MEGAPACK_TEST_PLAYWRIGHT);
          (async()=>{
            const browser=await chromium.launch({channel:'chrome',chromiumSandbox:true});
            try {
              const page=await browser.newPage({offline:true,serviceWorkers:'block'});
              await page.route('**/*',r=>r.abort());
              const mismatches=await page.evaluate(async pairs=>{
                const c=document.createElement('canvas'); c.width=1160; c.height=376;
                const ctx=c.getContext('2d',{willReadFrequently:true});
                return Promise.all(pairs.map(async pair=>{
                  const [sheet,cut]=await Promise.all(pair.map(async data=>{
                    const image=new Image(); image.src='data:image/svg+xml;base64,'+data;
                    await image.decode(); return image;
                  }));
                  ctx.drawImage(sheet,0,0);
                  const panel=ctx.getImageData(400,56,360,300).data;
                  ctx.fillStyle='#6a7d87'; ctx.fillRect(0,0,360,300);
                  const scale=Math.min(360/cut.naturalWidth,300/cut.naturalHeight);
                  const w=scale*cut.naturalWidth,h=scale*cut.naturalHeight;
                  ctx.drawImage(cut,(360-w)/2,(300-h)/2,w,h);
                  const independent=ctx.getImageData(0,0,360,300).data;
                  let changed=0;
                  for(let i=0;i<panel.length;i+=4) if(panel[i]!==independent[i] || panel[i+1]!==independent[i+1]
                      || panel[i+2]!==independent[i+2] || panel[i+3]!==independent[i+3]) changed++;
                  return changed;
                }));
              },examples.pairs);
              assert.deepEqual(mismatches,[0,0,0],'review vs rendered cutout: '+mismatches);
              for(const width of [320,1160]) {
                await page.setViewportSize({width,height:500});
                const panels=await page.evaluate(async sheets=>{
                  const c=document.createElement('canvas'); c.width=1160; c.height=376;
                  const ctx=c.getContext('2d',{willReadFrequently:true});
                  const result=[];
                  for(const svg of sheets) {
                    const img=new Image(); img.src='data:image/svg+xml;base64,'+svg;
                    img.style.width='100%'; document.body.replaceChildren(img); await img.decode();
                    if(document.documentElement.scrollWidth>innerWidth) throw Error('overflow');
                    ctx.drawImage(img,0,0);
                    const sample=(column,x,y)=>Array.from(ctx.getImageData(20+380*column+x*3,56+y*3,1,1).data);
                    result.push([0,1,2].map(col=>[sample(col,9,92), sample(col,56,27),
                                                         sample(col,92,46), sample(col,62,69)]));
                  }
                  return result;
                },examples.sheets);
                const paper=[255,255,255,255], canopy=[248,248,242,255], bird=[21,47,55,255];
                const [original,cut,removed]=panels[0];
                assert.deepEqual(original,[paper,canopy,paper,bird]);
                assert.deepEqual(cut.slice(1),original.slice(1)); assert.notDeepEqual(cut[0],paper);
                assert.deepEqual(removed,Array(4).fill(paper));
                // In isolation the canopy reaches behind the glint; the full bird paints over it.
                assert.deepEqual(panels[1][2],[cut[0],canopy,canopy,cut[0]]);
                assert.deepEqual(panels[2][2],[cut[0],cut[0],paper,cut[0]]);
                // Deleting the large pale path or eye glint cannot pass the same silhouette check.
                const correct=([,panel])=>JSON.stringify(panel)===JSON.stringify([cut[0],canopy,paper,bird]);
                assert.deepEqual(panels.map(correct),[true,false,false]);
              }
            } finally {await browser.close()}
          })().catch(e=>{console.error(e);process.exitCode=1});
        ''', sheets=sheets, pairs=pairs)

    def seek(self, markup, *args, ok=True):
        (self.root / 'study.html').write_text('<!doctype html><meta charset="utf-8">' + markup)
        p = self.command('node', MEDIA / 'seek.mjs', 'study.html', *args, browser=True, ok=ok)
        return [json.loads(row) for row in p.stdout.splitlines()]

    @CHROME
    def test_composite_contrast_catches_a_fade_between_readable_holds(self):
        converter, = blocks(guide('color-motion'))
        template = '<canvas width="160" height="80"></canvas><script>' + converter + '''
          const t=+new URL(location.href).searchParams.get('t');
          const ctx=document.querySelector('canvas').getContext('2d');
          const colors=introTokens('MODE');
          ctx.fillStyle=colors.background.hex; ctx.fillRect(0,0,160,80);
          ctx.fillStyle=colors.primary.hex; ctx.fillRect(135,0,25,80);
          ctx.globalAlpha=t===7.5 ? FADE : 1;
          ctx.fillStyle=colors.text.hex; ctx.fillRect(0,0,80,80); window.__ready=true;
        </script>'''
        args = ('0', '7.5', '15', '--contrast=32,32:120,32:4.5', '--chroma=156,32:0.09')
        bad = self.seek(template.replace('MODE', 'locked').replace('FADE', '.20'), *args, ok=False)
        self.assertEqual([r['seconds'] for r in bad], [0, 7.5, 15])
        self.assertEqual([r['checks'][0]['pass'] for r in bad], [True, False, True])
        self.assertEqual(bad[0]['checks'][0]['colors'], ['#ecf4f3', '#090d16'])
        self.assertLess(bad[1]['checks'][0]['value'], 2)
        self.assertFalse(list(self.root.glob('frame-*.png')))
        good = self.seek(template.replace('MODE', 'editable').replace('FADE', '.90'), *args)
        checks = [r['checks'][0] for r in good]
        self.assertAlmostEqual(good[1]['checks'][1]['value'], .10, delta=.002)
        self.assertEqual(checks[2]['colors'], ['#ecf4f3', '#060f0f'])
        self.assertTrue(all(r['value'] > 12 for r in checks))
        self.assertGreater(checks[0]['value'], checks[1]['value'])
        self.assertEqual(len(list(self.root.glob('frame-*.png'))), 3)

    @CHROME
    def test_gradient_midpoint_is_painted_not_just_declared(self):
        doc = guide('color-motion')
        # Fixed box: at the middle of either leg the gradient midpoint is at its centre.
        css, = blocks(doc, 'css')
        study = '<style>' + css + 'body{margin:0}.wash{width:800px;height:300px}</style>' + blocks(doc, 'html')[0] + '''
          <script>
          const a=document.querySelector('.wash').getAnimations()[0]; a.pause();
          a.currentTime=1000*Number(new URL(location.href).searchParams.get('t'));
          window.__ready=true;
          </script>'''
        sample = '--chroma=416,166:0.09'
        muddy = self.seek(study.replace('in oklch shorter hue', 'in srgb'), '6', sample, ok=False)
        self.assertLess(muddy[0]['checks'][0]['value'], .04)
        self.assertFalse(list(self.root.glob('frame-*.png')))
        actual = self.seek(study, '0', '6', '12', '18', '24', sample)
        results = [r['checks'][0] for r in actual]
        self.assertTrue(all(c['pass'] and c['value'] > .09 for c in results))
        self.assertEqual(results[0], results[-1])
        self.assertEqual(results[1], results[3])
        self.assertEqual(len({r['colors'][0] for r in results}), 3)

    def test_bad_probe_never_opens_the_page(self):
        (self.root / 'study.html').write_text('<!doctype html>')
        for probe in ['--contrast=0,0:2,2:NaN', '--contrast=1,1:2,2:0', '--contrast=1,1:1,1:4.5',
                      '--chroma=0,0:0', '--chroma=-1,1:0.12', '--chroma=4,0:Infinity', '--chroma=1,2']:
            result = self.command('node', MEDIA / 'seek.mjs', 'study.html', '0', probe, ok=False)
            self.assertIn('Invalid color probe', result.stderr)
            self.assertNotIn('Inspect the page', result.stderr)
        self.assertFalse(list(self.root.glob('frame-*')))

    @CHROME
    def test_raised_cup_stays_gripped_through_lift_and_turn(self):
        scene = blocks(guide('javascript-animation-characters'), 'html')[0]
        run_js('''
          const {chromium}=require(process.env.MEGAPACK_TEST_PLAYWRIGHT);
          (async()=>{
            const browser=await chromium.launch({channel:'chrome',chromiumSandbox:true});
            try {
              const page=await browser.newPage({offline:true,serviceWorkers:'block',viewport:{width:320,height:640}});
              await page.route('**/*',r=>r.abort()); await page.setContent(examples.scene);
              const probe=await page.evaluate(()=>{
                const ctx=document.querySelector('canvas').getContext('2d');
                const actor=window.cook, ellipse=window.oval;
                let pose;
                window.cook=(x,y,k,options)=>{pose={x,y,k,...options};actor(x,y,k,options)};
                function inspect(frame) {
                  window.draw(frame);
                  const {x,y,k,view,reach}=pose;
                  const pixel=(u,v)=>Array.from(ctx.getImageData(x+k*u,y+k*v,1,1).data).slice(0,3).join(',');
                  const palm=[95+12*view,-52-63*reach];
                  const grip=(u,v)=>pixel(palm[0]+u,palm[1]+v);
                  const skin='239,169,110', ink='53,57,51', cup='200,65,41';
                  // The handle runs under the thumb at (7,-5), and emerges again below it.
                  const held=grip(7,-5)===skin && grip(7,4)===cup && grip(29,1)===cup &&
                             grip(42,-17)===ink && grip(-7,0)===skin;
                  const head=pixel(-95,-225)===ink && pixel(0,-121)===skin;
                  return {held,head,view,y:y+k*palm[1]};
                }
                const film=Array.from({length:180},(_,i)=>inspect(i));
                window.oval=(x,y,...rest)=>{if(x!==7||y!==-5)ellipse(x,y,...rest)};
                const noThumb=inspect(105);
                window.oval=(x,y,...rest)=>{if(x!==-70||y!==-226)ellipse(x,y,...rest)};
                const noBun=inspect(105);
                window.oval=ellipse;
                return {film,noThumb,noBun,again:inspect(105)};
              });
              const {film,noThumb,noBun,again}=probe;
              assert.deepEqual(film.filter(p=>!p.held || !p.head).slice(0,2),[]);
              assert.deepEqual([film[0].view,film[105].view,film[165].view],[0,.55,1]);
              assert(film[60].y-film[105].y>70 && film[165].y-film[120].y>38);
              assert.equal(film[105].y,film[119].y); assert.deepEqual(again,film[105]);
              assert(!noThumb.held && noThumb.head && !noBun.head && noBun.held);
            } finally {await browser.close()}
          })().catch(e=>{console.error(e);process.exitCode=1});
        ''', scene=scene)

    def ff(self, *args):
        return subprocess.check_output(['ffmpeg', '-nostdin', '-n', '-v', 'error', *args],
                                       cwd=self.root, env=self.env, timeout=60)

    def import_take(self, source):
        # Synthesize only test signals. Fragment *inside* base64 quartets as a saved SSE capture can.
        mp3 = self.ff('-f', 'lavfi', '-i', source, '-f', 'mp3', 'pipe:1')
        encoded = base64.b64encode(mp3).decode()
        events = [{'index': 0, 'delta': {'audio': {'data': p}}} for p in (encoded[:7], encoded[7:103], encoded[103:])]
        events.append({'index': 0, 'delta': {}, 'finish_reason': 'stop'})
        body = ''.join('data: ' + json.dumps({'id': 'fixture', 'choices': [event]}) + '\n\n' for event in events)
        capture = self.root / 'take.sse'
        capture.write_text(body)
        run = ('node', MEDIA / 'soundtrack/scripts/import-audio.mjs', 'take.sse', 'take.mp3')
        self.command(*run, '--authorized', ok=False)  # No terminal event.
        capture.write_text(body + 'data: [DONE]\n\n')
        self.command(*run, ok=False)  # A well-formed capture isn't consent.
        self.assertFalse((self.root / 'take.mp3').exists())
        self.command(*run, '--authorized')
        self.assertEqual((self.root / 'take.mp3').read_bytes(), mp3)

    def streams(self, file):
        return json.loads(self.command('ffprobe', '-v', 'error', '-protocol_whitelist', 'file', '-count_frames',
                                       '-show_streams', '-of', 'json', file).stdout)['streams']

    def audio(self, file):
        data = self.ff('-protocol_whitelist', 'file', '-i', file, '-map', '0:a', '-ac', '1', '-ar', '8000',
                       '-f', 's16le', 'pipe:1')
        samples = array('h', data)
        if sys.byteorder != 'little':
            samples.byteswap()
        return samples

    @staticmethod
    def rms(samples, start):
        i = round(start*8000)
        return math.sqrt(sum(v*v for v in samples[i:i+800])/800)

    @CHROME
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Needs local FFmpeg and ffprobe')
    def test_dots_to_numbered_portrait_and_saved_audio_mix(self):
        require_x264()
        self.command(sys.executable, '-IB', TOOL, 'compounding', 'scene.html')
        self.command('node', MEDIA / 'javascript-animation/scripts/render.mjs', 'scene.html', 'frames', '--pngs', browser=True)
        files = sorted((self.root / 'frames').iterdir())
        self.assertEqual([p.name for p in files], [f'{i:06d}.png' for i in range(375)])
        self.assertNotEqual(files[0].read_bytes(), files[270].read_bytes())
        self.assertEqual(files[270].read_bytes(), files[299].read_bytes())
        self.assertNotEqual(files[299].read_bytes(), files[374].read_bytes())
        self.ff('-framerate', '30', '-start_number', '0', '-protocol_whitelist', 'file', '-i', 'frames/%06d.png',
                '-frames:v', '375', '-c:v', 'libx264', '-threads', '2', '-crf', '18', '-pix_fmt', 'yuv420p', 'master.mp4')
        master, = self.streams('master.mp4')
        self.import_take('anoisesrc=r=48000:d=14:a=0.08:s=35')
        self.ff('-i', 'take.mp3', '-af', 'atrim=duration=12.5,asetpts=PTS-STARTPTS', '-ar', '48000', 'bed.wav')
        self.ff('-f', 'lavfi', '-i', 'anoisesrc=r=48000:d=8:c=pink:a=0.25:s=8', 'voice.wav')
        graph = ('[1:a]asplit=2[v][key];[key]apad=whole_dur=12.5[k];'
                 '[2:a]afade=t=in:d=1.2,afade=t=out:st=11:d=1.5,volume=0.5[b];'
                 '[b][k]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[d];'
                 '[v][d]amix=inputs=2:duration=longest:normalize=0[m]')
        self.assertIn(graph, guide('generative-illustration'))
        self.ff('-i', 'master.mp4', '-i', 'voice.wav', '-i', 'bed.wav', '-filter_complex', graph,
                '-map', '0:v:0', '-map', '[m]', '-c:v', 'copy', '-c:a', 'aac', 'mixed.mp4')
        video, audio = self.streams('mixed.mp4')

        def check_picture(stream):
            self.assertEqual([stream[k] for k in ('width','height','pix_fmt','nb_read_frames','avg_frame_rate')],
                             [1080, 1350, 'yuv420p', '375', '30/1'])
            self.assertEqual(float(stream['duration']), 12.5)
            self.assertEqual(stream['codec_name'], 'h264')

        for stream in [master, video]:
            check_picture(stream)
        # Same MP4 container, dimensions, pixel format and timeline; different video codec.
        self.ff('-f', 'lavfi', '-i', 'color=s=1080x1350:r=30', '-frames:v', '375', '-c:v', 'mpeg4',
                '-threads', '2', '-pix_fmt', 'yuv420p', 'wrong.mp4')
        wrong, = self.streams('wrong.mp4')
        self.assertEqual(wrong['codec_name'], 'mpeg4')
        with self.assertRaisesRegex(AssertionError, 'h264'):
            check_picture(wrong)
        self.assertEqual((audio['codec_type'], audio['sample_rate']), ('audio', '48000'))
        self.assertAlmostEqual(float(audio['duration']), 12.5, delta=.025)
        mixed = self.audio('mixed.mp4')
        for source, second, gain in [('voice.wav', 2, 1), ('bed.wav', 10, .5)]:
            start = second * 8000
            x = self.audio(source)[start:start+8000]
            y = mixed[start:start+8000]
            # Projection proves the right signal is present, with the expected gain AND timing.
            self.assertAlmostEqual(sum(a*b for a,b in zip(x,y))/sum(a*a for a in x), gain, delta=.1)
        self.assertLess(self.rms(mixed, 12.4), self.rms(mixed, 10)/8)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Needs local FFmpeg and ffprobe')
    def test_measured_recut_moves_the_picture_not_the_sound(self):
        # Single isolated calibration step deliberately 250 ms later than the planned 6 s hit.
        self.import_take(r'aevalsrc=0.10*sin(2*PI*1000*t)*(1+2*between(t\,6.25\,6.27)):s=48000:d=41')
        graph = '[1:a:0]atrim=duration=40,asetpts=PTS-STARTPTS,afade=t=in:d=1,afade=t=out:st=38.5:d=1.5,volume=0.8[bed]'
        self.assertIn(graph, guide('soundtrack'))
        sync = ('node', MEDIA / 'soundtrack/scripts/sync-check.mjs')

        def render(cut, stem, expect):
            picture, final = stem + '-picture.mp4', stem + '.mp4'
            self.ff('-f', 'lavfi', '-i', 'color=black:s=64x64:r=20:d=40', '-vf',
                    f"drawbox=color=white:t=fill:enable='gte(n,{cut})'", '-c:v', 'mpeg4', picture)
            self.ff('-i', picture, '-i', 'take.mp3', '-filter_complex', graph, '-map', '0:v:0', '-map', '[bed]',
                    '-c:v', 'copy', '-c:a', 'aac', '-shortest', final)
            stream, audio = self.streams(final)
            self.assertEqual(stream['nb_read_frames'], '800')
            self.assertAlmostEqual(float(audio['duration']), 40, delta=.05)
            for name in [picture, final]:
                raw = self.ff('-i', name, '-map', '0:v', '-vf', 'scale=1:1,format=gray', '-f', 'rawvideo', 'pipe:1')
                self.assertEqual([v > 128 for v in raw], [i >= cut for i in range(800)])
            cue = stem + '.json'
            (self.root / cue).write_text(json.dumps([cut / 20]))
            for args in [(), ('--cues-file', cue)]:
                check = self.command(*sync, final, *args, ok=expect)
                self.assertIn('1/1 visual events' if expect else 'OFF-BEAT', check.stdout)
            return check.stdout

        before = render(120, 'early', False)
        onset = float(re.search(r'cue\s+6\.00s\s+([0-9.]+)s', before)[1])
        self.assertAlmostEqual(onset, 6.25, delta=.05)
        render(round(20*onset), 'revised', True)
        packets = [self.ff('-i', name, '-map', '0:a', '-c:a', 'copy', '-f', 'data', 'pipe:1')
                   for name in ['early.mp4', 'revised.mp4']]
        self.assertEqual(*packets)
        pcm = self.audio('revised.mp4')
        self.assertAlmostEqual(self.rms(pcm, 10)/self.rms(self.audio('take.mp3'), 10), .8, delta=.06)
        self.assertLess(max(self.rms(pcm, 0), self.rms(pcm, 39.9)), self.rms(pcm, 10)/8)
