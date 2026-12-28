"""Real local observations for hundredx-38, 106 and 96. No upstream tools or review service."""
from contextlib import contextmanager
import csv
from hashlib import sha256
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from test_host_process import fixture_run


HX = Path(__file__).resolve().parents[1] / 'toolkit/hundredx/100x.py'
PLAYWRIGHT = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')
BROWSER = unittest.skipUnless(PLAYWRIGHT, 'Set MEGAPACK_TEST_PLAYWRIGHT to a trusted absolute package directory')
SERVER = '''from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
class Invoices(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/invoices': return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(Path('page.html').read_bytes())
with ThreadingHTTPServer(('127.0.0.1', 0), Invoices) as server:
    print(server.server_port, flush=True)
    server.serve_forever()
'''
TEMPLATE = r'''<!doctype html><meta charset="utf-8"><title>Invoices</title>
<style>body{margin:24px;font:16px system-ui}select,button{font:inherit;padding:10px}</style>
<h1>Invoices</h1><label>Month <select id="month"><option value="2026-04">April</option>
<option value="2026-03">March</option></select></label>
<button onclick="downloadCsv()">Download CSV</button>
<script>
function downloadCsv() {
  const month = document.querySelector('select').value;
  const rows = INVOICE_DATA.filter(([date]) => date.startsWith(month));
  const quote = s => '"' + s.replaceAll('"', '""') + '"';
  const csv = ['Date,Customer', ...rows.map(row => row.map(quote).join(','))].join('\r\n');
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8'}));
  link.download = month + '.csv'; link.click();
}
</script>'''
DATA = [['2026-02-28', 'Previous'], ['2026-03-01', 'Café, "North"'], ['2026-03-31', 'South'], ['2026-04-01', 'Next']]
MARCH = [['Date', 'Customer'], ['2026-03-01', 'Café, "North"'], ['2026-03-31', 'South']]
PAGE = TEMPLATE.replace('INVOICE_DATA', json.dumps(DATA, ensure_ascii=False, separators=(',', ':')))
DRIVER = '''const [pkg, url, width] = process.argv.slice(1);
const {chromium} = require(pkg);
(async () => {
  const browser = await chromium.launch({channel:'chrome', chromiumSandbox:true,handleSIGTERM:true,
    args:['--no-proxy-server','--disable-background-networking']});
  try {
    const phone = width === '390';
    const page = await browser.newPage({viewport:{width:+width, height:phone ? 844 : 900},
      deviceScaleFactor:phone ? 3 : 1, hasTouch:phone, serviceWorkers:'block', acceptDownloads:true});
    page.setDefaultTimeout(5000);
    await page.route('**/*', r => r.request().url() === url ? r.continue() : r.abort());
    if ((await page.goto(url)).status() !== 200) throw Error('Invoices not served');
    await page.getByRole('heading', {name:'Invoices'}).waitFor();
    await page.getByLabel('Month').selectOption({label:'March'});
    const button = page.getByRole('button', {name:'Download CSV'});
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({path:'invoices.png'});
    if (!await button.count()) return console.log('missing button');
    const [file] = await Promise.all([page.waitForEvent('download'), button.click()]);
    await file.saveAs('download.csv');
    console.log(file.suggestedFilename());
  } finally { await browser.close(); }
})();'''


