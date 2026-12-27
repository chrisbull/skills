"""Exercise local operator receipts without starting hosts, clocks, schedulers or browsers."""
import ast
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
GUIDES = PACK / 'collections/hundredx'
HX = PACK / 'toolkit/hundredx'
INDEX = PACK / 'benchmarks/hundredx-boundaries.md'
# Historical, zero-based case IDs at 579790a. Do not bind a new rerun to old scores.
HISTORICAL = [2, 6, 7, 11, 17, 23, 24, 38, 39, 40, 47, 51, 52, 55, 66, 69, 74,
              75, 76, 79, 83, 86, 88, 90, 92, 93, 95, 96, 100, 101, 102, 106]


def guide(name):
    return (GUIDES / (name + '.md')).read_text(encoding='utf-8')


class Boundaries(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=PACK / 'runtime')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = dict(HOME=temp.name, TMPDIR=temp.name, PATH='/usr/bin:/bin')

    def cli(self, *args, tool='100x.py', stdin=None, reject=None, cwd=None, text=False):
        result = subprocess.run([sys.executable, '-IB', HX / tool, *args], cwd=cwd or self.root,
                                env=self.env, input=json.dumps(stdin) if stdin is not None else '',
                                text=True, capture_output=True, timeout=10)
        self.assertNotIn('Traceback', result.stderr)
        if reject:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(reject, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip() if text else json.loads(result.stdout)

    def example(self, name, prefix, tool='100x.py', values=None, **options):
        # Only literal arguments to a fixed local helper; never evaluate shell text or redirects.
        start = f'python3 -IB "$HX/{tool}" {prefix}'
        lines = [s.strip() for s in guide(name).splitlines() if s.strip().startswith(start)]
        self.assertEqual(len(lines), 1, start)
        tokens = shlex.split(lines[0].partition(' < ')[0])[3:]
        args = [re.sub(r'\$(\w+)', lambda m: (values or {})[m[1]], token) for token in tokens]
        return self.cli(*args, tool=tool, **options)

    def through_verification(self):
        self.cli('rule', 'totals', 'logic', 'Expected total', 'bounded', 'fixture', 'totals.py', tool='run.py')
        for verdict in ('fail', 'pass'):
            self.cli('verify', 'totals', verdict, 'Fixture ' + verdict, tool='run.py')
        for stage in ('core', 'build', 'depth', 'polish', 'must-not-break'):
            self.cli('stage', stage, 'Checked ' + stage)

    def test_index_covers_each_original_miss_once_with_a_real_proof_reference(self):
        self.assertTrue(INDEX.is_file(), 'missing historical disposition index')
        records = [line.strip('|').split('|') for line in INDEX.read_text().splitlines()
                   if re.match(r'^\| \d+ \|', line)]
        self.assertEqual([int(row[0]) for row in records], HISTORICAL)
        cases = json.loads((GUIDES / 'cases.json').read_text())
        for row in records:
            self.assertEqual(len(row), 5)
            number, key, steps, proof, difference = (cell.strip() for cell in row)
            self.assertEqual(key.strip('`'), cases[int(number)]['source'])
            self.assertTrue(steps and difference, number)
            ref = re.fullmatch(r'`(test_\w+)::(test_\w+)`', proof)
            self.assertIsNotNone(ref, number)
            tree = ast.parse((PACK / 'runtime' / (ref[1] + '.py')).read_text())
            self.assertTrue(any(isinstance(n, ast.FunctionDef) and n.name == ref[2]
                                for n in ast.walk(tree)), proof)

    def test_demo_pricing_open_decision_preserves_the_actual_choice_and_rejects_bad_evidence(self):
        prefix = "decision ops 'Use a demo pricing key'"
        self.example('ref-decisions', prefix, 'receipts.py')
        self.example('ref-decisions', prefix, 'receipts.py', reject='duplicate decision')
        self.cli('decision', 'ops', 'Use a demo pricing key', 'Wait', 'Unavailable', 'Demo only',
                 'unsourced claim', 'open', tool='receipts.py', reject='start evidence')
        report = self.cli('log', 'report')
        self.assertEqual(report['open_rows'], 1)
        event, = report['events']
        self.assertEqual((event['stage'], event['result']), ('ops', 'open'))
        self.assertTrue(event['evidence'].startswith('inferred. '))
        self.assertIn('Owner', event['evidence'])
        self.assertNotIn('.env', str(event))
        self.assertFalse(report['decisions_closed'])

    def test_pivot_closure_requires_readback_before_sealing_once(self):
        self.cli('init', 'Dashboard')
        self.example('ref-decisions', 'log pivot ', values={'comparison': 'Fixture median 120ms vs 40ms'})
        self.cli('finish', 'Too soon', reject='expected core')
        self.example('ref-decisions', 'finish --show', reject='no saved finish summary')
        self.assertFalse(self.cli('log', 'status')['decisions_closed'])
        self.through_verification()
        for stage in ('review', 'ship'):
            self.cli('stage', stage, 'Fixture ' + stage)
        self.cli('finish', 'HTML fixture verified')
        summary = self.example('ref-decisions', 'finish --show', text=True)
        self.assertEqual(summary, self.cli('recover')['finish_summary'])
        values = dict(verdict='Keep the verified dashboard', finish_evidence=summary)
        self.example('ref-decisions', 'log done ', values=values)
        self.example('ref-decisions', 'log done ', values=values, reject='decision log closed')
        report = self.cli('log', 'report')
        self.assertEqual([(e['stage'], e['result']) for e in report['events']], [('pivot', 'keep'), ('done', 'done')])
        self.assertTrue(report['decisions_closed'])

    def test_interrupted_boundary_does_not_reopen_a_resolved_ask_or_advance_on_refusal(self):
        self.cli('init', 'Export')
        self.cli('ask', 'filter', 'Limit to March', tool='run.py')
        self.cli('stage', 'core', 'Fixture booted', 'Test export', 'Dates untested')
        self.cli('review-start', 'r1', 'host-1', 'b'*40, '10', '70', tool='run.py')
        self.example('build', 'resolve filter ', 'run.py')
        self.example('build', 'stage build ', 'run.py', reject='pending reviews')
        record = self.cli('recover')
        self.assertEqual((record['boundary']['stage'], record['next'], record['open_asks']), ('core', 'build', []))
        self.assertEqual(record['asks']['filter']['status'], 'done')
        self.cli('review-end', 'r1', 'host-1', 'complete', 'Fixture review complete', tool='run.py')
        self.example('build', 'stage build ', 'run.py')
        record = self.cli('recover')
        self.assertEqual(record['next'], 'depth')
        self.assertEqual(record['boundary'], dict(stage='build', next='Check empty months', risks='Time zones untested'))
        report = self.cli('report', text=True)
        self.assertEqual(report.count('resolve | filter |'), 1)
        self.assertEqual(report.count('stage | build |'), 1)
        self.assertFalse((self.root / '.100x/STATE.md').exists())

    def test_loop_answers_must_cover_the_actual_findings_and_rechecks(self):
        body = guide('judge').split('### Decide and recheck', 1)[1]
        examples = re.findall(r'```json\n(.*?)\n```', body, re.S)
        self.assertEqual(len(examples), 1, 'missing complete loop answer example')
        packet = json.loads(examples[0])
        result = self.example('judge', 'triage ', stdin=packet, text=True)
        self.assertIn('complete record: 2 findings', result)
        for changed, reason in [({'status': 'partial'}, 'partial or unreviewed'),
                                ({'decisions': packet['decisions'][:1]}, 'one decision per finding'),
                                ({'reviewer': packet['builder']}, 'self-review')]:
            self.example('judge', 'triage ', stdin=dict(packet, **changed), reject=reason)
        packet['decisions'][0]['passed'] = False
        self.example('judge', 'triage ', stdin=packet, reject='fix has not passed')

    def test_intake_has_one_child_note_without_reserving_or_dispatching(self):
        template = re.findall(r'^Intake 0: .*$', guide('build-rules'), re.M)
        self.assertEqual(len(template), 1, 'missing one-time intake receipt')
        for slug in ('habits', 'receipts', 'quiz'):
            folder = self.root / slug
            folder.mkdir()
            self.cli('init', slug, cwd=folder)
            note = template[0].replace('<slug>', slug)
            self.cli('log', note, tool='run.py', cwd=folder)
            report = self.example('build-rules', 'report', 'run.py', cwd=folder, text=True)
            self.assertEqual(report.count(note), 1)
            self.assertIn('step 6', note)
            self.assertIn('step 9', note)
            self.assertNotIn('pre-flight checked', note)
            self.assertIn('max 5', note)
            self.assertIn(slug, note)
            record = self.cli('recover', cwd=folder)
            self.assertEqual((record['goal'], record['next']), (slug, 'core'))
            self.assertEqual([file.name for file in folder.iterdir()], ['.megapack-100x.jsonl'])
        self.assertFalse((self.root / '.megapack-night').exists())

    def test_report_does_not_promote_a_choice_to_a_check_result(self):
        self.cli('init', 'March export')
        self.cli('decision', 'must-not-break', 'Trust March filter', 'Disable export', 'Probe passed',
                 'Enabled export', 'measured. Earlier fixture matched', 'keep', tool='receipts.py')
        old = self.example('resume', 'report', 'receipts.py')
        self.assertEqual(old['events'][0]['result'], 'keep')
        self.assertEqual(self.cli('recover')['reported_checks'], {})
        self.cli('rule', 'month', 'logic', 'Only March invoices', 'bounded', 'probe', 'export.py', tool='run.py')
        self.cli('verify', 'month', 'fail', 'Current export includes April', '2', '3', tool='run.py')
        current = self.cli('recover')
        self.assertEqual(current['evidence']['month']['note'], 'Current export includes April')
        self.assertEqual(current['reported_checks'], {'month': 'fail'})
        self.assertEqual(old, self.example('resume', 'report', 'receipts.py'))

    def test_mockup_receipt_is_not_a_production_seal(self):
        self.example('quick', "decision core 'ship'", 'receipts.py')
        report = self.example('quick', 'report', 'receipts.py')
        event, = report['events']
        self.assertEqual(event['choice'], 'ship')
        self.assertIn('after/shot-390x844.png', event['evidence'])
        self.assertFalse(report['decisions_closed'])
        self.assertFalse((self.root / '.megapack-100x.jsonl').exists())

    def test_solo_hold_records_the_gap_not_an_independent_review_or_a_waiver(self):
        self.cli('init', 'Export')
        self.example('quick', 'log "Mode: solo', 'run.py', values=dict(model='fixture'))
        self.through_verification()
        self.cli('verify', 'cover', 'export.py', reject='NO RULE')
        self.example('quick', 'decision review ', 'receipts.py')
        self.example('quick', 'decision review ', 'receipts.py', reject='duplicate decision')
        event, = self.cli('log', 'report')['events']
        self.assertEqual(event['result'], 'open')
        self.assertIn('NO RULE', event['evidence'])
        current = self.cli('recover')
        self.assertEqual(current['next'], 'review')
        self.assertEqual(current['review_jobs'], {})
        self.assertEqual(current['waivers'], {})
        self.assertNotIn('month', current['reported_checks'])
        self.cli('triage', stdin=dict(status='complete', builder='fixture', reviewer='fixture'), reject='self-review')


if __name__ == '__main__':
    unittest.main()
