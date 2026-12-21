"""Exercise the packaged shell commands with synthetic metadata, never a real session."""
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {
    'claude': ('hooks/hooks.json', 'CLAUDE_PLUGIN_ROOT'),
    'codex': ('hooks/codex-hooks.json', 'PLUGIN_ROOT'),
}
START = b'{"hook_event_name":"SessionStart","source":"startup"}'
STOP = b'{"hook_event_name":"Stop","stop_hook_active":false}'


class Hooks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT / 'tests')
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.plugin = self.cwd / 'plugin with spaces $(false)'
        self.plugin.symlink_to(ROOT, target_is_directory=True)

    def invoke(self, host, event, data, mode='all', root=None):
        path, var = HOSTS[host]
        config = json.loads((ROOT / path).read_text())['hooks']
        self.assertEqual(set(config), {'SessionStart', 'Stop'})
        group, = config[event]
        handler, = group['hooks']
        self.assertEqual(handler['type'], 'command')
        self.assertEqual(handler['timeout'], 2)
        result = subprocess.run(['/bin/sh', '-c', handler['command']], cwd=self.cwd,
                                env={var: str(self.plugin if root is None else root),
                                     'MEGAPACK_HOOKS': mode, 'PATH': '.', 'PYTHONPATH': '.'},
                                input=data, capture_output=True, timeout=2, check=True)
        self.assertEqual(result.stderr, b'')
        self.assertLess(len(result.stdout), 512)
        return result.stdout

    def test_invalid_mode_never_launches_python(self):
        # A probe instead of the real handler reveals launches even if handle() would be silent.
        probe = self.cwd / 'plugin:probe'
        (probe / 'hooks').mkdir(parents=True)
        (probe / 'hooks/session.py').write_text('print("python started")')
        for host in HOSTS:
            for event, data, mode in [('SessionStart', START, 'start'), ('Stop', STOP, 'stop')]:
                self.assertEqual(self.invoke(host, event, data, mode, probe), b'python started\n')
                for invalid in ('disabled:all', 'disabled:' + mode, '', mode + ':all'):
                    with self.subTest(host=host, event=event, mode=invalid):
                        self.assertEqual(self.invoke(host, event, data, invalid, probe), b'')
                self.assertEqual(self.invoke(host, event, data, mode, probe.name), b'')

    def test_platform_diagnostics(self):
        for host in HOSTS:
            result = subprocess.run(['/usr/bin/python3', '-ISB', str(ROOT / 'hooks/session.py'),
                                     '--check', host], capture_output=True, timeout=2, check=True)
            self.assertEqual(result.stderr, b'')
            self.assertEqual(json.loads(result.stdout)['platform'], host)

    def test_corrupt_adapter_or_unknown_platform_fails_check(self):
        import shutil
        for folder in ('.codex-plugin', 'hooks'):
            shutil.copytree(ROOT / folder, self.cwd / folder)
        adapter = self.cwd / 'hooks/codex-hooks.json'
        (self.cwd / 'copy.json').write_bytes(adapter.read_bytes())
        adapter.unlink()
        adapter.symlink_to(self.cwd / 'copy.json')
        for host in ('codex', 'unknown'):
            result = subprocess.run(['/usr/bin/python3', '-ISB', str(self.cwd / 'hooks/session.py'),
                                     '--check', host], capture_output=True, timeout=2)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, b'')
            self.assertIn(b'Check host', result.stderr)

    def test_input_never_closed(self):
        with subprocess.Popen(['/usr/bin/python3', '-ISB', str(ROOT / 'hooks/session.py'),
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
        for host in HOSTS:
            once = self.invoke(host, 'SessionStart', START)
            self.assertEqual(once, self.invoke(host, 'SessionStart', START, 'start'))
            msg = json.loads(once)['hookSpecificOutput']
            self.assertEqual(msg['hookEventName'], 'SessionStart')
            for text in ('pnpm', 'npm', 'multiple', 'megapack-router'):
                self.assertIn(text, msg['additionalContext'])
            for text in ('private', 'bun', 'yarn'):
                self.assertNotIn(text, msg['additionalContext'])
            compact = START.replace(b'startup', b'compact')
            self.assertIn(b'compaction', self.invoke(host, 'SessionStart', compact))
        self.assertEqual(sorted(self.cwd.iterdir()), before)

    def test_wrong_event_bad_payload_and_opt_out_are_quiet(self):
        for host in HOSTS:
            for data in (b'', b'[]', b'{', b'\xff', b'{}', STOP, b'[' * 2000 + b']' * 2000,
                         START + b' ' * 65536, START.replace(b'"startup"', b'[]')):
                self.assertEqual(self.invoke(host, 'SessionStart', data), b'')
            for mode in ('', '0', 'stop', 'invalid'):
                self.assertEqual(self.invoke(host, 'SessionStart', START, mode), b'')
            for root in ('', '.', 'missing'):
                self.assertEqual(self.invoke(host, 'SessionStart', START, root=root), b'')

    def test_stop_only_warns_for_real_git_state(self):
        git = self.cwd / '.git'
        git.mkdir()
        marker = git / 'MERGE_HEAD'
        marker.symlink_to(ROOT / 'README.md')
        for host in HOSTS:
            self.assertEqual(self.invoke(host, 'Stop', STOP), b'')
        marker.unlink()
        marker.write_text('private')
        for host in HOSTS:
            payload = json.dumps(dict(json.loads(STOP), last_assistant_message='private',
                                      cwd='/', transcript_path='/never-open')).encode()
            output = self.invoke(host, 'Stop', payload)
            self.assertEqual(output, self.invoke(host, 'Stop', STOP, 'stop'))
            self.assertEqual(list(json.loads(output)), ['systemMessage'])
            self.assertIn(b'merge', output)
            self.assertNotIn(b'private', output)
            self.assertEqual(self.invoke(host, 'Stop', STOP, 'start'), b'')
            self.assertEqual(self.invoke(host, 'Stop', STOP.replace(b'false', b'true')), b'')
        git.rename(self.cwd / 'elsewhere')
        git.symlink_to('elsewhere', target_is_directory=True)
        for host in HOSTS:
            self.assertEqual(self.invoke(host, 'Stop', STOP), b'')

    def test_timings(self):
        for host in HOSTS:
            for event, data in [('SessionStart', START), ('Stop', STOP)]:
                times = []
                for _ in range(10):
                    start = time.monotonic()
                    output = self.invoke(host, event, data)
                    times.append((time.monotonic() - start) * 1000)
                print(f'{host} {event}: n=10 median={statistics.median(times):.1f}ms '
                      f'max={max(times):.1f}ms output={len(output)}B')


if __name__ == '__main__':
    unittest.main()
