"""Replay worked build examples as data against isolated native tools, not a host."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import pack


HX = Path(__file__).resolve().parents[1] / 'toolkit' / 'hundredx'


class RunEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.env = {'HOME': tmp.name, 'TMPDIR': tmp.name, 'PATH': ''}

    def read(self, alias):
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            result = pack.playbook('hundredx:100x-ref-' + alias, show=True)
        self.assertEqual(result['status'], 'matched')
        return result['content']

    def packet(self, alias):
        block = re.search(r'```json\n(.*?)\n```', self.read(alias), re.S)
        self.assertIsNotNone(block, f'No worked input for {alias}')
        return json.loads(block[1])

    def args(self, alias, prefix, script='100x.py'):
        # Parse literal fields only. Never run a shell, read a redirected file or load a page.
        start = f'python3 -IB "$HX/{script}" '
        commands = [shlex.split(line.partition(' < ')[0])[3:]
                    for line in self.read(alias).replace('\\\n', ' ').splitlines()
                    if line.startswith(start + prefix)]
        self.assertEqual(len(commands), 1, (alias, prefix))
        return commands[0]

    def cli(self, *args, script='100x.py', payload=None, refused=None, code=0):
        result = subprocess.run([sys.executable, '-IB', HX / script, *args], cwd=self.folder,
                                input='' if payload is None else json.dumps(payload), env=self.env,
                                capture_output=True, text=True, timeout=10)
        if refused:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(refused, result.stderr)
            self.assertFalse(result.stdout)
            return
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout if args[0] == 'triage' else json.loads(result.stdout)

    def test_build_recovery_keeps_both_failures_and_reconciles_a_restart_once(self):
        def journal(*args, **kwargs):
            return self.cli(*args, script='run.py', **kwargs)
        journal('init', 'Synthetic monthly export')
        journal('ask', 'export', 'Export only March invoices')
        journal('rule', 'month', 'numbers', 'No April invoices', 'bounded', 'March export', 'export.py')
        journal('verify', 'month', 'fail', 'Attempt 1: one extra row', '0', '1')
        journal(*self.args('principles', 'verify month fail ', 'run.py'))
        journal(*self.args('principles', 'log ', 'run.py'))
        state = journal('recover')
        self.assertEqual(state['reported_checks'], {'month': 'fail'})
        self.assertEqual([(x['passed'], x['total']) for x in state['observations']['month']], [(0, 1), (0, 1)])
        self.assertEqual(state['open_asks'], ['export'])
        resume = self.args('principles', 'resume ', 'run.py')
        resume[resume.index('$commit')] = 'a' * 40
        journal(*resume)
        checkpoint = self.folder / '.megapack-100x.jsonl'
        original = checkpoint.read_bytes()
        journal(*resume)
        journal(*resume[:-1], 'Conflicting recovery', refused='conflicting or duplicate resume')
        self.assertEqual(checkpoint.read_bytes(), original)
        self.assertEqual(self.cli('proof', 'status')['proof']['status'], 'not-started')

    def test_contact_sheet_sources_cover_the_entire_rotation_plan_once(self):
        block = re.search(r'frames=\((.*?)\)', self.read('kinds'), re.S)
        self.assertIsNotNone(block, 'No explicit contact sheet inputs')
        names = shlex.split(block[1])
        plan = self.cli(*self.args('kinds', 'shots --plan '))
        self.assertTrue(plan['rotate'])
        self.assertCountEqual(names, [f'shot-{size}.png' for size in plan['sizes']] + ['shot-rotated.png'])
        self.assertEqual(names[:3], ['shot-390x844.png', 'shot-rotated.png', 'shot-844x390.png'])

    def test_export_screenshot_cannot_replace_a_failed_file_check(self):
        failed = self.args('feature', 'proof after invoices fail ', 'receipts.py')
        self.cli(*self.args('feature', 'proof start feature '))
        self.cli('proof', 'try', '--run', 'probe', '--shot', 'csv.png', refused='never --run')
        self.cli(*self.args('feature', 'proof try --before invoices '))
        self.assertEqual(self.cli(*failed, script='receipts.py', code=1)['proof']['status'], 'failed')
        close = self.args('feature', 'proof done --review ')
        self.cli(*close, refused='passing after observation')
        self.cli(*self.args('feature', 'proof try --after invoices '))
        self.cli(*close)
        self.assertEqual([row['outcome'] for row in self.cli('proof', 'report')['events'] if row['op'] == 'after'],
                         ['fail', 'pass'])

    def test_detached_sheet_rotates_both_open_and_closed(self):
        plans = [json.loads(raw) for raw in re.findall(r'```json\n(.*?)\n```', self.read('shots'), re.S)]
        detached = [plan for plan in plans if plan[0] == ['collapsed', 'upgrade']]
        self.assertEqual(len(detached), 2)
        closed = next(p for p in detached if p[-1] == ['collapsed', 'upgrade'])
        opened = next(p for p in detached if p[-1] == ['visible', 'shop'])
        self.assertEqual(opened[-2:], [['expanded', 'upgrade'], ['visible', 'shop']])
        self.assertEqual(closed[:len(opened)], opened)
        mounted = next(p for p in plans if p[0] == ['hidden', 'shop'])
        # In-memory controls only. No page, browser or dependency loaded by the fixture.
        operator = runpy.run_path(str(HX / '100x.py'))
        node = next(filter(None, map(operator['resolve_node'], operator['NODE_PATHS'])))
        replay = '''
        import {rejects} from 'node:assert/strict';
        const {stepPlan, replay} = await import(process.argv[1]);
        const {rows} = stepPlan('steps.json');
        let open = false;
        const seen = [];
        const page = {keyboard: {press(key) { if (key === 'Escape') open = false; }},
          locator(selector) {
            const attached = () => selector === '#upgrade' || selector === 'button[type="button"]#upgrade:enabled'
              || (selector === '#shop' && open);
            return {first() {return this;}, async waitFor() {if (!attached()) throw Error();},
              count: () => +attached(), click() {open = true;}, isVisible: attached,
              elementHandle() {if (!attached()) throw Error(); return this;}, dispose() {},
              getAttribute(name) {
                if (name === 'id') return selector === '#shop' ? 'shop' : 'upgrade';
                if (name === 'aria-expanded') return String(open);
                throw Error('unexpected attribute');
              }};
          }};
        await replay(page, rows, false, name => seen.push([name, open]));
        const rechecked = await replay(page, rows, true);
        console.log(JSON.stringify([seen, open, rechecked]));
        // A resize that lost the intended state must fail the trailing checks.
        open = !open;
        await rejects(replay(page, rows, true), /expected (expanded|collapsed)/);
        '''
        for plan, expected in [(closed, [[['open', True]], False, 1]), (opened, [[], True, 2]), (mounted, None)]:
            (self.folder / 'steps.json').write_text(json.dumps(plan), encoding='utf-8')
            result = subprocess.run([node, '--input-type=module', '-e', replay, (HX / 'evidence.mjs').as_uri()],
                                    cwd=self.folder, env=self.env, text=True, capture_output=True, timeout=10)
            if expected is not None:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), expected)
            else:
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('Step 1: missing target', result.stderr)

    def test_polish_retry_counts_passes_not_decisions(self):
        failed = self.args('polish', 'decision polish ', 'receipts.py')
        self.assertEqual(self.cli(*failed, script='receipts.py')['reported_screen_passes'], 0)
        accepted = self.args('polish', 'log polish ')
        result = self.cli(*accepted)
        self.assertEqual((result['polish_rows'], result['reported_screen_passes']), (2, 1))
        self.cli(*accepted, refused='next screen pass')
        self.assertEqual(self.cli('log', 'status')['reported_screen_passes'], 1)

    def test_two_double_rounding_controls_and_a_skipped_guardrail(self):
        fail = self.args('must-not-break', 'verify run tax --reported fail')
        for cents in (249, 449):
            tax = Decimal(cents) * Decimal('0.05')
            correct = tax.quantize(Decimal('1'), rounding=ROUND_HALF_UP)
            twice = tax.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
            self.assertIn(f'{cents}: {twice} instead of {correct}', fail[fail.index('--evidence') + 1])
        self.cli('init', 'Synthetic checkout')
        self.cli(*self.args('must-not-break', 'verify add tax '))
        skip = self.args('must-not-break', 'verify run tax --reported skipped')
        self.cli(*skip, '--counts', '0', '20', refused='counts')
        self.assertEqual(self.cli(*skip)['reported_checks']['tax'], 'skipped')
        green = self.args('must-not-break', 'verify run tax --reported pass')
        self.cli(*green, refused='failing check')
        self.cli(*fail)
        self.cli(*green)
        self.assertEqual([row['result'] for row in self.cli('verify', 'status')['observations']['tax']],
                         ['skipped', 'fail', 'pass'])

    def test_no_ledger_fix_rejects_a_green_baseline_and_closes_only_with_gaps(self):
        def example(prefix):
            return self.args('fix', 'proof ' + prefix, 'receipts.py')
        self.cli(*example('start fix '), script='receipts.py')
        before = example('before ')
        self.cli(*before[:4], before[-1], *before[5:], script='receipts.py', refused='actual target failure')
        self.cli(*before, script='receipts.py')
        close = example('done ')
        self.cli(*close, script='receipts.py', refused='passing after observation')
        self.cli(*example('after '), script='receipts.py')
        self.cli(*close, script='receipts.py')
        events = self.cli('proof', 'report')['events']
        self.assertEqual([row['op'] for row in events], ['start', 'before', 'after', 'done'])
        self.assertEqual(events[-1]['not_checked'], close[-1])
        self.assertEqual([p.name for p in self.folder.iterdir()], ['.megapack-100x-receipts.jsonl'])

    def test_independent_review_requires_evidence_not_a_renamed_self_review(self):
        record = self.packet('feature-details')
        triage = self.args('feature-details', 'triage')
        self.cli(*triage, payload=record | {'reviewer': record['builder']}, refused='self-review')
        self.cli(*triage, payload=record | {'decisions': []}, refused='one decision')
        bad = record | {'decisions': [record['decisions'][0] | {'passed': False}]}
        self.cli(*triage, payload=bad, refused='recheck')
        self.assertIn('1 findings, 0 deferred', self.cli(*triage, payload=record))
        self.assertEqual(self.cli('proof', 'status')['proof']['status'], 'not-started')

    def test_judge_preview_cannot_confirm_a_missing_or_different_reviewer(self):
        inventory = self.packet('judge-choice')
        preview = self.args('judge-choice', 'config role review ', 'control.py')
        def control(*args, data=inventory, **kw):
            return self.cli(*args, script='control.py', payload=data, **kw)
        proposal = control(*preview)
        self.assertTrue(proposal['preview'])
        self.assertIsNone(control('config', 'target', 'review'))
        judge = proposal['target']
        self.assertNotEqual(judge['provider'], inventory['chat']['provider'])
        preview.remove('--preview')
        control(*preview)
        control('config', 'validate', '--reviewed', data={'models': [inventory['chat']]}, refused='does not match')
        match = self.args('judge-choice', 'config match review ', 'control.py')
        control(*match, data=inventory | {'observed': inventory['chat']}, refused='identity does not match')
        self.assertTrue(control(*match, data=inventory | {'observed': judge})['matched'])

    def test_clock_only_watchdog_preview_refuses_a_pending_transfer(self):
        end = (datetime.now(timezone.utc) + timedelta(hours=10)).isoformat(timespec='seconds')
        clock = self.args('open', 'clock set ')
        clock[clock.index('$deadline')] = end
        self.cli(*clock)
        prompt = self.args('watchdog', 'watchdog prompt --approved')
        self.assertIn(end.replace('+00:00', 'Z'), self.cli(*prompt)['prompt'])
        self.assertFalse(self.cli('watchdog', 'status')['recorded'])
        rows = self.cli(*self.args('rules', 'log start '))['decision_rows']
        threshold = self.args('handoff', 'config set context.handoffAt ')
        self.cli(*threshold)
        check = ['handoff', 'check', 'b' * 40, 'build', str(rows)]
        self.assertIsNone(self.cli(*check, '299999')['pending'])
        pending = self.cli(*check, '310000')['pending']
        self.assertEqual(pending['reason'], 'tokens')
        self.cli(*prompt, refused='pending handoff')
        self.cli('handoff', 'clear', refused='already pending')
        self.assertEqual(self.cli('handoff', 'status')['pending'], pending)

    def test_overnight_guess_and_later_resolution_are_distinct_without_rewriting_history(self):
        guess = self.args('voice', 'decision frame ', 'receipts.py')
        self.cli(*guess, script='receipts.py')
        followup = self.args('decisions', 'log frame ')
        self.cli(*followup)
        self.cli(*followup, refused='duplicate decision')
        report = self.cli('log', 'report')
        self.assertEqual([e['result'] for e in report['events']], ['open', 'keep'])
        self.assertEqual((report['open_rows'], report['decision_rows']), (1, 2))
        self.assertFalse(report['decisions_closed'])


if __name__ == '__main__':
    unittest.main()
