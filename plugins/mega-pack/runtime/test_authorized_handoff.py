"""Use real journal / profile checks with a local recording host. Never contact a provider."""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import socket
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parent
HX = ROOT.parent / 'toolkit/hundredx'
FIX = runpy.run_path(str(ROOT / 'test_bakeoff_init.py'))
PROFILES = runpy.run_path(str(ROOT / 'test_profiles.py'))
BAKE = runpy.run_path(str(HX / 'bakeoff.py'))
CONTROL = runpy.run_path(str(HX / 'control.py'))


class Operator(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.root = Path(folder.name).resolve()
        os.chdir(self.root)

    def call(self, name, *args, data=None, rc=0):
        raw = data if isinstance(data, str) else json.dumps(data)
        proc = subprocess.run([sys.executable, '-IB', HX / name, *args], input=raw, capture_output=True,
                              text=True, timeout=10)
        self.assertEqual(proc.returncode, rc, proc.stderr)
        return proc

    def cli(self, *args, **options):
        return json.loads(self.call('100x.py', 'eval', 'bakeoff', *args, **options).stdout)

    def init(self):
        status = self.cli(*FIX['INIT'], data=FIX['fixture'](self.root))
        self.run_id = ('trial', status['seal'])
        return status['next']

    def start(self, job, preview, fn):
        return BAKE['start_approved'](*self.run_id, job, approved_mission=preview['mission'],
                                      approved_usd_cents=preview['usd_cents'], start=fn)

    def connect(self, handler, quote=None):
        # An actual private socket, with a synthetic peer instead of a model or service.
        client, peer = socket.socketpair()
        self.addCleanup(client.close)
        self.addCleanup(peer.close)
        peer.settimeout(3)
        return CONTROL['LocalHost'](client, quote=quote), self.pool.submit(handler, peer)

    def exchange(self, peer, respond):
        with peer.makefile('rb', buffering=0) as stream:
            n = int.from_bytes(stream.read(4), 'big')
            self.assertTrue(0 < n <= 4 << 20)
            buf = bytearray()
            while len(buf) < n:
                part = stream.read(n - len(buf))
                self.assertTrue(part)
                buf.extend(part)
        packet = json.loads(buf)
        self.assertEqual(packet['version'], 1)
        ack = hashlib.sha256(buf).hexdigest()
        data = respond(packet)
        raw = data if type(data) is bytes else json.dumps(dict(ack=ack, result=data)).encode()
        frame = len(raw).to_bytes(4, 'big') + raw
        peer.sendall(frame[:2])
        peer.sendall(frame[2:])
        return packet

    def test_connected_review_starts_only_the_authorized_job(self):
        p = PROFILES['CURSOR']
        self.call('control.py', 'config', *PROFILES['role_args']('review', p), '--reviewed', data=PROFILES['LIST'])
        task = 'Inspect café spacing.\n'.encode()
        bound = dict(session='session-7', profile=p, max_mode=False, has_command=False)
        def serve(peer):
            bind = self.exchange(peer, lambda _: bound)
            review = self.exchange(peer, lambda _: 'job-42')
            return bind, review
        with ThreadPoolExecutor(1) as self.pool:
            host, result = self.connect(serve)
            snapshot = dict(session='session-7', revision='v4', has_command=True)
            route = CONTROL['bind_review_once'](host, snapshot=snapshot,
                approval=dict(session='session-7', revision='v4', replace_command=True, profile=p))
            approval = dict(session='session-7', profile=p, lens='ship', task_sha256=hashlib.sha256(task).hexdigest())
            handle = CONTROL['start_review_once'](host, bound=route, approval=approval, task=task, history=[])
            self.assertEqual(handle, 'job-42')
            bind, review = result.result()
        self.assertEqual(bind['op'], 'bind')
        self.assertNotIn('task_b64', bind)
        self.assertTrue(bind['request']['replace_command'])
        self.assertEqual(bind['request']['expected_revision'], 'v4')
        self.assertEqual(review['op'], 'review')
        self.assertEqual(base64.b64decode(review['task_b64'], validate=True), task)
        for k in ('profile', 'lens', 'session', 'task_sha256'):
            self.assertEqual(review['request'][k], approval[k])
        self.assertIs(review['request']['max_mode'], False)
        self.assertEqual(review['request']['block_until_ms'], 0)
        self.assertGreaterEqual(review['request']['timeout_seconds'], 900)

    def test_connected_pilot_passes_bytes_not_controller_paths(self):
        job = self.init()
        service = FIX['Bakeoff']()
        service.number = 0
        roles = []
        with ThreadPoolExecutor(1) as self.pool:
            for _ in range(14):
                preview = self.cli('preview', *self.run_id, job)
                grant = (preview['mission'], preview['usd_cents'])
                host, result = self.connect(lambda peer: self.exchange(peer, lambda _: 'started-' + job), grant)
                self.assertEqual(self.start(job, preview, host.start_once), 'started-' + job)
                packet = result.result()
                self.assertEqual((packet['op'], packet['mission'], packet['usd_cents']), ('compare', *grant))
                request = preview['request'].copy()
                raw = (self.root / request.pop('task_file')).read_bytes()
                self.assertEqual(packet['request'], request)
                self.assertEqual(base64.b64decode(packet['task_b64'], validate=True), raw)
                roles.append(request['role'])
                with self.assertRaises(CONTROL['Invalid']):
                    host.start_once(grant[0], preview['request'], raw, usd_cents=grant[1])
                receipt = service.envelope(self.cli('request', *self.run_id, job))
                status = self.cli('submit', *self.run_id, job, data=receipt)
                job = status['next']
        self.assertEqual(roles, ['arm'] * 6 + ['judge'] * 8)
        self.assertEqual(status['state'], 'complete')

    def test_incompatible_host_does_not_consume_the_mission(self):
        job = self.init()
        preview = self.cli('preview', *self.run_id, job)
        def old(mission, request, task):
            self.fail('must not enter an unpriced adapter')
        from functools import wraps
        @wraps(old)
        def traced(*args, **kwargs):
            return old(*args, **kwargs)
        for incompatible in (old, traced):
            with self.assertRaisesRegex(BAKE['Invalid'], 'usd_cents'):
                self.start(job, preview, incompatible)
        status = self.cli('status', *self.run_id)
        self.assertIsNone(status['outstanding'])
        self.assertEqual(status['next'], job)
        self.assertEqual(self.cli('preview', *self.run_id, job), preview)
        self.assertEqual(self.start(job, preview, lambda m, r, t, *, usd_cents: usd_cents), preview['usd_cents'])

    def test_handle_contract_checks_both_boundaries_and_refuses_replays(self):
        job = self.init()
        p = self.cli('preview', *self.run_id, job)
        task = (self.root / p['request']['task_file']).read_bytes()
        quote = (p['mission'], p['usd_cents'])
        with ThreadPoolExecutor(1) as self.pool:
            for handle in ('a', 'a' + '.:-_' * 31 + 'xyz', 'x' * 129, 'jobs/1', '', '-1'):
                host, result = self.connect(lambda peer: self.exchange(peer, lambda _: handle), quote)
                def send():
                    return host.start_once(quote[0], p['request'], task, usd_cents=quote[1])
                if handle in ('a', 'a' + '.:-_' * 31 + 'xyz'):
                    self.assertEqual(send(), handle)
                else:
                    with self.assertRaisesRegex(CONTROL['Invalid'], 'host handle'):
                        send()
                result.result()
                with self.assertRaisesRegex(CONTROL['Invalid'], 'already used'):
                    send()

    def test_connected_channel_rejects_bad_ack_without_resend(self):
        job = self.init()
        preview = self.cli('preview', *self.run_id, job)
        grant = (preview['mission'], preview['usd_cents'])
        with ThreadPoolExecutor(1) as self.pool:
            def stale(peer):
                return self.exchange(peer, lambda _: b'{"ack":"stale","result":"id"}'), peer
            host, result = self.connect(stale, grant)
            with self.assertRaises(CONTROL['Invalid']):
                self.start(job, preview, host.start_once)
            packet, peer = result.result()
            self.assertEqual(packet['mission'], grant[0])
            self.assertEqual(self.cli('status', *self.run_id)['outstanding']['mission'], grant[0])
            with self.assertRaises(BAKE['Invalid']):
                self.start(job, preview, host.start_once)
            peer.setblocking(False)
            def check_no_extra_bytes():
                with self.assertRaises(BlockingIOError):
                    peer.recv(1)
            check_no_extra_bytes()
            raw = json.dumps(packet).encode()
            host._stream.sendall(len(raw).to_bytes(4, 'big') + raw)
            with self.assertRaisesRegex(AssertionError, 'BlockingIOError not raised'):
                check_no_extra_bytes()
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tcp:
            with self.assertRaises(CONTROL['Invalid']):
                CONTROL['LocalHost'](tcp)

    def test_one_operator_decision_per_arm_or_judge_on_real_private_journal(self):
        job = self.init()
        started = []

        def host(mission, request, raw, *, usd_cents):
            self.assertEqual(usd_cents, 100 if request['role'] == 'arm' else 50)
            self.assertEqual(self.cli('status', *self.run_id)['outstanding'], dict(job=job, mission=mission))
            self.assertEqual(request['task_sha256'], hashlib.sha256(raw).hexdigest())
            self.assertEqual((request['context'], request['max_mode']), ('300k', False))
            self.assertNotIn('keys', json.loads(raw))
            if request['role'] == 'judge':
                self.assertNotIn('guidance', json.loads(raw))
                self.assertEqual(set(request['inputs']), {'A', 'B'})
            self.assertEqual(request['job'], job)
            started.append(request['role'])
            return 'local-handle'

        service = FIX['Bakeoff']()
        service.number = 0
        for index in range(14):
            preview = self.cli('preview', *self.run_id, job)
            self.assertEqual(preview['usd_cents'], 100 if index < 6 else 50)
            self.assertNotIn('Private treatment', json.dumps(preview))
            self.assertIsNone(self.cli('status', *self.run_id)['outstanding'])
            self.assertEqual(self.start(job, preview, host), 'local-handle')
            with self.assertRaises(BAKE['Invalid']):
                self.start(job, preview, host)
            packet = self.cli('request', *self.run_id, job)
            self.assertEqual(packet['mission'], preview['mission'])
            result = self.cli('submit', *self.run_id, job, data=service.envelope(packet))
            job = result['next']
        self.assertEqual(result['state'], 'complete')
        self.assertEqual(started, ['arm'] * 6 + ['judge'] * 8)

    def test_no_implicit_approval_and_no_replay_after_unknown_host_outcome(self):
        job = self.init()
        p = self.cli('preview', *self.run_id, job)
        host = Mock(side_effect=TimeoutError)
        for bad in [dict(usd_cents=True), dict(usd_cents=0), dict(mission='0' * 64)]:
            with self.assertRaises(BAKE['Invalid']):
                self.start(job, p | bad, host)
        with self.assertRaises(BAKE['Invalid']):
            self.start(job, p, 'never a command')
        host.assert_not_called()
        self.assertIsNone(self.cli('status', *self.run_id)['outstanding'])
        with self.assertRaises(TimeoutError):
            self.start(job, p, host)
        with self.assertRaises(BAKE['Invalid']):
            self.start(job, p, host)
        host.assert_called_once()
        self.assertEqual(self.cli('status', *self.run_id)['outstanding']['mission'], p['mission'])

    def test_cross_chat_handoff_through_compat_cli_is_inert_when_modes_occur(self):
        raw = PROFILES['BRIEF']
        args = ('prompt', '--reviewed', '--where', '~/work/habits', '--with-brief')
        refused = self.call('100x.py', *args, data=raw, rc=1)
        self.assertFalse(refused.stdout)
        result = self.call('100x.py', *args, '--quote-only', data=raw)
        body = json.loads(result.stdout)
        self.assertIs(body['executable'], False)
        self.assertEqual(body['where'], '~/work/habits')
        self.assertIn('Use 3  \n  versions for café.', ''.join(body['lines']))
        self.assertIn('source line 2-3', result.stderr)
        self.assertIn('overnight', result.stderr)
        self.assertFalse(list(self.root.iterdir()))

    def test_start_only_bound_review_with_exact_task_and_remaining_budget(self):
        p = PROFILES['CURSOR']
        self.call('control.py', 'config', *PROFILES['role_args']('review', p), '--reviewed', data=PROFILES['LIST'])
        adapter = Mock()
        task = b'Check the offline fixture and give evidence.'
        permit = dict(session='r-8', profile=p, task_sha256=hashlib.sha256(task).hexdigest(), lens='ship')
        active = dict(session='r-8', profile=p, max_mode=False, has_command=False)
        start = CONTROL['start_review_once']
        for bad in [dict(lens='code'), dict(task_sha256='0'*64), dict(session='r-9'), dict(profile=PROFILES['JUDGE'])]:
            with self.assertRaises(CONTROL['Invalid']):
                start(adapter, bound=active, approval=permit | bad, task=task, history=[])
        with self.assertRaises(CONTROL['Invalid']):
            start(adapter, bound=active | dict(max_mode=True), approval=permit, task=task, history=[])
        adapter.start_review_once.assert_not_called()
        adapter.start_review_once.return_value = 'opaque-id'
        self.assertEqual(start(adapter, bound=active, approval=permit, task=task, history=[]), 'opaque-id')
        sent = adapter.start_review_once.call_args.kwargs
        self.assertEqual((sent['session'], sent['task'], sent['block_until_ms']), ('r-8', task, 0))
        self.assertGreaterEqual(sent['timeout_seconds'], 900)
        self.assertEqual(sent['profile'], p)
        self.assertIs(sent['max_mode'], False)
        with self.assertRaisesRegex(CONTROL['Invalid'], 'already issued'):
            start(adapter, bound=active, approval=permit, task=task, history=[])
        with self.assertRaisesRegex(CONTROL['Invalid'], 'already issued'):
            CONTROL['bind_review_once'](adapter,
                snapshot=dict(session='r-8', revision='rev-4', has_command=True),
                approval=dict(session='r-8', revision='rev-4', replace_command=True, profile=p))
        adapter.bind_review_once.assert_not_called()
        self.call('control.py', 'config', 'set', 'review.enabled', 'false')
        with self.assertRaisesRegex(CONTROL['Invalid'], 'disabled'):
            start(adapter, bound=active | dict(session='r-9'), approval=permit | dict(session='r-9'),
                  task=task, history=[])
        adapter.start_review_once.assert_called_once()

    def test_stopped_run_cannot_consume_a_binding_or_launch_grant(self):
        from datetime import datetime, timedelta, timezone
        p = PROFILES['CURSOR']
        self.call('control.py', 'config', *PROFILES['role_args']('review', p), '--reviewed', data=PROFILES['LIST'])
        deadline = (datetime.now(timezone.utc) + timedelta(hours=2)).replace(microsecond=0)
        self.call('control.py', 'clock', 'set', 'normal', deadline.isoformat())
        self.call('control.py', 'clock', 'stop', 'owner-stop')
        host = Mock()
        task = b'Review after stop'
        with self.assertRaisesRegex(CONTROL['Invalid'], 'expired'):
            CONTROL['bind_review_once'](host,
                snapshot=dict(session='r-15', revision='rev-7', has_command=True),
                approval=dict(session='r-15', revision='rev-7', replace_command=True, profile=p))
        with self.assertRaisesRegex(CONTROL['Invalid'], 'expired'):
            CONTROL['start_review_once'](host, task=task, history=[],
                bound=dict(session='r-15', profile=p, has_command=False, max_mode=False),
                approval=dict(session='r-15', profile=p, lens='ship', task_sha256=hashlib.sha256(task).hexdigest()))
        host.bind_review_once.assert_not_called()
        host.start_review_once.assert_not_called()
        self.assertFalse(list(self.root.glob('.megapack-issued-*')))

    def test_binding_excludes_an_interleaved_start_until_readback(self):
        p = PROFILES['CURSOR']
        self.call('control.py', 'config', *PROFILES['role_args']('review', p), '--reviewed', data=PROFILES['LIST'])
        adapter = Mock()
        task = b'Check the offline fixture.'
        permit = dict(session='r-12', profile=p, task_sha256=hashlib.sha256(task).hexdigest(), lens='ship')
        active = dict(session='r-12', profile=p, max_mode=False, has_command=False)
        def binding(**kwargs):
            # A second controller opens its own descriptor while host binding is in flight.
            with self.assertRaises(BlockingIOError):
                CONTROL['start_review_once'](adapter, bound=active, approval=permit, task=task, history=[])
            return active
        adapter.bind_review_once.side_effect = binding
        result = CONTROL['bind_review_once'](adapter,
            snapshot=dict(session='r-12', revision='rev-9', has_command=False),
            approval=dict(session='r-12', revision='rev-9', profile=p, replace_command=False))
        self.assertEqual(result, active)
        adapter.start_review_once.assert_not_called()
        self.assertFalse(list(self.root.glob('.megapack-issued-*')))
        CONTROL['start_review_once'](adapter, bound=result, approval=permit, task=task, history=[])
        adapter.start_review_once.assert_called_once()

    def test_route_validation_excludes_issue_on_both_accept_and_reject(self):
        from unittest.mock import patch
        p = PROFILES['CURSOR']
        self.call('control.py', 'config', *PROFILES['role_args']('review', p), '--reviewed', data=PROFILES['LIST'])
        bind = CONTROL['bind_review_once']
        validate = CONTROL['check_profile']
        task = b'Check the reviewed snapshot.'
        for session, actual in [('r-good', p), ('r-wrong', PROFILES['JUDGE'])]:
            adapter = Mock()
            readback = dict(actual)
            active = dict(session=session, profile=p, max_mode=False, has_command=False)
            adapter.bind_review_once.return_value = active | dict(profile=readback)
            attempted = []
            def during_validation(row):
                if row is readback:
                    attempted.append(session)
                    with self.assertRaises(BlockingIOError):
                        CONTROL['start_review_once'](adapter, bound=active, task=task, history=[],
                            approval=dict(session=session, profile=p, lens='ship',
                                          task_sha256=hashlib.sha256(task).hexdigest()))
                return validate(row)
            args = dict(snapshot=dict(session=session, revision='v1', has_command=False),
                        approval=dict(session=session, revision='v1', profile=p, replace_command=False))
            with patch.dict(bind.__globals__, check_profile=during_validation):
                if actual == p:
                    self.assertEqual(bind(adapter, **args), active)
                else:
                    with self.assertRaisesRegex(CONTROL['Invalid'], 'unconfirmed review route'):
                        bind(adapter, **args)
            self.assertEqual(attempted, [session])
            adapter.start_review_once.assert_not_called()
            self.assertFalse(list(self.root.glob('.megapack-issued-*')))

    def test_confirmed_session_judge_replaces_only_the_expected_override(self):
        profile = PROFILES['CURSOR']
        args = PROFILES['role_args']('review', profile)
        self.call('control.py', 'config', *args, '--reviewed', data=PROFILES['LIST'])
        config = self.root / '.megapack-100x-control.json'
        before = config.read_bytes()
        approval = dict(profile=profile, session='review-8', revision='rev-3', replace_command=True)
        snapshot = dict(session='review-8', revision='rev-3', has_command=True)
        adapter = Mock()
        observed = dict(profile=profile, session='review-8', has_command=False, max_mode=False)
        adapter.bind_review_once.return_value = observed
        bind = CONTROL['bind_review_once']
        for wrong in [dict(revision='rev-1'), dict(session='review-9'), dict(replace_command=False),
                      dict(replace_command=1), dict(profile=PROFILES['JUDGE'])]:
            with self.assertRaises(CONTROL['Invalid']):
                bind(adapter, snapshot=snapshot, approval=approval | wrong)
        adapter.bind_review_once.assert_not_called()
        self.assertEqual(bind(adapter, snapshot=snapshot, approval=approval), observed)
        adapter.bind_review_once.assert_called_once_with(session='review-8', expected_revision='rev-3',
                                                       replace_command=True, profile=profile, max_mode=False)
        for bad in [dict(has_command=True), dict(max_mode=True), dict(profile=PROFILES['JUDGE']),
                    dict(session='other')]:
            adapter.bind_review_once.return_value = observed | bad
            with self.assertRaises(CONTROL['Invalid']):
                bind(adapter, snapshot=snapshot, approval=approval)
        self.assertEqual(config.read_bytes(), before)
