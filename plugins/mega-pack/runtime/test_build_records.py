"""Exercise exact build references against the bundled recorders, never a host launcher."""
from datetime import datetime, timedelta, timezone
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


class BuildRecords(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cwd = Path(folder.name)
        self.env = {'HOME': folder.name, 'PATH': os.defpath}

    def guide(self, alias):
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            result = pack.playbook('hundredx:100x-ref-' + alias, show=True)
        self.assertEqual(result['status'], 'matched')
        return result['content']

    def example(self, alias, prefix):
        # Only extract arguments for a known recorder operation. No shell or expansions.
        text = self.guide(alias).replace('\\\n', ' ')
        commands = [shlex.split(line)[3:] for line in text.splitlines()
                    if line.startswith('python3 -IB "$HX/100x.py" ' + prefix)]
        self.assertEqual(len(commands), 1, (alias, prefix))
        return commands[0]

    def hx(self, *args, script='100x.py', data='', code=0, error=None):
        result = subprocess.run([sys.executable, '-IB', HX / script, *args], input=data,
                                cwd=self.cwd, env=self.env, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, code, (args, result.stderr))
        if error:
            self.assertIn(error, result.stderr)
            return
        return json.loads(result.stdout)

    def test_away_rule_and_ops_decisions_survive_a_retry_without_waiving_review(self):
        solo = self.example('rules', 'log start ')
        self.assertTrue(solo[4].startswith('guess. '))
        self.hx(*solo)
        self.assertTrue(self.hx('config', 'get', 'review.enabled'))
        ops = self.example('decisions', 'log ops ')
        self.hx(*ops[:4], 'inferred without a basis', *ops[5:], code=2, error='start evidence')
        self.hx(*ops[:5], 'pending', *ops[6:], code=2, error='invalid result')
        self.hx(*ops)
        self.hx(*ops, code=2, error='duplicate decision')
        report = self.hx(*self.example('decisions', 'log report'))
        self.assertEqual(report['decision_rows'], 2)
        self.assertEqual([row['choice'] for row in report['events']], [solo[2], ops[2]])
        self.assertEqual(report['events'][-1]['result'], 'open')
        self.assertFalse(report['decisions_closed'])

    def test_handoff_uses_actual_decision_count_and_refusal_preserves_pending(self):
        head = 'a' * 40  # synthetic boundary; never run Git against the surrounding checkout
        status = self.example('handoff', 'log status')
        rows = self.hx(*status)['decision_rows']
        self.hx('handoff', 'request')
        self.hx('handoff', 'check', head, 'build', str(rows), code=2, error='whole number')
        self.hx(*self.example('decisions', 'log ops '))
        rows = self.hx(*status)['decision_rows']
        pending = self.hx('handoff', 'check', head, 'build', str(rows))['pending']
        self.assertEqual((pending['rows'], pending['reason']), (1, 'request'))
        packet = json.loads(re.search(r'```json\n(.*?)\n```', self.guide('handoff'), re.S)[1])
        packet['pending'] = pending | {'rows': rows + 1}
        self.hx('handoff', 'done', data=json.dumps(packet), code=2, error='current pending handoff')
        self.assertEqual(self.hx('handoff', 'status')['pending'], pending)

    def test_versions_are_not_sessions_and_a_fill_clock_is_not_a_scheduler(self):
        count = self.example('open', 'config set variants.count ')
        self.assertEqual(self.hx(*count), 3)
        self.assertEqual(self.hx('config', 'get', 'subagents.atOnce'), 1)
        self.hx('clock', 'set', 'for 10 hours', '--fill', code=2, error='ISO deadline')
        clock = self.example('open', 'clock set ')
        end = (datetime.now(timezone.utc) + timedelta(hours=10)).isoformat(timespec='seconds')
        clock[clock.index('$deadline')] = end
        self.assertEqual(self.hx(*clock)['mode'], 'fill')
        self.hx(*clock, code=2, error='already set')
        self.hx('watchdog', 'prompt', code=2, error='approved request')
        self.assertIn('local ', self.hx('watchdog', 'prompt', '--approved')['prompt'])
        self.assertEqual(self.hx('watchdog', 'status'), {'recorded': False})

    def test_host_ceiling_caps_a_local_child_request_without_changing_it(self):
        limit = self.hx(*self.example('helper-limits', 'config set subagents.atOnce '))
        self.assertGreater(limit, 1)
        self.assertEqual(self.hx('helpers', '1', script='control.py'), {'child_limit': 1})
        self.assertEqual(self.hx('helpers', '0', script='control.py'), {'child_limit': 0})
        self.hx('config', 'set', 'helper.ceiling', '2', '--local', code=2, error='unknown local setting')
        self.assertEqual(self.hx('config', 'get', 'subagents.atOnce'), limit)

    def test_skipped_guardrail_needs_a_real_red_and_sync_cannot_refresh_it(self):
        def tax(prefix):
            return self.example('must-not-break', 'verify ' + prefix)
        self.hx('init', 'Test rounding')
        add = tax('add tax ')
        path = add[add.index('--covers') + 1]
        self.hx('verify', 'cover', path, code=1, error='NO RULE')
        self.hx(*add)
        self.assertEqual(self.hx('verify', 'cover', path)['rules'], ['tax'])
        self.hx('verify', 'run', 'tax', '--reported', 'skipped', '--evidence', 'Fixture unavailable')
        green = tax('run tax --reported pass')
        self.hx(*green, code=1, error='failing check before a pass')
        self.hx(*tax('run tax --reported fail'))
        self.hx(*green)
        self.hx('verify', 'changed', path)
        self.hx(*tax('sync tax '))
        state = self.hx('verify', 'status')
        self.assertEqual(state['reported_checks']['tax'], 'stale')
        self.assertEqual([o['result'] for o in state['observations']['tax']], ['skipped', 'fail', 'pass'])

    def test_failed_fix_is_saved_but_an_invalid_or_fourth_attempt_is_not(self):
        def fix(prefix):
            return self.example('fix-details', 'proof ' + prefix)
        self.hx(*fix('start fix '))
        before = fix('try --before ')
        self.hx(*before[:5], before[-1], *before[6:], code=2, error='actual target failure')
        self.hx(*before)
        after = fix('try --after ')
        for n in (1, 2, 3):
            result = self.hx(*after[:4], f'edit-{n}', *after[5:], code=1)
            self.assertEqual(result['proof']['failed_attempts'], n)
        self.assertEqual(result['proof']['status'], 'stop-and-drop')
        self.hx(*after[:4], 'edit-4', *after[5:], code=2, error='three failed attempts')
        self.hx(*fix('drop '))
        report = self.hx('proof', 'report')
        self.assertEqual(report['proof']['status'], 'dropped')
        self.assertEqual([row['op'] for row in report['events']], ['start', 'before', 'after', 'after', 'after', 'drop'])

    def test_canvas_plan_distinguishes_a_live_rotation_from_a_landscape_load(self):
        args = self.example('kinds', 'shots --plan ')
        self.assertIn('--resize-test', args)
        result = self.hx(*args)
        self.assertEqual(result['label'], 'must-not-break')
        self.assertTrue(result['rotate'])
        self.assertEqual(len(set(result['sizes'])), 15)
        self.assertTrue({'390x844', '844x390'} <= set(result['sizes']))
        args[args.index('all-rotate')] = 'all'
        self.hx(*args, code=2, error='requires --matrix all-rotate')
        self.assertEqual(list(self.cwd.iterdir()), [])

    def test_open_and_closed_rotation_plans_parse_without_launching_a_browser(self):
        plans = [json.loads(s) for s in re.findall(r'```json\n(.*?)\n```', self.guide('shots'), re.S)]
        closed = next(p for p in plans if p[-1] == ['hidden', 'shop'])
        opened = next(p for p in plans if p[-1] == ['visible', 'shop'])
        self.assertEqual(closed[-2:], [['press', 'Escape'], ['hidden', 'shop']])
        self.assertEqual(opened, closed[:len(opened)])
        self.assertEqual(closed[len(opened)], ['shot', 'open'])
        operator = runpy.run_path(str(HX / '100x.py'))
        node = next(filter(None, map(operator['resolve_node'], operator['NODE_PATHS'])))
        # Feed just the plan data to the bundled parser. No HTML, trust flag or Playwright.
        parser = 'const {stepPlan}=await import(process.argv[1]); stepPlan("steps.json");'
        for plan, valid in [(closed, True), (opened, True), (opened + [['shot', 'open']], False),
                            ([['click', 'text=Upgrade'], ['visible', 'shop']], False)]:
            (self.cwd / 'steps.json').write_text(json.dumps(plan), encoding='utf-8')
            result = subprocess.run([node, '--input-type=module', '-e', parser, (HX / 'evidence.mjs').as_uri()],
                                    cwd=self.cwd, env=self.env, text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode == 0, valid, result.stderr)
            if not valid:
                self.assertIn('Invalid step plan', result.stderr)


if __name__ == '__main__':
    unittest.main()
