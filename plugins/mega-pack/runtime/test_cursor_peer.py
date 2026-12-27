"""Exercise the real Python client and Node peer over a socketpair. Fake only the SDK."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import socket
import subprocess
import sys
import signal
from unittest.mock import patch
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
HX = ROOT.parent / 'toolkit/hundredx'
PEER = HX / 'cursor-review.mjs'
CONTROL = runpy.run_path(str(HX / 'control.py'))
PROFILES = runpy.run_path(str(ROOT / 'test_profiles.py'))
PROFILE = PROFILES['CURSOR']
TASK = 'Inspect the attached patch. Café ☕\n'.encode()
DIGEST = hashlib.sha256(TASK).hexdigest()
FAKE = r'''
import { Socket } from 'node:net';
import { pathToFileURL } from 'node:url';
const { serveReview } = await import(pathToFileURL(process.argv[1]));
const channel = new Socket({fd:Number(process.argv[2]),readable:true,writable:true});
const [grant, scenario] = JSON.parse(process.argv[3]);
if (scenario==='late-end') {
  const read = channel.read.bind(channel);
  channel.read = n => {
    const bytes = read(n);
    if (bytes?.length === 2) channel.write('D'); // Peer may now end its write side.
    return bytes;
  };
}
const params = Object.entries(grant.profile.options).map(([id,value])=>({id,value}));
const variant = { params, isMaxMode:scenario === 'max' };
if(scenario==='unlisted')delete variant.isMaxMode;
const catalog = [{id:grant.profile.model,variants:[variant]}];
if(scenario==='ambiguous')catalog[0].variants.push(variant);
const events=[];
const Agent = {async create(opts) {
  events.push(['create',opts]);
  if(scenario==='create-error')throw new Error('private diagnostic');
  return {close(){events.push(['close'])},async send(text,options){
    events.push(['send',text,options]);
    return {id:'run-21', async cancel(){events.push(['cancel'])},async wait(){
      events.push(['wait']);
      if(scenario==='wait-failed') throw new Error('private diagnostic');
      if(scenario==='deadline')return new Promise(()=>{});
      const model=structuredClone(opts.model);
      model.params.reverse();
      if(scenario==='wrong') model.id+='-substitute';
      if(scenario==='window') model.params.find(p=>p.id==='contextWindow').value='1m';
      if(scenario==='mode')model.maxMode=true;
      if(scenario==='duplicate')model.params.push(model.params[0]);
      if(scenario==='unknown')delete model.maxMode;
      return {status:scenario==='error'?'error':'finished',id:scenario==='id'?'run-22':'run-21',
        result:scenario==='blank'?'  ':'synthetic findings',model};
    }};
  }};
}};
if(scenario==='deadline'){
 const real=globalThis.setTimeout;
 globalThis.setTimeout=(fn,ms,...args)=>real(fn,ms===1200000?10:ms,...args);
}
if(scenario==='stall')setTimeout(()=>{},4800);
if(scenario==='handshake-stall')await new Promise(resolve=>setTimeout(resolve,4800));
try {
 const receipt=await serveReview(channel,{Agent,catalog,grant,root:process.cwd()});
 console.log(JSON.stringify({events,receipt}));
} catch(e){console.log(JSON.stringify({events,error:e.message}))}
finally{channel.destroy()}
'''


class CursorPeer(unittest.TestCase):
    def setUp(self):
        self.assertTrue(PEER.is_file(), 'missing Cursor SDK peer')
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.root = Path(folder.name).resolve()
        os.chdir(self.root)
        subprocess.run([sys.executable, '-IB', HX / 'control.py', 'config',
                        *PROFILES['role_args']('review', PROFILE), '--reviewed'],
                       input=json.dumps(PROFILES['LIST']), text=True, check=True, capture_output=True)

    def exchange(self, scenario='ok', session='peer-1', **updates):
        grant = dict(session=session, revision='rev-1', profile=PROFILE, lens='ship',
                     task_sha256=DIGEST, maxSeconds=1200, approved=True)
        grant.update(updates)
        here, there = socket.socketpair()
        with here, there, subprocess.Popen(['node', '--input-type=module', '-e', FAKE, PEER,
                str(there.fileno()), json.dumps([grant, scenario])], pass_fds=(there.fileno(),),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
            there.close()
            here.settimeout(3)
            host = CONTROL['LocalHost'](here)
            handle = None
            try:
                route = CONTROL['bind_review_once'](host,
                    snapshot=dict(session=session, revision='rev-1', has_command=False),
                    approval=dict(session=session, revision='rev-1', replace_command=False, profile=PROFILE))
                handle = CONTROL['start_review_once'](host, bound=route, history=[], task=TASK,
                    approval=dict(session=session, profile=PROFILE, lens='ship', task_sha256=DIGEST))
            except (CONTROL['Invalid'], OSError):
                here.close()
            try:
                out, err = proc.communicate(timeout=0.4 if scenario in ('stall', 'handshake-stall') else 6)
            except subprocess.TimeoutExpired:
                here.close()
                proc.kill()
                proc.communicate(timeout=3)
                raise
            self.assertEqual(proc.returncode, 0, err)
            return handle, json.loads(out)

    def test_client_disconnect_during_bind_rejects_without_starting_or_crashing(self):
        for scenario in ('short-header', 'short-body', 'closed-before-ack'):
            grant = dict(session=scenario, revision='rev-1', profile=PROFILE, lens='ship',
                         task_sha256=DIGEST, maxSeconds=1200, approved=True)
            request = dict(session=scenario, expected_revision='rev-1', replace_command=False,
                           profile=PROFILE, max_mode=False)
            body = json.dumps(dict(version=1, op='bind', nonce='a'*32, request=request),
                              separators=(',', ':')).encode()
            frame = len(body).to_bytes(4, 'big') + body
            here, there = socket.socketpair()
            with self.subTest(scenario=scenario), here, there:
                # Queue the bytes and disconnect before Node can attempt its ACK.
                here.sendall({'short-header': frame[:2], 'short-body': frame[:-1],
                              'closed-before-ack': frame}[scenario])
                here.close()
                proc = subprocess.run(['node', '--input-type=module', '-e', FAKE, PEER,
                                       str(there.fileno()), json.dumps([grant, scenario])],
                                      pass_fds=(there.fileno(),), capture_output=True, text=True, timeout=3)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(json.loads(proc.stdout), {'events': [], 'error':
                    'Review not confirmed; reconcile the session before proceeding'})

    def test_eof_after_last_fragment_was_consumed(self):
        grant = dict(session='late-end', revision='rev-1', profile=PROFILE, lens='ship',
                     task_sha256=DIGEST, maxSeconds=1200, approved=True)
        here, there = socket.socketpair()
        with here, there, subprocess.Popen(['node', '--input-type=module', '-e', FAKE, PEER,
                str(there.fileno()), json.dumps([grant, 'late-end'])], pass_fds=(there.fileno(),),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
            try:
                there.close()
                here.settimeout(3)
                here.sendall(b'\x00\x00')
                self.assertEqual(here.recv(1), b'D')
                here.shutdown(socket.SHUT_WR)
                out, err = proc.communicate(timeout=3)
                self.assertEqual(proc.returncode, 0, err)
                self.assertEqual(json.loads(out), {'events': [], 'error':
                    'Review not confirmed; reconcile the session before proceeding'})
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.communicate(timeout=3)

    def test_exact_sdk_job(self):
        handle, response = self.exchange()
        self.assertTrue(handle, response)
        receipt = response['receipt']
        self.assertEqual((receipt['handle'], receipt['run'], receipt['status'], receipt['result']),
                         (handle, 'run-21', 'finished', 'synthetic findings'))
        self.assertEqual(receipt['task_sha256'], DIGEST)
        self.assertEqual(receipt['profile'], PROFILE)
        self.assertEqual([x[0] for x in response['events']], ['create', 'send', 'wait', 'close'])
        args = response['events'][0][1]
        self.assertEqual(args['tools'], [])
        self.assertEqual(args['local']['settingSources'], [])
        self.assertFalse(args['local']['loadParentRules'])
        self.assertFalse(args['local']['enableAgentRetries'])
        self.assertFalse(args['model']['maxMode'])
        self.assertEqual(args['model']['id'], PROFILE['model'])
        self.assertEqual({x['id']: x['value'] for x in args['model']['params']}, PROFILE['options'])
        self.assertEqual(response['events'][1][1], TASK.decode())
        self.assertEqual(response['events'][1][2]['limits'], {'maxSteps': 1})
        workspace = self.root / handle / 'review'
        self.assertEqual(Path(args['local']['cwd']), workspace)
        self.assertEqual(list(workspace.iterdir()), [])
        self.assertTrue((workspace.parent / 'issued.json').is_file())
        self.assertNotIn('apiKey', args)

    def test_bad_grant_or_catalog_never_calls_sdk(self):
        for i, (scenario, update) in enumerate([('max', {}), ('unlisted', {}), ('ambiguous', {}), ('ok', {'approved': 1}),
                ('ok', {'revision': 'stale'}), ('ok', {'task_sha256': '0' * 64}),
                ('ok', {'maxSeconds': 900}), ('ok', {'lens': 'ui'})]):
            with self.subTest(scenario=scenario, update=update):
                handle, response = self.exchange(scenario, session=f'blocked-{i}', **update)
                self.assertIsNone(handle)
                self.assertEqual(response['events'], [])
                self.assertIn('error', response)

    def test_bad_identity_or_stop_does_not_return_findings(self):
        for scenario in ('wrong', 'window', 'mode', 'unknown', 'duplicate', 'id', 'error', 'blank'):
            with self.subTest(scenario=scenario):
                handle, response = self.exchange(scenario, session=scenario)
                self.assertTrue(handle)
                self.assertEqual(response['receipt']['status'], 'unverified')
                self.assertNotIn('result', response['receipt'])
                self.assertEqual(response['events'][-1], ['close'])

    def test_uncertain_start_cannot_be_reissued_by_a_different_controller(self):
        handle, response = self.exchange('create-error')
        self.assertTrue(handle)
        self.assertEqual(response['receipt']['status'], 'unverified')
        self.assertNotIn('private diagnostic', str(response))
        self.assertEqual(json.loads((self.root / handle / 'issued.json').read_text())['task_sha256'], DIGEST)
        # Simulate an independent controller with no knowledge of the first issuance.
        (self.root / CONTROL['reservation_name']('peer-1')).unlink()
        handle, response = self.exchange()
        self.assertIsNone(handle)
        self.assertEqual(response['events'], [])
        self.assertFalse((self.root / CONTROL['reservation_name']('peer-1')).exists(), 'replay reached start')

    def test_wait_failure_preserves_run_identity_and_timeout_cancels_once(self):
        for scenario in ('wait-failed', 'deadline'):
            with self.subTest(scenario=scenario):
                handle, response = self.exchange(scenario, session=scenario)
                self.assertEqual(response['receipt']['status'], 'unverified')
                self.assertEqual(response['receipt'].get('run'), 'run-21')
                saved = json.loads((self.root / handle / 'run.json').read_text())
                self.assertEqual(saved, {'handle': handle, 'run': 'run-21'})
                self.assertNotIn('private diagnostic', str(response))
                self.assertEqual(response['events'].count(['cancel']), int(scenario == 'deadline'))

    def test_stalled_synthetic_peer_is_reaped(self):
        class Watched(subprocess.Popen):
            def __exit__(self, *exc):
                before_exit.append(self.returncode)
                if self.returncode is None:  # independent safety net, not part of exchange()
                    self.kill()
                    self.wait(timeout=3)
                return super().__exit__(*exc)

        for scenario in ('stall', 'handshake-stall'):
            before_exit = []
            with self.subTest(scenario=scenario), patch.object(subprocess, 'Popen', Watched):
                with self.assertRaises(subprocess.TimeoutExpired):
                    self.exchange(scenario)
                self.assertEqual(before_exit, [-signal.SIGKILL])

    def test_guide_supplies_the_endpoint(self):
        import pack
        output = pack.playbook('hundredx:100x-ref-apps', show=True)
        self.assertIn('toolkit/hundredx/cursor-review.mjs', output['local_tools']['scripts'])
