"""Bound commands from the disposable host trials, including encoder children."""
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest


def stop_owned(child, grace=3):
    # Only session leaders created here. Keep the leader unreaped until the final
    # signal: closed pipes do not imply that a redirected encoder has exited.
    if child.returncode is not None:
        return []
    forced = []
    try:
        os.killpg(child.pid, signal.SIGTERM)
        time.sleep(grace)  # let Playwright close Chrome normally
        # A blocked Node driver cannot process SIGTERM. Only consider direct
        # children that are themselves group leaders and still belong to it.
        peers = subprocess.run(['/usr/bin/pgrep', '-P', str(child.pid)], capture_output=True, timeout=2)
        if peers.returncode not in (0, 1):
            raise RuntimeError('cannot inspect owned fixture children')
        for pid in map(int, peers.stdout.split()):
            info = subprocess.run(['/bin/ps', '-p', str(pid), '-o', 'ppid=,pgid='],
                                  capture_output=True, timeout=2)
            if info.returncode == 0 and info.stdout.split() == [str(child.pid).encode(), str(pid).encode()]:
                try:
                    os.killpg(pid, signal.SIGKILL)
                    forced.append(pid)
                except ProcessLookupError:
                    pass
    finally:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except PermissionError:
            # Darwin can report EPERM for a group with only a zombie leader.
            if child.poll() is None:
                raise
        finally:
            child.wait(timeout=3)
    return forced


def fixture_run(args, *, cwd, env, timeout, data=None, text=False, check=False):
    child = subprocess.Popen(args, cwd=cwd, env=env, text=text, start_new_session=True,
                             stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        out, err = child.communicate(data, timeout=timeout)
    except BaseException:
        stop_owned(child)
        raise
    finally:
        for stream in (child.stdin, child.stdout, child.stderr):
            if stream is not None:
                stream.close()
    result = subprocess.CompletedProcess(args, child.returncode, out, err)
    if check:
        result.check_returncode()
    return result


class HostProcess(unittest.TestCase):
    def test_timeout_reaps_driver_and_interrupts_stalled_encoder(self):
        # A grandchild redirects its pipes and ignores TERM. An alarm bounds a regression.
        stall = '''import os, signal, sys
signal.signal(signal.SIGTERM, signal.SIG_IGN)
signal.alarm(8)
os.write(int(sys.argv[1]), b'R')
signal.pause()'''
        parent = '''import subprocess, sys
subprocess.run([sys.executable,'-IBc',*sys.argv[1:]], pass_fds=(int(sys.argv[2]),), capture_output=True)'''
        read, write = os.pipe()
        with os.fdopen(read, 'rb') as witness, tempfile.TemporaryDirectory() as root:
            with os.fdopen(write, 'wb'):
                child = subprocess.Popen([sys.executable, '-IBc', parent, stall, str(write)], cwd=root,
                                         env={'HOME': root, 'TMPDIR': root}, start_new_session=True,
                                         pass_fds=(write,), stdout=subprocess.PIPE)
            with child.stdout:
                try:
                    self.assertTrue(select.select([witness], [], [], 5)[0])
                    self.assertEqual(witness.read(1), b'R')
                finally:
                    stop_owned(child, grace=.3)
            self.assertEqual(child.returncode, -signal.SIGTERM)
            with self.assertRaises(ChildProcessError):
                os.waitpid(child.pid, os.WNOHANG)
            # EOF proves both processes closed their copies, without probing a recycled PID.
            self.assertTrue(select.select([witness], [], [], 2)[0])
            self.assertEqual(witness.read(1), b'')

    def test_timeout_gives_playwright_time_to_close_chrome(self):
        self.browser_shutdown(blocked=False)

    def test_timeout_closes_chrome_even_if_node_cannot_handle_signals(self):
        self.browser_shutdown(blocked=True)

    def browser_shutdown(self, *, blocked):
        pkg = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')
        if not pkg or not Path(pkg).is_absolute():
            self.skipTest('requires approved Playwright')
        js = '''(async () => {
          const b = await require(process.argv[1]).chromium.launch({channel:'chrome',chromiumSandbox:true,handleSIGTERM:true});
          b.on('disconnected', () => require('node:fs').writeFileSync('closed','yes'));
          const session = await b.newBrowserCDPSession();
          const {processInfo} = await session.send('SystemInfo.getProcessInfo');
          console.log(processInfo.find(p => p.type === 'browser').id);
          if (process.argv[2] === 'block') Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,15000);
          setTimeout(() => b.close(), 15000).unref();
        })();'''
        with tempfile.TemporaryDirectory() as root:
            child = subprocess.Popen(['node', '-e', js, pkg, 'block' if blocked else 'normal'], cwd=root,
                                     start_new_session=True, stdout=subprocess.PIPE,
                                     env=dict(HOME=root, TMPDIR=root, PATH=os.environ['PATH']))
            with child.stdout:
                try:
                    self.assertTrue(select.select([child.stdout], [], [], 15)[0])
                    browser = int(child.stdout.readline())  # observation only, never used as a signal target
                finally:
                    forced = stop_owned(child, grace=.5 if blocked else 3)
            until = time.monotonic() + 3
            while time.monotonic() < until:
                try:
                    os.getpgid(browser)
                except ProcessLookupError:
                    break
                time.sleep(.05)
            else:
                self.fail('browser survived driver shutdown')
            if blocked:
                self.assertIn(browser, forced)
                self.assertEqual(child.returncode, -signal.SIGKILL)
            else:
                self.assertEqual((Path(root) / 'closed').read_text(), 'yes')
