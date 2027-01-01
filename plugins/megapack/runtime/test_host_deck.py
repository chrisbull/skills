"""Offline host work, not new capabilities of the passive page or still assembler."""
from array import array
from datetime import datetime, timedelta
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from xml.etree import ElementTree as ET

from test_host_process import fixture_run


KIT = Path(__file__).resolve().parents[1] / 'toolkit/visual'
PLAYWRIGHT = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')


class HostDeck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.env = dict(HOME=tmp.name, TMPDIR=tmp.name, PATH=os.environ['PATH'], TZ='UTC')
        self.kit = self.cwd / 'installed/toolkit/visual'
        self.kit.mkdir(parents=True)
        for name in ('render.py', 'movie.py'):
            shutil.copyfile(KIT / name, self.kit / name)

    def call(self, *args, data=None, cwd=None, **env):
        return fixture_run(args, data=data, cwd=cwd or self.cwd, env={**self.env, **env},
                           timeout=60, check=True).stdout

    def render(self, name, body):
        src = (f'<!DOCTYPE html><html lang="en" data-register="paper"><head><title>{name}</title>'
               f'</head><body><main>{body}</main></body></html>')
        self.call(sys.executable, '-IB', self.kit / 'render.py', name + '.html', data=src.encode())
        return (self.cwd / (name + '.html')).read_bytes()

    @unittest.skipUnless(shutil.which('git'), 'requires local Git')
    def test_two_week_recap_from_local_history_and_dirty_tree(self):
        repo = self.cwd / 'fixture'
        repo.mkdir()
        self.env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL='',
                        GIT_AUTHOR_NAME='Fixture', GIT_AUTHOR_EMAIL='test@example.invalid',
                        GIT_COMMITTER_NAME='Fixture', GIT_COMMITTER_EMAIL='test@example.invalid')

        def git(*args, **env):
            return self.call('git', *args, cwd=repo, **env).decode().rstrip()

        def commit(when, path, text):
            (repo / path).write_text(text + '\n')
            git('add', '.')
            git('commit', '-qm', 'Edit ' + path, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
            return git('rev-parse', '--short', 'HEAD')

        git('init', '-q', '-b', 'main', '--template=')
        (repo / 'Makefile').write_text('check:\n\tpython3 -m unittest\n')
        (repo / 'router.py').write_text('unknown = "retry"\n')
        old = commit('2026-02-28T23:59:59Z', 'README.md', 'Route incoming jobs & retry failures.')
        first = commit('2026-03-01T00:00:00Z', 'queue.py', 'retries = 5')
        second = commit('2026-03-10T12:00:00Z', 'queue.py', 'retries = 2')
        (repo / 'CHANGELOG.md').write_text('Retries are capped. Unknown routes now stop.\n')
        last = commit('2026-03-15T00:00:00Z', 'router.py', 'unknown = "stop"')
        for branch in ('audit', 'limits'):
            tip = git('commit-tree', 'HEAD^{tree}', '-p', 'HEAD', '-m', branch)
            git('branch', branch, tip)
        (repo / 'README.md').write_text('Unreviewed rewrite')
        (repo / 'queue.py').write_text('retries = 3')
        git('add', 'queue.py')
        (repo / 'queue.py').write_text('retries = 4')
        (repo / 'todo.txt').write_text('Draft only')

        # Read the pinned tree, not the dirty README or an executed build script.
        tip = git('rev-parse', '--verify', 'HEAD')
        docs = ''
        for path, line in [('README.md', 1), ('CHANGELOG.md', 1), ('Makefile', 2)]:
            value = git('show', f'{tip}:{path}').splitlines()[line - 1].strip()
            docs += f'<p>{escape(value)} <cite>{path}:{line}</cite></p>'
        status = git('status', '--short', '--branch', '--untracked-files=all')
        dirty = status.splitlines()[1:]
        tips = git('branch', '--no-merged', 'main', '--format=%(refname:short)').splitlines()
        end = datetime.fromisoformat('2026-03-15T00:00:00+00:00')
        start = end - timedelta(weeks=2)
        themes = {'queue.py': 'Retries', 'router.py': 'Routing'}
        changes = {}
        # Full walk also works with Git versions predating --since-as-filter.
        for row in git('log', tip, '--date=iso-strict-local', '--format=%h %cd').splitlines():
            sha, date = row.split()
            if start <= datetime.fromisoformat(date) <= end:
                for path in git('show', '--format=', '--name-only', sha, '--', '*.py').splitlines():
                    changes.setdefault(path, []).append(sha)
        bars = ''.join(f'<ve-bar label="{themes[path]}" value="{len(ids)}"></ve-bar>'
                       for path, ids in sorted(changes.items()))
        refs = ''.join(f'<p>{themes[path]}: {escape(path)} <cite>git show --name-only {" ".join(ids)}</cite></p>'
                       for path, ids in sorted(changes.items()))
        html = self.render('recap', f'''<h1>Two weeks in {repo.name}</h1>
            <p>{start.isoformat()} to {end.isoformat()} inclusive. <cite>git log {tip}</cite></p>
            {docs}<p>Build command only, not run.</p>
            <section><h2>Current state</h2><p>{len(dirty)} uncommitted files <cite>git status --short --branch</cite></p>
            <pre>{escape(status)}</pre>
            <p>{len(tips)} unmerged local tips: {escape(', '.join(tips))}. Reviews unknown.
            <cite>git branch --no-merged main</cite></p></section>
            <h2>Hot spots</h2><p>Hot: router <cite>brief</cite></p>
            <h2>Recent activity</h2><figure><ve-bars max="{max(map(len, changes.values()))}">{bars}</ve-bars>
            <figcaption>Commits by module, not risk. <cite>git log and git show</cite></figcaption></figure>{refs}''')
        main = ET.fromstring(re.search(rb'<main>.*?</main>', html, re.S)[0])
        claims = {p.findtext('cite'): p.text.strip() for p in main.iter('p') if p.find('cite') is not None}
        self.assertEqual(claims, {f'git log {tip}': '2026-03-01T00:00:00+00:00 to 2026-03-15T00:00:00+00:00 inclusive.',
            'README.md:1': 'Route incoming jobs & retry failures.', 'Makefile:2': 'python3 -m unittest',
            'CHANGELOG.md:1': 'Retries are capped. Unknown routes now stop.', 'brief': 'Hot: router',
            'git status --short --branch': '3 uncommitted files',
            'git branch --no-merged main': '2 unmerged local tips: audit, limits. Reviews unknown.',
            f'git show --name-only {second} {first}': 'Retries: queue.py',
            f'git show --name-only {last}': 'Routing: router.py'})
        self.assertEqual(main.findtext('section/pre'), '## main\n M README.md\nMM queue.py\n?? todo.txt')
        self.assertEqual([(b.text, b.find('meter').get('value')) for b in main.iter('label')],
                         [('Retries', '2'), ('Routing', '1')])
        self.assertNotRegex(html.decode(), old + '|Unreviewed rewrite')

    @unittest.skipUnless(sys.platform == 'darwin' and Path('/usr/bin/say').is_file(), 'requires macOS say')
    def test_finished_html_and_decoded_narrated_slide_movie(self):
        if not PLAYWRIGHT or not Path(PLAYWRIGHT).is_absolute() or not Path(PLAYWRIGHT).is_dir():
            self.skipTest('requires an approved absolute Playwright directory')
        if not all(map(shutil.which, ('node', 'ffmpeg', 'ffprobe'))):
            self.skipTest('requires Node, FFmpeg and ffprobe')
        if not Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome').is_file():
            self.skipTest('requires local Chrome')
        encoders = self.call('ffmpeg', '-hide_banner', '-encoders')
        if not all(codec in encoders for codec in (b' libx264 ', b' aac ')):
            self.skipTest('requires FFmpeg H.264 and AAC encoders')
        lines = ['High water hides the rocks.', 'As the tide falls, the rocks appear.']
        deck = ''.join(f'''<section class="slide statement" id="s{i}"><h{i+1}>{title}</h{i+1}>
            <svg width="250" height="80" viewBox="0 0 250 80" role="img" aria-label="{title}">
            <path d="M60 80 L105 32 L143 59 L178 48 L205 80 Z" fill="#843822"></path>
            <rect y="{level}" width="250" height="{80-level}" fill="#155567"></rect></svg>
            <p aria-label="Caption and narration">{lines[i]}</p><a href="#s{1-i}">{link}</a></section>'''
            for i, (title, level, link) in enumerate([('High tide', 20, 'Next'), ('Low tide', 68, 'Back')]))
        approved = self.render('tides', deck)
        # Capture the finished HTML itself, not a replacement illustration or a seek demo.
        js = r'''
const assert = require('node:assert/strict');
(async () => {
  const browser = await require(process.argv[1]).chromium.launch({channel:'chrome',chromiumSandbox:true,handleSIGTERM:true});
  try {
    const page = await browser.newPage({offline:true,serviceWorkers:'block',javaScriptEnabled:false,deviceScaleFactor:2});
    await page.goto(require('node:url').pathToFileURL('tides.html').href);
    const lines = JSON.parse(process.argv[2]);
    for (const width of [320,1280,640]) {
      await page.setViewportSize({width,height:width===640?360:720});
      await page.evaluate(() => document.fonts.ready);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth),width);
      for (const i of [0,1]) {
        const slide = page.locator('#s'+i);
        assert.equal(await slide.locator('p:visible').innerText(),lines[i]);
        assert.equal(await slide.getByRole('img').count(),1);
        if (width===640) {
          const framed = () => slide.evaluate(el => {
            const box = el.getBoundingClientRect();
            const inside = (r,b) => r.width>0 && r.height>0 && r.left>=b.left && r.right<=b.right &&
                                     r.top>=b.top && r.bottom<=b.bottom;
            if (!inside(box,{left:0,top:0,right:innerWidth,bottom:innerHeight})) return false;
            return [...document.querySelectorAll('.slide > :not(a)')].every(node => {
              const r = node.getBoundingClientRect();
              if (!el.contains(node)) return r.bottom<=0 || r.top>=innerHeight;
              if (!inside(r,box) || !node.checkVisibility({opacityProperty:true,visibilityProperty:true})) return false;
              if (node.matches('svg')) return true;
              const text = document.createRange();
              text.selectNodeContents(node);
              return node.scrollHeight<=node.clientHeight && node.scrollWidth<=node.clientWidth &&
                     inside(text.getBoundingClientRect(),r);
            });
          });
          await slide.evaluate(el => window.scrollTo(0,el.offsetTop-1));
          assert.ok(await framed(),'misframed slide '+i);
          for (const [target,css] of [[slide,'transform:translateY(150px)'],
                                      [slide.locator('p'),'height:4px;overflow:hidden'],
                                      [page.locator(`#s${1-i} p`),'position:fixed;top:0']]) {
            await target.evaluate((p,css) => p.style.cssText=css,css);
            assert.equal(await framed(),false,'preflight missed '+css);
            await target.evaluate(p => p.removeAttribute('style'));
          }
          assert.ok(await framed(),'slide not restored');
          const shot = await page.screenshot({path:`s${i}.png`,style:'a{visibility:hidden}'});
          const alone = await page.screenshot({style:`a,#s${1-i}{visibility:hidden}`});
          assert.ok(shot.equals(alone),'adjacent slide ink in capture');
        }
        await slide.getByRole('link',{name:i?'Back':'Next'}).click();
        assert.equal(new URL(page.url()).hash,'#s'+(1-i));
      }
    }
  } finally {await browser.close()}
})().catch(e => {console.error(e);process.exitCode=1});'''
        self.call('node', '-e', js, PLAYWRIGHT, json.dumps(lines))
        rows, voices = [], []
        for i, frames in enumerate((120, 150)):
            clip = f's{i}.wav'
            try:
                self.call('/usr/bin/say', '-v', 'Samantha', '-r', '170', '-o', f's{i}.aiff', lines[i])
            except subprocess.CalledProcessError:
                self.skipTest('offline Samantha voice unavailable')
            self.call('ffmpeg', '-v', 'error', '-i', f's{i}.aiff', '-af', 'adelay=500:all=1',
                      '-ar', '24000', '-ac', '1', '-c:a', 'pcm_s16le', clip)
            with wave.open(str(self.cwd / clip)) as audio:
                self.assertLess(audio.getnframes(), frames * 800 - 21600)  # 0.9 s trailing pause
                voices.append(array('h', audio.readframes(audio.getnframes())))
            rows.append([f's{i}.png', frames, clip])
        movie = 'tides.mp4'
        self.call(sys.executable, '-IB', self.kit / 'movie.py', movie, data=json.dumps(rows).encode())
        self.assertEqual((self.cwd / 'tides.html').read_bytes(), approved)
        video, sound = json.loads(self.call('ffprobe', '-v', 'error', '-count_frames', '-show_streams',
                                            '-of', 'json', movie))['streams']
        self.assertEqual([video[k] for k in ('codec_name', 'width', 'height', 'r_frame_rate', 'nb_read_frames')],
                         ['h264', 1280, 720, '30/1', '270'])
        self.assertEqual((sound['codec_name'], sound['channels'], sound['sample_rate']), ('aac', 1, '24000'))
        for stream in (video, sound):
            self.assertAlmostEqual(float(stream['duration']), 9, delta=.04)

        def pixels(file):
            return self.call('ffmpeg', '-v', 'error', '-i', file, '-vf', 'scale=320:180,format=gray', '-f', 'rawvideo', '-')

        def matches(a, b):
            return len(a) == len(b) and sum(abs(x - y) > 40 for x, y in zip(a, b)) <= 10

        refs = [pixels(row[0]) for row in rows]
        raw = pixels(movie)
        size = 320 * 180
        self.assertEqual(len(raw), size * 270)
        for n in range(270):
            frame = raw[n * size:(n + 1) * size]
            self.assertTrue(matches(frame, refs[n >= 120]), n)
            if n in (119, 120):
                self.assertFalse(matches(frame, refs[n < 120]), 'swapped picture at the cut')

        def similarity(a, b):
            # Cosine against the actual spoken waveform; include the whole scene's padding in its energy.
            energy = sum(x * x for x in a) * sum(y * y for y in b)
            return sum(x * y for x, y in zip(a, b)) / (energy ** .5) if energy else 0

        pcm = array('h', self.call('ffmpeg', '-v', 'error', '-i', movie, '-map', '0:a', '-f', 's16le', '-'))
        self.assertAlmostEqual(len(pcm), 9 * 24000, delta=1024)
        for i, scene in enumerate((pcm[:96000], pcm[96000:216000])):
            self.assertGreater(max(map(abs, scene)), 1000)
            self.assertGreater(similarity(scene, voices[i]), .9)
            self.assertLess(similarity(scene, voices[1-i]), .3)
            self.assertLess(similarity(scene[2400:], voices[i]), .3)  # 100 ms early
            self.assertLess(max(map(abs, scene[-12000:])), 100)
