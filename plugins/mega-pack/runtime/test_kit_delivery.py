"""An installed script must be reachable from its own authorized playbook."""
import unittest
from unittest.mock import patch
from pathlib import Path
import pack


class KitDelivery(unittest.TestCase):
    def test_doctor_detects_broken_installation_without_executing_tools(self):
        missing = {'skills/antislop-human/contrast-check.py', 'skills/antislop-human/contrast-mcp.py',
                   'toolkit/hundredx/evidence.mjs', 'skills/keep-warm/scripts/plan.py', 'runtime/media/browser.mjs',
                   'toolkit/hundredx/bakeoff.py', 'runtime/media/illustration/sprite.py',
                   'runtime/media/javascript-animation/templates/explainer.html'}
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
        for alias in ('hundredx:100x-ref-polish', 'visual:generate-video'):
            with self.subTest(alias=alias), tempfile.TemporaryDirectory() as tmp:
                tools = pack.playbook(alias, show=True)['local_tools']
                entry = 'toolkit/hundredx/shots.mjs'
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

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_companion_read_resolves_the_parent_kit_only_while_enabled(self, policy):
        for owner, children in {
            'javascript-animation': ('review', 'characters', 'techniques'),
            'after-effects': ('project', 'rigging', 'performance'),
        }.items():
            policy.return_value = (set(), set(), set(), set())
            primary = pack.playbook('craft:' + owner, show=True)
            row = primary['matches'][0]
            for child in children:
                alias = 'craft:' + owner + '-' + child
                with self.subTest(alias=alias):
                    policy.return_value = (set(), set(), set(), set())
                    companion = pack.playbook(alias, show=True)
                    self.assertNotEqual(primary['content'], companion['content'])
                    self.assertEqual(primary['local_tools']['scripts'], companion['local_tools']['scripts'])
                    self.assertEqual(primary['media_kit'], companion['media_kit'])
                    policy.return_value = (set(), set(), set(), {(row['path'], row['heading'])})
                    isolated = pack.playbook(alias, show=True)
                    self.assertEqual(isolated['status'], 'matched')
                    self.assertNotIn('handbook', isolated['media_kit'])
                    self.assertNotIn('/' + owner + '/', str(isolated['local_tools']))
                    self.assertEqual(isolated['media_kit']['assets'], [])

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_media_copy_includes_the_real_seek_and_import_dependencies(self, _):
        import os
        import shutil
        import subprocess
        import tempfile
        for alias in ('webmotion:threejs-animation', 'craft:generative-illustration', 'craft:javascript-animation-review'):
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
                for rel in ['runtime/media/seek.mjs', *(p for p in scripts if p.endswith('/import-audio.mjs'))]:
                    # Missing arguments must be rejected by the command, not by the module loader.
                    proc = subprocess.run(['node', rel], text=True, capture_output=True, cwd=tmp, timeout=10,
                                          env={'HOME': tmp, 'PATH': os.environ['PATH']})
                    self.assertNotEqual(proc.returncode, 0)
                    self.assertNotIn('MODULE_NOT_FOUND', proc.stderr)
                    self.assertIn('Supply a local file and nonnegative times' if rel.endswith('/seek.mjs')
                                  else 'Usage: node import-audio.mjs', proc.stderr)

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
