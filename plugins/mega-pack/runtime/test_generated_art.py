"""Verify the offline illustration path without a generator service or source checkout."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

import pack


class GeneratedArt(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.tool = pack.BASE / 'runtime/media/illustration/sprite.py'

    def invoke(self, *args, ok=True):
        result = subprocess.run([sys.executable, '-IB', self.tool, *args], cwd=self.root,
                                capture_output=True, text=True, timeout=10,
                                env={'HOME': str(self.root), 'PATH': os.environ['PATH']})
        if not ok:
            self.assertNotEqual(result.returncode, 0)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_generated_parts_are_separate_repeatable_and_compose_without_links(self):
        for motif in ('poppy', 'moth', 'wash'):
            name = motif + '.svg'
            self.invoke('generate', motif, name, '--seed', '17')
            self.invoke('generate', motif, 'again-' + name, '--seed', '17')
            self.invoke('generate', motif, 'other-' + name, '--seed', '0')
            drawing = (self.root / name).read_bytes()
            self.assertEqual(drawing, (self.root / ('again-' + name)).read_bytes())
            self.assertNotEqual(drawing, (self.root / ('other-' + name)).read_bytes())
            self.assertEqual((self.root / name).stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(self.invoke('inspect', name)), [])
            doc = ET.fromstring(drawing)
            self.assertEqual(doc.get('viewBox'), '0 0 512 512')
            self.assertGreaterEqual(len(doc.findall('.//{*}path')), 5)
            self.assertFalse(any(node.tag.split('}')[-1] in ('text', 'image', 'script', 'rect') for node in doc.iter()))
            self.invoke('generate', motif, name, '--seed', '1000', ok=False)
            self.assertEqual((self.root / name).read_bytes(), drawing)
        self.invoke('scene', 'study.html', 'poppy.svg', 'moth.svg', 'wash.svg', '--frames', '375')
        html = (self.root / 'study.html').read_text()
        self.assertEqual(html.count('data:image/svg+xml;base64,'), 3)
        self.assertNotIn(str(self.root), html)

    def test_bad_inputs_never_publish_a_part(self):
        (self.root / 'loop').symlink_to(self.root, target_is_directory=True)
        for args in [('moth', 'bad.svg', '--seed', '-1'), ('wave', 'bad.svg'),
                     ('wash', 'bad.svg', '--seed', '4294967296'), ('poppy', 'loop/bad.svg'),
                     ('wash', 'bad.html')]:
            with self.subTest(args=args):
                self.invoke('generate', *args, ok=False)
                self.assertEqual([f.name for f in self.root.iterdir()], ['loop'])

    @unittest.skipUnless(os.environ.get('MEGAPACK_TEST_PLAYWRIGHT'), 'Requires a trusted offline Chromium fixture')
    def test_transparent_ink_and_nonempty_replay_after_reverse_seek(self):
        for motif in ('poppy', 'moth', 'wash'):
            self.invoke('generate', motif, motif + '.svg', '--seed', '17')
        self.invoke('scene', 'study.html', 'poppy.svg', 'moth.svg', 'wash.svg', '--size', '960x540')
        script = '''
const assert=require('node:assert/strict');
const {chromium}=require(process.env.MEGAPACK_TEST_PLAYWRIGHT);
(async()=>{
  const browser=await chromium.launch({channel:'chrome',chromiumSandbox:true});
  try {
    const page=await browser.newPage({offline:true,serviceWorkers:'block'});
    await page.setContent(require('node:fs').readFileSync('study.html','utf8'));
    const data=await page.evaluate(async()=>{
      await window.ready;
      const ink=parts.map(image=>{
        const p=document.createElement('canvas');p.width=p.height=512;
        const g=p.getContext('2d');g.drawImage(image,0,0);
        const a=g.getImageData(0,0,512,512).data;
        let pixels=0,clipped=0;
        for(let i=0;i<512*512;i++)if(a[4*i+3]>5){
          pixels++;const x=i%512,y=i>>9;if(!x||!y||x===511||y===511)clipped++;
        }
        return {pixels,clipped};
      });
      const drawAt=t=>{window.seek(t);return canvas.toDataURL()};
      const a=drawAt(.1),b=drawAt(2.9),c=drawAt(.1);
      return {ink,replays:a===c,changed:a!==b};
    });
    assert.ok(data.changed && data.replays);
    for(const row of data.ink){assert.ok(row.pixels>5000,JSON.stringify(data));assert.equal(row.clipped,0)}
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});'''
        result = subprocess.run(['node', '-e', script], cwd=self.root, capture_output=True,
                                text=True, timeout=35)
        self.assertEqual(result.returncode, 0, result.stderr)
