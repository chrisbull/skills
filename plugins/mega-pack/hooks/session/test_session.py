"""Exercise the packaged SessionStart and Stop commands in MegaPack's hooks.json with synthetic metadata."""
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]  # the mega-pack plugin folder
CONFIG = json.loads((ROOT / 'hooks' / 'hooks.json').read_text())['hooks']
START = b'{"hook_event_name":"SessionStart","source":"startup"}'
STOP = b'{"hook_event_name":"Stop","stop_hook_active":false}'


class Hooks(unittest.TestCase):
    def setUp(self):
        # Outside the plugin: a symlink back to it inside tests/ would make other tests' tree walks loop.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.plugin = self.cwd / 'plugin with spaces $(false)'
        self.plugin.symlink_to(ROOT, target_is_directory=True)

    def invoke(self, event, data, mode='all', root=None):
        group, = CONFIG[event]
        handler, = group['hooks']
        self.assertEqual(handler['type'], 'command')
        self.assertEqual(handler['timeout'], 2)
        self.assertNotIn('MEGAPACK_GUARDS', handler['command'])
        env = {'CLAUDE_PLUGIN_ROOT': str(self.plugin if root is None else root),
               'PATH': '', 'PYTHONPATH': '.'}
        if mode is not None:
            env['MEGAPACK_HOOKS'] = mode
        result = subprocess.run(['/bin/sh', '-c', handler['command']], cwd=self.cwd, env=env,
                                input=data, capture_output=True, timeout=2, check=True)
        self.assertEqual(result.stderr, b'')
        self.assertLess(len(result.stdout), 512)
        return result.stdout

    def test_switch_off_prints_nothing(self):
        # Default: no MEGAPACK_HOOKS at all, and an empty value, must stay silent.
        for event, data, other in [('SessionStart', START, 'stop'), ('Stop', STOP, 'start')]:
            for mode in (None, '', 'disabled', other, 'ALL', 'all:off'):
                with self.subTest(event=event, mode=mode):
                    self.assertEqual(self.invoke(event, data, mode), b'')

    def test_invalid_mode_never_launches_python(self):
        # A probe instead of the real handler reveals launches even if handle() would be silent.
        probe = self.cwd / 'plugin:probe'
        (probe / 'hooks' / 'session').mkdir(parents=True)
        (probe / 'hooks/session/session.py').write_text('print("python started")')
        for event, data, mode in [('SessionStart', START, 'start'), ('Stop', STOP, 'stop')]:
            self.assertEqual(self.invoke(event, data, mode, probe), b'python started\n')
            for invalid in ('disabled:all', 'disabled:' + mode, '', mode + ':all'):
                with self.subTest(event=event, mode=invalid):
                    self.assertEqual(self.invoke(event, data, invalid, probe), b'')
            self.assertEqual(self.invoke(event, data, mode, probe.name), b'')

    def test_input_never_closed(self):
        with subprocess.Popen(['/usr/bin/python3', '-ISB', str(ROOT / 'hooks/session/session.py'),
                               'SessionStart'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env={'MEGAPACK_HOOKS': 'all'}) as proc:
            try:
                self.assertEqual(proc.wait(timeout=2), 0)
                self.assertEqual(proc.stdout.read(), b'')
                self.assertEqual(proc.stderr.read(), b'')
            finally:
                proc.kill()

    def test_start_is_static_bounded_and_repeatable(self):
        for name in ['pnpm-lock.yaml', 'package-lock.json', 'json.py', 'sitecustomize.py']:
            (self.cwd / name).write_text('raise RuntimeError("private")')
        (self.cwd / 'yarn.lock').symlink_to(self.cwd / 'json.py')
        os.mkfifo(self.cwd / 'bun.lock')
        before = sorted(self.cwd.iterdir())
        once = self.invoke('SessionStart', START)
        self.assertEqual(once, self.invoke('SessionStart', START, 'start'))
        msg = json.loads(once)['hookSpecificOutput']
        self.assertEqual(msg['hookEventName'], 'SessionStart')
        for text in ('pnpm', 'npm', 'multiple', 'megapack-router'):
            self.assertIn(text, msg['additionalContext'])
        for text in ('private', 'bun', 'yarn'):
            self.assertNotIn(text, msg['additionalContext'])
        self.assertEqual(sorted(self.cwd.iterdir()), before)

    def test_start_selects_skills_once_even_with_all_lockfile_hints(self):
        for name in ('package-lock.json', 'pnpm-lock.yaml', 'yarn.lock', 'bun.lock'):
            (self.cwd / name).write_text('private')
        for source in ('startup', 'clear', 'compact', 'resume'):
            with self.subTest(source=source):
                event = dict(json.loads(START), source=source)
                data = json.dumps(event).encode()
                extra = json.dumps(dict(event, cwd='/', transcript_path='/never-open',
                                        session_id='private')).encode()
                output = self.invoke('SessionStart', data, 'start')
                self.assertEqual(output, self.invoke('SessionStart', extra, 'all'))
                self.assertEqual(self.invoke('SessionStart', data, 'disabled:all'), b'')
                envelope = json.loads(output)
                self.assertEqual(list(envelope), ['hookSpecificOutput'])
                msg = envelope['hookSpecificOutput']
                self.assertEqual(set(msg), {'hookEventName', 'additionalContext'})
                self.assertEqual(msg['hookEventName'], 'SessionStart')
                text = msg['additionalContext']
                self.assertEqual(text.count('MegaPack:'), 1)
                for hint in ('instructions and exclusions', "Workers: don't reroute",
                             'Before asking, replying or acting', 'use Skill', 'listed skills',
                             'process first', 'Skip disabled/manual-only', 'megapack-router',
                             'megapack-doctor', 'playbook lookup, not Skill',
                             'npm, pnpm, yarn, bun', 'multiple'):
                    self.assertIn(hint, text)
                self.assertNotIn('private', text)
                for hint in ('compaction', 'recheck', 'test results'):
                    self.assertEqual(hint in text, source in ('compact', 'resume'))

    def test_wrong_event_bad_payload_and_opt_out_are_quiet(self):
        for data in (b'', b'[]', b'{', b'\xff', b'{}', STOP, b'[' * 2000 + b']' * 2000,
                     START + b' ' * 65536, START.replace(b'"startup"', b'[]'),
                     START.replace(b'startup', b'unknown'), b'{"hook_event_name":"SessionStart"}'):
            self.assertEqual(self.invoke('SessionStart', data), b'')
        for mode in ('', '0', 'stop', 'invalid'):
            self.assertEqual(self.invoke('SessionStart', START, mode), b'')
        for root in ('', '.', 'missing'):
            self.assertEqual(self.invoke('SessionStart', START, root=root), b'')

    def test_stop_only_warns_for_real_git_state(self):
        git = self.cwd / '.git'
        git.mkdir()
        marker = git / 'MERGE_HEAD'
        marker.symlink_to(ROOT / 'README.md')
        self.assertEqual(self.invoke('Stop', STOP), b'')
        marker.unlink()
        marker.write_text('private')
        payload = json.dumps(dict(json.loads(STOP), last_assistant_message='private',
                                  cwd='/', transcript_path='/never-open')).encode()
        output = self.invoke('Stop', payload)
        self.assertEqual(output, self.invoke('Stop', STOP, 'stop'))
        self.assertEqual(list(json.loads(output)), ['systemMessage'])
        self.assertIn(b'merge', output)
        self.assertNotIn(b'private', output)
        self.assertEqual(self.invoke('Stop', STOP, 'start'), b'')
        self.assertEqual(self.invoke('Stop', STOP.replace(b'false', b'true')), b'')
        git.rename(self.cwd / 'elsewhere')
        git.symlink_to('elsewhere', target_is_directory=True)
        self.assertEqual(self.invoke('Stop', STOP), b'')

    def test_timings(self):
        for event, data in [('SessionStart', START), ('Stop', STOP)]:
            times = []
            for _ in range(10):
                start = time.monotonic()
                output = self.invoke(event, data)
                times.append((time.monotonic() - start) * 1000)
            print(f'{event}: n=10 median={statistics.median(times):.1f}ms '
                  f'max={max(times):.1f}ms output={len(output)}B')


if __name__ == '__main__':
    unittest.main()
