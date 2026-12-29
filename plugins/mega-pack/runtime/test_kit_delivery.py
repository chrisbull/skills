"""An installed script must be reachable from its own authorized playbook."""
import unittest
from unittest.mock import patch
from pathlib import Path
import pack


class KitDelivery(unittest.TestCase):
    def test_doctor_detects_broken_installation_without_executing_tools(self):
        missing = {'skills/antislop-human/contrast-check.py', 'skills/antislop-human/contrast-mcp.py',
                   'toolkit/visual/evidence.mjs', 'skills/keep-warm/scripts/plan.py', 'runtime/media/browser.mjs',
                   'toolkit/visual/shots.mjs', 'runtime/media/lower-thirds/scripts/render.mjs',
                   'runtime/media/lower-thirds/templates/lower-third.html'}
        read = pack.read

        def damaged(root, rel, *args, **kwargs):
            if root == pack.BASE and rel in missing:
                raise FileNotFoundError(rel)
            return read(root, rel, *args, **kwargs)

        clean = pack.doctor()
        self.assertFalse([f for f in clean['findings'] if f['code'] == 'missing_tool_file'])
        with patch.object(pack, 'read', damaged):
            report = pack.doctor()
        found = {f['item'] for f in report['findings'] if f['code'] == 'missing_tool_file'}
        self.assertEqual(found, missing)
        self.assertEqual(report['status'], 'error')
        self.assertEqual(report['repaired'], [])
        self.assertEqual(clean['tool_files']['checked'], report['tool_files']['checked'])
        self.assertEqual(report['tool_files']['failed'], len(missing))

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_standalone_shot_plans_include_all_imported_modules(self, _):
        import os
        import shutil
        import subprocess
        import tempfile
        for alias in ('visual:generate-slides', 'visual:generate-video'):
            with self.subTest(alias=alias), tempfile.TemporaryDirectory() as tmp:
                tools = pack.playbook(alias, show=True)['local_tools']
                entry = 'toolkit/visual/shots.mjs'
                self.assertIn(entry, tools['scripts'])
                self.assertFalse(set(tools['scripts']) & set(tools.get('support', [])))
                for rel in [entry, *tools.get('support', [])]:
                    dst = Path(tmp) / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(pack.BASE / rel, dst)
                result = subprocess.run(['node', entry, '--plan', 'standard'], cwd=tmp,
                                        env={'PATH': os.environ['PATH'], 'HOME': tmp}, timeout=10,
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('390', result.stdout)

    def test_named_scripts_are_discoverable_without_an_upstream_install(self):
        required = {
            'motion:talking-head': ('talking-head', 'talking-head.mjs'),
            'motion:talking-head-b-roll': ('talking-head-b-roll', 'transcribe.mjs'),
            'craft:lower-thirds': ('lower-thirds', 'render.mjs'),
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
        for kit in ('lower-thirds', 'talking-head-b-roll', 'talking-head',
                    'gsap-web', 'shader-glsl', 'particle-system'):
            self.assertTrue(any(name.startswith('runtime/media/' + kit + '/') for name in delivered), kit)

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_visual_worked_examples_are_delivered_to_their_owner(self, _):
        visual = pack.playbook('visual:compare', show=True)
        self.assertIn('--source', visual['apply']['alternatives']['start'])
        self.assertIn('toolkit/visual/examples/compare.json', visual['local_tools']['examples'])
        for example in visual['local_tools']['examples']:
            self.assertTrue((pack.BASE / example).is_file())
            self.assertNotIn(example, visual['local_tools']['scripts'])
        self.assertNotIn('local_tools', pack.playbook('visual:compare'))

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

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_media_copy_includes_the_real_seek_dependencies(self, _):
        import os
        import shutil
        import subprocess
        import tempfile
        for alias in ('webmotion:threejs-animation', 'craft:lower-thirds', 'motion:talking-head'):
            with self.subTest(alias=alias), tempfile.TemporaryDirectory() as tmp:
                result = pack.playbook(alias, show=True)
                root = Path(tmp)
                scripts, support = result['local_tools']['scripts'], result['media_kit']['support']
                self.assertFalse(set(support) & set(scripts))
                self.assertEqual(len(support), len(set(support)))
                for rel in scripts + support:
                    dst = root / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(pack.BASE / rel, dst)
                for name in ('local.mjs', 'seek.mjs', 'browser.mjs'):
                    self.assertIn('runtime/media/' + name, support)
                rel = 'runtime/media/seek.mjs'
                # Missing arguments must be rejected by the command, not by the module loader.
                proc = subprocess.run(['node', rel], text=True, capture_output=True, cwd=tmp, timeout=10,
                                      env={'HOME': tmp, 'PATH': os.environ['PATH']})
                self.assertNotEqual(proc.returncode, 0)
                self.assertNotIn('MODULE_NOT_FOUND', proc.stderr)
                self.assertIn('Supply a local file and nonnegative times', proc.stderr)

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