class HostApp(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.root = Path(private.name).resolve()
        self.repo = self.root / 'app'
        self.repo.mkdir()
        self.env = dict(HOME=private.name, TMPDIR=private.name, PATH=os.defpath,
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_ALLOW_PROTOCOL='', GIT_TERMINAL_PROMPT='0')
        self.git('init', '-q')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.commit(**{'.gitignore': '.worktrees/\n', 'server.py': SERVER, 'owner.txt': 'original'})

    def command(self, *args, cwd=None, code=0, **env):
        # Trust only absolute host search entries, never a fixture-relative bin or the whole host PATH.
        if args[0] in ('git', 'node', 'npm'):
            search = os.pathsep.join(p for p in os.get_exec_path() if os.path.isabs(p))
            tools = {}
            for name in ('node', 'npm') if args[0] == 'npm' else args[:1]:
                tools[name] = shutil.which(name, path=search)
                if not tools[name]:
                    raise FileNotFoundError(f'Host app test requires {name} on a trusted absolute PATH')
            env['PATH'] = os.pathsep.join([*(os.path.dirname(p) for p in tools.values()), os.defpath])
            args = (tools[args[0]], *args[1:])
        run = fixture_run(args, cwd=cwd or self.root, env=self.env | env, text=True, timeout=45)
        self.assertEqual(run.returncode, code, run.stderr + run.stdout[:400])
        return (run.stdout or run.stderr).rstrip()

    def git(self, *args, cwd=None):
        return self.command('git', *args, cwd=cwd or self.repo)

    def commit(self, **files):
        for name, text in files.items():
            (self.repo / name).write_text(text, encoding='utf-8')
        self.git('add', '--', *files)
        self.git('commit', '-qm', 'Fixture revision', '--only', '--', *files)
        return self.git('rev-parse', 'HEAD')

    @contextmanager
    def serve(self, checkout):
        child = subprocess.Popen([sys.executable, '-IB', 'server.py'], cwd=checkout, env=self.env,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        with child.stdout, child.stderr:
            try:
                self.assertTrue(select.select([child.stdout], [], [], 5)[0], 'server readiness timeout')
                yield int(child.stdout.readline())
            finally:
                child.terminate()
                try:
                    child.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=3)

    def proof(self, *args, code=0):
        return json.loads(self.command(sys.executable, '-IB', HX, 'proof', *args, code=code))

    def observe(self, rev, actual, expected, status):
        step = '--before' if status == 'need-after' else '--after'
        result = self.proof('try', step, 'invoices', rev, actual, '--expect', expected, code=int(status == 'failed'))
        self.assertEqual(result['proof']['status'], status)
        row = self.proof('report')['events'][-1]
        self.assertEqual((row['revision'], row['observed'], row['outcome']),
                         (rev, actual, 'pass' if actual == expected else 'fail'))

    def test_fixture_tools_use_nonstandard_absolute_directories(self):
        for name in ('node', 'npm'):
            tool = self.root / name / name
            tool.parent.mkdir()
            tool.write_text('#!/bin/sh\nprintf "%s\\n" "$0" "$PATH"\n')
            tool.chmod(0o700)
        with patch.dict(os.environ, PATH=f'.:{self.root}/node:relative:{self.root}/npm'):
            for name in ('node', 'npm'):
                output = self.command(name, '--version').splitlines()
                self.assertEqual(output[0], str(self.root / name / name))
                self.assertIn(str(self.root / 'node'), output[1].split(os.pathsep))
                self.assertTrue(all(os.path.isabs(p) for p in output[1].split(os.pathsep)))
        with patch.dict(os.environ, PATH=str(self.root / 'node')), self.assertRaisesRegex(FileNotFoundError, 'npm'):
            self.command('npm', '--version')

    def test_server_reaps_child_ignoring_sigterm(self):
        # An alarm bounds even a regression to Popen.__exit__'s unconditional wait.
        (self.repo / 'server.py').write_text('''import os, signal
signal.signal(signal.SIGTERM, signal.SIG_IGN)
signal.alarm(7)
with open('pid', 'w') as f: f.write(str(os.getpid()))
''' + SERVER)
        with self.serve(self.repo):
            pid = int((self.repo / 'pid').read_text())
            start = time.monotonic()
        self.assertLess(time.monotonic() - start, 6, 'shutdown relied on the child alarm')
        with self.assertRaises(ChildProcessError):
            os.waitpid(pid, os.WNOHANG)

    def test_http_revisions_require_status_and_body_and_preserve_owner_edits(self):
        owner = self.repo / 'owner.txt'
        owner.write_text('staged')
        self.git('add', '--', owner)
        owner.write_text('in progress')
        expected = '200 Invoices'
        self.proof('start', 'fix', 'invoices', 'Invoices unavailable', expected)
        for status, body, state in [(500, 'Unavailable', 'need-after'), (200, 'Unavailable', 'failed'),
                                    (500, 'Invoices', 'failed'), (200, 'Invoices', 'reported-pass')]:
            rev = self.commit(**{'server.py': SERVER.replace('(200)', f'({status})'), 'page.html': body})
            with self.serve(self.repo) as port:
                client = HTTPConnection('127.0.0.1', port, timeout=5)
                try:
                    client.request('GET', '/invoices')
                    response = client.getresponse()
                    observed = f'{response.status} {response.read().decode()}'
                finally:
                    client.close()
            self.assertEqual(observed, f'{status} {body}')
            self.observe(rev, observed, expected, state)
            self.assertEqual(self.git('status', '--porcelain'), 'MM owner.txt')
            self.assertEqual((self.git('show', 'HEAD:owner.txt'), self.git('show', ':owner.txt'), owner.read_text()),
                             ('original', 'staged', 'in progress'))

    def download(self, port, name, width=1440):
        self.assertTrue(Path(PLAYWRIGHT).is_absolute())
        out = self.root / name
        out.mkdir(mode=0o700)
        file = self.command('node', '-e', DRIVER, PLAYWRIGHT, f'http://127.0.0.1:{port}/invoices', str(width), cwd=out)
        png = (out / 'invoices.png').read_bytes()
        self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n')
        self.assertEqual(struct.unpack('>II', png[16:24]), (1170, 2532) if width == 390 else (1440, 900))
        if file == 'missing button':
            self.assertFalse((out / 'download.csv').exists())
            return file
        self.assertEqual(file, '2026-03.csv')
        with (out / 'download.csv').open(encoding='utf-8', newline='') as stream:
            return list(csv.reader(stream, strict=True))

    @BROWSER
    def test_chrome_csv_proof_rejects_extra_month_before_filtered_download(self):
        expected = json.dumps(MARCH)
        self.proof('start', 'feature', 'invoices', 'Download March invoices', expected)
        missing = PAGE.replace('<button onclick="downloadCsv()">Download CSV</button>', '')
        for page, rows, state in [(missing, 'missing button', 'need-after'),
                                  (PAGE.replace('date.startsWith(month)', 'date >= month'), MARCH + [DATA[-1]], 'failed'),
                                  (PAGE, MARCH, 'reported-pass')]:
            rev = self.commit(**{'page.html': page})
            with self.serve(self.repo) as port:
                observed = self.download(port, rev)
            self.assertEqual(observed, rows)
            self.observe(rev, json.dumps(observed), expected, state)
        self.assertEqual([e['op'] for e in self.proof('report')['events']], ['start', 'before', 'after', 'after'])

    @BROWSER
    def test_wrapup_from_clean_detached_build_and_verify_saved_shots(self):
        # Only a local, locked data package. No registry, lifecycle scripts or shared cache.
        pkg = {'name': 'fixture', 'private': True, 'dependencies': {'invoice-data': 'file:vendor'}}
        vendor = {'name': 'invoice-data', 'version': '1.0.0', 'main': 'rows.json'}
        lock = {'lockfileVersion': 3, 'packages': {'': pkg, 'vendor': vendor,
                'node_modules/invoice-data': {'resolved': 'vendor', 'link': True}}}
        (self.repo / 'vendor').mkdir()
        rev = self.commit(**{'package.json': json.dumps(pkg), 'package-lock.json': json.dumps(lock),
                             'vendor/package.json': json.dumps(vendor), 'vendor/rows.json': json.dumps(DATA),
                             'template.html': TEMPLATE, 'build.cjs': '''const fs = require('node:fs');
const data = require('./node_modules/invoice-data');
fs.writeFileSync('page.html', fs.readFileSync('template.html','utf8').replace('INVOICE_DATA', JSON.stringify(data)));'''})
        check = self.repo / '.worktrees/wrapup-check'
        self.git('worktree', 'add', '--detach', check, rev)

        def clean():
            self.assertIn(f'worktree {check}\nHEAD {rev}\ndetached', self.git('worktree', 'list', '--porcelain'))
            self.assertEqual(self.git('rev-parse', '--show-toplevel', cwd=check), str(check))
            self.assertEqual(self.git('status', '--porcelain', '--untracked-files=all', '--ignored', cwd=check), '')

        clean()
        self.assertIn("Cannot find module './node_modules/invoice-data'", self.command('node', 'build.cjs', cwd=check, code=1))
        self.command('npm', 'ci', '--offline', '--no-audit', '--no-fund', '--ignore-scripts', cwd=check,
                     npm_config_userconfig=os.devnull, npm_config_globalconfig=str(self.root / 'empty-npmrc'),
                     npm_config_update_notifier='false', npm_config_cache=str(self.root / 'cache'))
        self.command('node', 'build.cjs', cwd=check)
        self.assertEqual((check / 'page.html').read_bytes(), PAGE.encode())
        captures = self.root / 'captures'
        captures.mkdir(mode=0o700)
        shutil.copyfile(check / 'page.html', captures / 'page.html')
        with self.serve(check) as port:
            for width in (390, 1440):
                self.assertEqual(self.download(port, f'live-{width}', width), MARCH)
        manifest = json.loads(self.command(sys.executable, '-IB', HX, 'shots', 'page.html', '--label', 'wrapup',
                                           '--matrix', 'mockup', '--playwright', PLAYWRIGHT, cwd=captures, MEGAPACK_TRUST_PAGE='1'))
        saved = self.root / '.100x/shots' / f'wrapup-{rev}'
        saved.mkdir(mode=0o700, parents=True)
        for name in ('shots.json', 'shot-390x844.png', 'shot-1440x900.png'):
            shutil.copyfile(captures / name, saved / name)
            self.assertEqual((saved / name).read_bytes(), (captures / name).read_bytes())
        self.assertEqual(json.loads((saved / 'shots.json').read_text()), manifest)
        self.assertEqual((manifest['label'], manifest['matrix'], manifest['visualReview']), ('wrapup', 'mockup', 'required'))
        for row, (w, h, scale) in zip(manifest['receipts'], [(390, 844, 3), (1440, 900, 1)], strict=True):
            self.assertEqual((row['file'], row['deviceScaleFactor'], row['overflow']), (f'shot-{w}x{h}.png', scale, 0))
            png = (saved / row['file']).read_bytes()
            self.assertEqual(struct.unpack('>II', png[16:24]), (w * scale, h * scale))
            self.assertEqual(sha256(png).hexdigest(), row['sha256'])
        outputs = ('page.html', 'node_modules/invoice-data', 'node_modules/.package-lock.json')
        state = self.git('status', '--porcelain', '--untracked-files=all', '--ignored', cwd=check)
        self.assertCountEqual(state.splitlines(), ['?? ' + path for path in outputs])
        for output in outputs:
            (check / output).unlink()
        (check / 'node_modules').rmdir()
        clean()
        self.git('worktree', 'remove', check)
        self.assertFalse(check.exists())
        self.assertNotIn(str(check), self.git('worktree', 'list', '--porcelain'))
        self.assertEqual(self.git('tag', '--list'), '')


if __name__ == '__main__':
    unittest.main()
