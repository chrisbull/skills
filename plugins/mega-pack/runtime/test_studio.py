"""Run the standalone studio CLI from a project with no kit, catalog or packages."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class Studio(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        self.tool = self.project / 'studio.py'
        shutil.copyfile(HERE / 'studio.py', self.tool)

    def run_tool(self, *args, ok=True, data=''):
        result = subprocess.run([sys.executable, '-IB', str(self.tool), *args], cwd=self.project,
                                input=data, text=True, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        if not ok:
            self.assertFalse(result.stdout)
            self.assertNotIn('Traceback', result.stderr)
            return result.stderr
        return result.stdout

    def page(self, markup):
        (self.project / 'index.html').write_text(markup, encoding='utf-8')

    def test_standalone_opening_and_sequence(self):
        picks = json.loads(self.run_tool('style', 'place', 'Room on a lake', '--media', 'photo'))
        self.assertEqual(len({p['id'] for p in picks}), 5)
        ids = ','.join(p['id'] for p in picks[:3])
        args = ('style', 'place', 'Room on a lake', '--from', ids, '--type', '--story', '--start',
                '--title', 'Near <water>', '--count', '3', '--sheet')
        preview = self.run_tool(*args)
        self.assertEqual(preview, self.run_tool(*args))
        self.assertEqual(preview.count('<article'), 3)
        self.assertIn('Near &lt;water&gt;', preview)
        self.assertIn('@media', preview)
        self.assertNotIn('<script', preview)
        self.assertEqual({p.name for p in self.project.iterdir()}, {'studio.py'})
        self.run_tool('style', 'site', 'x', '--from', 'bogus', ok=False)
        self.run_tool('style', 'site', 'x', '--light', 'abc,123', ok=False)
        self.page(self.run_tool('style', 'product', 'Table', '--story', '--start'))
        self.assertIn('static', self.run_tool('look', '.', '--full'))
        self.page(self.run_tool('style', 'dashboard', 'Table', '--start'))
        self.run_tool('look', '.', '--full', ok=False)
        self.run_tool('look', '.', '--full', '--kind', 'dashboard')

    def test_button_and_sign(self):
        self.assertIn('<button type="button"', self.run_tool('button', 'Save'))
        self.assertIn('A &amp; B', self.run_tool('button', 'A & B', '--href', '#one'))
        for target in ('javascript:alert(1)', '//example.org', 'data:text/html,x', 'a\nb'):
            self.run_tool('button', 'x', '--href', target, ok=False)
        sign = self.run_tool('sign', 'Straße', '--cut', 'arch')
        self.assertIn('<svg', sign)
        self.assertIn('Straße', sign)
        self.assertIn('viewBox', sign)

    def test_rates_aggregate_counts_not_percentages(self):
        counts = json.loads(self.run_tool('rates', '--example'))
        counts['rows'] = [['A', 1, 1, 0, 0], ['B', 1, 9, 5, 10]]
        result = json.loads(self.run_tool('rates', '--json', data=json.dumps(counts)))
        self.assertEqual(result['total'], [2, 10, 5, 10])
        self.assertEqual(result['percent'], [20, 50])
        self.assertEqual(result['change_pp'], 30)
        html = self.run_tool('rates', data=json.dumps(counts))
        self.assertIn('<table', html)
        self.assertIn('—', html)
        for value in (True, 1.5, -1, 3):
            counts['rows'][0][1] = value
            self.run_tool('rates', data=json.dumps(counts), ok=False)

    def test_seeded_figure_and_label_errors(self):
        first = self.run_tool('fixture', '--seed', '1')
        self.assertEqual(first, self.run_tool('fixture', '--seed', '1'))
        self.assertNotEqual(first, self.run_tool('fixture', '--seed', '2'))
        self.page(first)
        self.run_tool('check', 'data-picture', 'index.html')
        self.page('<figure data-picture aria-labelledby="missing"><svg viewBox="0 0 -1 3"></svg></figure>')
        errors = self.run_tool('check', 'data-picture', '.', ok=False)
        for term in ('missing', 'value', 'viewBox', 'name'):
            self.assertIn(term, errors)

    def test_shared_parts_and_silhouette(self):
        svg = '<svg viewBox="0 0 10 10"><path id="tip" fill="red"/></svg>'
        for file in ('mark.svg', 'favicon.svg'):
            (self.project / file).write_text(svg)
        lockup = '<a href="/"><svg aria-hidden="true"><use href="mark.svg#tip"/></svg>Name</a>'
        self.page(f'<head><link rel="icon" href="favicon.svg"></head><body><nav>{lockup}</nav><footer>{lockup}</footer></body>')
        self.run_tool('check', 'brand-mark', '.')
        (self.project / 'mark.svg').write_text(svg.replace('</svg>', '<path fill="blue" id="tip"/></svg>'))
        errors = self.run_tool('check', 'brand-mark', '.', ok=False)
        self.assertIn('paint', errors)
        self.assertIn('duplicate', errors)
        (self.project / 'mark.svg').write_text(svg)
        poses = ''.join(f'<g id="pose-{i}"><use href="#tip"/></g>' for i in range(3))
        sheet = self.project / 'poses.svg'
        sheet.write_text(svg.replace('</svg>', poses + '</svg>'))
        self.assertIn('mascot', self.run_tool('check', 'mascot', '.', ok=False))
        self.page('<head><link rel="icon" href="favicon.svg"></head><body>'
                  '<svg aria-label="Guide"><use href="poses.svg#pose-1"/></svg></body>')
        self.run_tool('check', 'mascot', '.')
        sheet.write_text(svg.replace('</svg>', '<g id="pose-one"><use href="#none"/></g></svg>'))
        errors = self.run_tool('check', 'mascot', '.', ok=False)
        self.assertIn('none', errors)
        self.assertIn('pose', errors)

    def test_linked_images_must_be_the_mark(self):
        for name in ('mark.svg', 'favicon.svg', 'unrelated.svg'):
            (self.project / name).write_text('<svg viewBox="0 0 16 16"><path/></svg>')
        head = '<head><link rel="icon" href="favicon.svg"></head>'
        logo = '<a href="/"><img src="./mark.svg" alt="Brand"></a>'
        other = logo.replace('mark.svg', 'unrelated.svg')
        self.page(f'{head}<nav>{logo}</nav><footer>{logo}</footer>')
        self.run_tool('check', 'brand-mark', '.')
        for region in ('nav', 'footer'):
            with self.subTest(region=region):
                self.page(head + ''.join(f'<{tag}>{other if tag == region else logo}</{tag}>'
                                         for tag in ('nav', 'footer')))
                self.assertIn(region, self.run_tool('check', 'brand-mark', '.', ok=False))

    def test_mark_needs_a_link_inside_each_region(self):
        for name in ('mark.svg', 'favicon.svg'):
            (self.project / name).write_text('<svg viewBox="0 0 16 16"><path/></svg>')
        head = '<head><link rel="icon" href="favicon.svg"></head>'
        mark = '<img src="mark.svg" alt="Brand">'
        home = f'<a href="index.html">{mark}</a>'
        self.page(f'{head}<nav>{home}</nav><footer><a href="https://example.org/">{mark}</a></footer>')
        self.run_tool('check', 'brand-mark', '.')
        for region in ('nav', 'footer'):
            other = 'footer' if region == 'nav' else 'nav'
            for attrs in ('', 'href=""', 'href="  "', 'href="#"', 'href="javascript:void(0)"'):
                with self.subTest(region=region, attrs=attrs):
                    self.page(f'{head}<{other}>{home}</{other}><{region}><a {attrs}>{mark}</a></{region}>')
                    self.assertIn(region, self.run_tool('check', 'brand-mark', '.', ok=False))

            with self.subTest(duplicate=region):
                self.page(f'{head}<{other}>{home}</{other}><{region}>{home}</{region}><{region}>{mark}</{region}>')
                self.assertIn(region, self.run_tool('check', 'brand-mark', '.', ok=False))
        self.page(f'{head}<nav>{home}</nav><nav>{home}</nav><footer>{home}</footer>')
        self.run_tool('check', 'brand-mark', '.')
        self.page(f'{head}<a href="/"><nav>{mark}</nav></a><footer>{home}</footer>')
        self.assertIn('nav', self.run_tool('check', 'brand-mark', '.', ok=False))

    def test_mascot_must_select_a_named_pose(self):
        (self.project / 'favicon.svg').write_text('<svg viewBox="0 0 16 16"><path/></svg>')
        poses = ''.join(f'<symbol id="pose-{i}"><use href="#face"/></symbol>' for i in range(3))
        (self.project / 'poses.svg').write_text(f'<svg viewBox="0 0 16 16"><defs><path id="face"/><symbol id="pose-"/>{poses}</defs></svg>')
        head = '<head><link rel="icon" href="favicon.svg"></head>'
        self.page(head + '<svg aria-label="Guide"><use href="./poses.svg#pose-0"/></svg>')
        self.run_tool('check', 'mascot', '.')
        for instance in ('<img src="poses.svg" alt="Guide">', '<img src="poses.svg#pose-1" alt="Guide">',
                         '<svg aria-label="Guide"><use href="poses.svg#pose-"/></svg>',
                         '<svg aria-label="Guide"><use href="poses.svg#face"/></svg>'):
            with self.subTest(instance=instance):
                self.page(head + instance)
                self.assertIn('mascot', self.run_tool('check', 'mascot', '.', ok=False))

    def test_transitive_parts_use_their_document_directory(self):
        self.page('<meta name="viewport"><h1>Page</h1><svg aria-label="Icon"><use href="art/parts.svg#icon"/></svg>')
        art = self.project / 'art'
        art.mkdir()
        parts = art / 'parts.svg'
        parts.write_text('<svg><g id="icon"><use href="#missing"/></g></svg>')
        self.assertIn('missing', self.run_tool('look', '.', ok=False))
        parts.write_text('<svg><g id="icon"><use href="./detail.svg#leaf"/></g><path id="base"/></svg>')
        detail = art / 'detail.svg'
        detail.write_text('<svg><g id="leaf"><use href="parts.svg#base"/></g></svg>')
        self.run_tool('look', '.')
        detail.write_text('<svg><g id="leaf"><use href="#gone"/></g></svg>')
        self.assertIn('gone', self.run_tool('look', '.', ok=False))

    def test_fonts_are_not_image_inputs(self):
        (self.project / 'heading.woff2').write_bytes(b'wOF2')
        self.assertEqual(json.loads(self.run_tool('assets', 'heading.woff2'))[0]['format'], 'woff2')
        self.page('<meta name="viewport"><h1>Page</h1><img src="heading.woff2" alt="Test">')
        for args in [('style', 'site', 'Test', '--start', '--image', 'heading.woff2', '--alt', 'Test'),
                     ('look', '.'), ('check', 'image-direction', '.')]:
            with self.subTest(args=args):
                self.assertIn('local', self.run_tool(*args, ok=False))

    def test_look_requires_local_svg_images(self):
        (self.project / 'scene.svg').write_text('<svg viewBox="0 0 12 12"><path/></svg>')
        (self.project / 'link.svg').symlink_to('scene.svg')
        def view(src):
            self.page(f'<meta name="viewport"><h1>Page</h1><img alt="Scene" src="{src}">')
        view('scene.svg')
        self.run_tool('look', '.')
        for src in ('https://invalid.test/image.svg', '../outside.svg', 'missing.svg', 'link.svg', '/scene.svg'):
            with self.subTest(src=src):
                view(src)
                self.assertIn('local', self.run_tool('look', '.', ok=False))

    def test_share_must_be_self_contained(self):
        self.page('<body><svg aria-label="Scene"><path id="sky"/><use href="#sky"/></svg></body>')
        share = self.project / 'share.svg'
        share.write_text('<svg viewBox="0 0 1200 630"><title>Scene</title><path/></svg>')
        self.run_tool('check', 'illustrate', '.')
        share.write_text('<svg viewBox="0 0 12 6"><image href="https://invalid.test/x"/></svg>')
        errors = self.run_tool('check', 'illustrate', '.', ok=False)
        self.assertIn('1200', errors)
        self.assertIn('self-contained', errors)

    def test_image_dimensions_and_untrusted_paths(self):
        img = self.project / 'scene.png'
        img.write_bytes(b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR' + bytes.fromhex('0000000300000002'))
        self.assertEqual(json.loads(self.run_tool('assets', img.name))[0]['width'], 3)
        (self.project / 'alias.png').symlink_to(img)
        for source in ('alias.png', 'https://invalid.test/scene.png', '../scene.png', '%2e%2e/scene.png', 'studio.py', '/scene.png', 'scene.png'):
            self.page(f'<img src="{source}" width="9" height="2">')
            errors = self.run_tool('check', 'image-direction', '.', ok=False)
            self.assertIn('alt', errors)
            self.assertIn('dimensions' if source == 'scene.png' else 'local', errors)
        self.page('<img src="scene.png" width="3" height="2" alt="Lake">')
        self.run_tool('check', 'image-direction', '.')
        self.run_tool('look', 'https://invalid.test', ok=False)

    def test_render_probe_is_local_and_read_only(self):
        probe = self.run_tool('probe')
        for term in ('document.fonts.ready', 'getBoundingClientRect', 'scrollWidth', 'prefers-reduced-motion'):
            self.assertIn(term, probe)
        for term in ('fetch(', '.click(', 'localStorage', 'innerHTML', 'eval('):
            self.assertNotIn(term, probe)

    def test_guide_links_and_review_status(self):
        for domain in ('design', 'frontend'):
            guide = HERE.parent / ('megapack-' + domain) / 'SKILL.md'
            self.assertIn('../docs/studio-tools.md', guide.read_text())
        docs = (HERE.parent / 'docs/studio-tools.md').read_text()
        for topic in ('brand-mark', 'mascot', 'data-picture', 'image-direction', 'illustrate', 'taste-skill'):
            self.assertIn(topic, docs)
        self.assertIn('gate', docs)
        self.assertIn('pixel-audit', docs)
