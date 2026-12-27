"""An installed script must be reachable from its own authorized playbook."""
import unittest
from unittest.mock import patch
from pathlib import Path
import pack


class KitDelivery(unittest.TestCase):
    def test_named_scripts_are_discoverable_without_an_upstream_install(self):
        required = {
            'motion:talking-head': ('talking-head', 'talking-head.mjs'),
            'motion:talking-head-b-roll': ('talking-head-b-roll', 'transcribe.mjs'),
            'craft:lower-thirds': ('lower-thirds', 'render.mjs'),
            'craft:javascript-animation': ('javascript-animation', 'asset-audit.mjs'),
            'craft:soundtrack': ('soundtrack', 'sync-check.mjs'),
            'craft:after-effects': ('after-effects', 'sequential-offset.jsx'),
            'webmotion:ascii-animation': ('ascii-animation', 'img-to-ascii.mjs'),
        }
        for alias, (kit, script) in required.items():
            with self.subTest(alias=alias), patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
                output = pack.playbook(alias, show=True)
                self.assertIn(f'runtime/media/{kit}/scripts/{script}', output['local_tools']['scripts'])
                self.assertNotIn('media_kit', pack.playbook(alias))
                self.assertNotIn('local_tools', pack.playbook(alias))

    def test_template_and_reference_paths_are_real_files_and_not_commands(self):
        delivered = set()
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            for alias in pack.MEDIA_KITS:
                result = pack.playbook(alias, show=True)
                commands = result['local_tools']['scripts']
                self.assertEqual(len(commands), len(set(commands)))
                assets = result['media_kit']['assets']
                self.assertTrue(set(assets).isdisjoint(commands))
                for rel in commands + assets:
                    full = pack.BASE / rel
                    self.assertNotIn('..', Path(rel).parts)
                    self.assertFalse(Path(rel).is_absolute())
                    self.assertTrue(full.resolve().is_relative_to(pack.BASE.resolve()))
                    self.assertTrue(full.is_file() and not full.is_symlink(), rel)
                delivered.update(assets)
        for kit in ('lower-thirds', 'talking-head-b-roll', 'javascript-animation', 'talking-head',
                    'gsap-web', 'shader-glsl', 'particle-system', 'soundtrack'):
            self.assertTrue(any(name.startswith('runtime/media/' + kit + '/') for name in delivered), kit)

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_independent_tools_and_worked_examples_are_delivered_to_their_owner(self, _):
        for key, path in [('generative-illustration', 'illustration/sprite.py'),
                          ('soundtrack', 'soundtrack/scripts/import-audio.mjs')]:
            result = pack.playbook('craft:' + key, show=True)
            self.assertIn('runtime/media/' + path, result['local_tools']['scripts'])
            self.assertEqual(result['media_kit']['directory'], path.split('/')[0])
        visual = pack.playbook('visual:compare', show=True)
        self.assertIn('--source', visual['apply']['alternatives']['start'])
        self.assertIn('toolkit/visual/examples/compare.json', visual['local_tools']['examples'])
        for example in visual['local_tools']['examples']:
            self.assertTrue((pack.BASE / example).is_file())
            self.assertNotIn(example, visual['local_tools']['scripts'])
        self.assertNotIn('local_tools', pack.playbook('visual:compare'))

    def test_recovery_commands_get_real_local_handoffs(self):
        for cmd, output in [('run.py recover', 'run.py recover'), ('run.py ask', 'run.py resolve'),
                            ('run.py review-start', 'review-end'), ('run.py amend', 'run.py sync'),
                            ('check.py prompt', '--reviewed'), ('night.py history', 'night.py started'),
                            ('control.py watchdog', '--night'), ('run.py resume', 'run.py resume')]:
            with self.subTest(command=cmd):
                self.assertIn(output, str(pack.build_actions(cmd)['alternatives']))

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_native_owner_handoffs_do_not_send_users_to_an_absent_launcher(self, _):
        for key in ('100x-ref-words', '100x-ref-voice', '100x-mockup', '100x-ref-trust'):
            with self.subTest(key=key):
                result = pack.playbook('hundredx:' + key, show=True)
                text = result['content']
                self.assertNotRegex(text, r'[/\$]100x[-:]|100x (?:config|shots|finish|log|browsers|helper)\b')
                if key == '100x-mockup':
                    self.assertIn('shots.mjs', text)
                    self.assertIn('--plan mockup', result['apply']['alternatives']['shots'])
                elif key == '100x-ref-trust':
                    self.assertIn('receipts.py', text)
                    self.assertIn('receipts', result['apply']['alternatives'])
                else:
                    self.assertIn('hundredx:100x-report', text)
                    self.assertIn('hundredx:100x-continue', text)
        self.assertIn('blocks export', pack.build_actions('check.py prompt')['alternatives']['prompt'])

    def test_project_copy_with_only_advertised_presenter_files_runs_offline(self):
        import os
        import shutil
        import subprocess
        import tempfile
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            result = pack.playbook('motion:talking-head', show=True)
        kit = result['media_kit']
        entry = 'runtime/media/talking-head/scripts/talking-head.mjs'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in [entry, *kit['assets'], *kit.get('support', [])]:
                self.assertTrue(rel.startswith('runtime/media/') and '..' not in Path(rel).parts)
                self.assertFalse((pack.BASE / rel).is_symlink())
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(pack.BASE / rel, root / rel)
            run = subprocess.run(['node', entry, '--help'], cwd=root, timeout=15,
                                 env={'PATH': os.environ['PATH'], 'HOME': tmp}, text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('prepare-person', run.stdout)
            for name in ('package.json', 'pnpm-lock.yaml', 'scripts/render.mjs', 'scripts/prepare-person.mjs'):
                self.assertTrue((root / 'runtime/media/talking-head' / name).is_file(), name)
            self.assertIn('local.mjs', result['content'])
            self.assertIn('shell environment', result['content'])

    def test_paths_never_leak_on_disabled_or_indirect_requests(self):
        for alias in pack.MEDIA_KITS:
            family = alias.split(':')[0]
            with patch.object(pack, 'policy', return_value=(set(), set(), {family}, set())):
                result = pack.playbook(alias, show=True)
                self.assertEqual(result, {'status': 'disabled', 'matches': []})
        with patch.object(pack, 'policy', return_value=(set(), set(), {'craft'}, set())):
            handoff = pack.playbook('motion:lower-thirds', show=True)
            self.assertNotIn('lower-thirds/scripts/', str(handoff))
            self.assertNotIn('lower-thirds/templates/', str(handoff))
