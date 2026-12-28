"""A single envelope timestamp and row-level timestamps are different contracts."""
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import threading
import unittest


KIT = Path(__file__).resolve().parents[1] / 'toolkit/hundredx'
STAMP = '--field', 'meta.updated_at', '--array', 'data.items'


class Snapshot(unittest.TestCase):
    def setUp(self):
        self.now = datetime.now(timezone.utc)
        self.body = json.dumps({'meta': {'updated_at': self.now.isoformat()},
                                'data': {'items': [{'id': 1}]}}).encode()

    def check(self, body, *args, fail=None, mode='snapshot'):
        result = subprocess.run([sys.executable, '-IB', KIT / 'check.py', mode, *args], input=body,
                                timeout=6, capture_output=True)
        self.assertEqual(result.returncode, 1 if fail else 0, result.stderr)
        self.assertNotIn(b'PRIVATE_SENTINEL', result.stdout + result.stderr)
        if fail:
            self.assertIn(fail, result.stderr.decode())
            self.assertFalse(result.stdout)
        else:
            self.assertIn(b'pass:', result.stdout)

    def test_envelope_is_not_a_row_or_a_literal_dotted_field(self):
        self.check(self.body, *STAMP)
        self.check(self.body, *STAMP, fail='empty or missing records', mode='fresh')
        obj = json.loads(self.body)
        obj['meta.updated_at'] = obj.pop('meta')['updated_at']
        obj['updated_at'] = obj['meta.updated_at']
        self.check(json.dumps(obj).encode())
        self.check(json.dumps(obj).encode(), *STAMP, fail='missing path')
        self.check(json.dumps(obj).encode(), '--field', 'meta.updated_at', mode='fresh')
        self.check(self.body, '--field', 'meta..updated_at', fail='invalid path')
        self.check(self.body, '--array', '', fail='invalid path')
        self.check(self.body, '--field', 'meta.updated_at', '--array', 'data.items.0', fail='missing path')
        self.check(self.body, '--field', 'meta.updated_at', '--array', 'data', fail='array')

    def test_bad_snapshots_fail_without_printing_body_contents(self):
        for hours in (-1, 25):
            obj = json.loads(self.body)
            obj['meta']['updated_at'] = (self.now - timedelta(hours=hours)).isoformat()
            self.check(json.dumps(obj).encode(), *STAMP, fail='outside')
        for raw, reason in [(b'{"a":1,"a":2}', 'duplicate'), (b'{"a":NaN}', 'number'),
                            (b'{"a":1e9999}', 'number'), (b'PRIVATE_SENTINEL', 'JSON'),
                            (b'null', 'object'), (b'x' * (1024**2 + 1), '1 MiB')]:
            self.check(raw, *STAMP, fail=reason)
        self.check(self.body.replace(b'[{"id": 1}]', b'[]'), *STAMP, fail='array')
        self.check(self.body, *STAMP, '--max-age-hours', 'nan', fail='positive')
        self.check(self.body, *STAMP, '--curl-status', fail='transfer')
        self.check(self.body + b'\n200 28', *STAMP, '--curl-status', fail='transfer')

    def test_real_loopback_transfers_reject_redirects_errors_and_incomplete_bodies(self):
        body = self.body
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                requests.append(self.path)
                self.send_response({'/redirect': 302, '/error': 503}.get(self.path, 200))
                if self.path == '/redirect':
                    self.send_header('Location', '/should-not-run')
                self.send_header('Content-Length', str(len(body) + int(self.path == '/short')))
                self.end_headers()
                self.wfile.write(body)

        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, args=(.01,), daemon=True)
            thread.start()
            try:
                for path in ('/ok', '/redirect', '/error', '/short'):
                    result = subprocess.run(['curl', '-q', '--globoff', '--silent', '--noproxy', '*',
                                             '--proto', '=http', '--max-time', '10', '--max-filesize', '1048576',
                                             '--write-out', r'\n%{response_code} %{exitcode}', '--',
                                             f'http://127.0.0.1:{server.server_port}{path}'],
                                            timeout=12, capture_output=True)
                    self.assertEqual(result.returncode != 0, path == '/short')
                    self.check(result.stdout, *STAMP, '--curl-status', fail=None if path == '/ok' else 'transfer')
            finally:
                server.shutdown()
                thread.join(3)
        self.assertEqual(requests, ['/ok', '/redirect', '/error', '/short'])
