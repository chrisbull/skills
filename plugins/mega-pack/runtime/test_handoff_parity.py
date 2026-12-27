"""Owner handoffs as delivered by exact, offline playbook reads."""
from pathlib import Path
import re
import runpy
import shlex
import unittest
from unittest.mock import patch

import pack


class HandoffParity(unittest.TestCase):
    def read(self, name):
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            result = pack.playbook('hundredx:100x-ref-' + name, show=True)
        self.assertEqual(result['status'], 'matched')
        return result['content']

    def test_cursor_recipe_is_a_record_not_a_native_launch(self):
        text = self.read('apps')
        recipe = next((s for s in text.splitlines() if s.startswith('100x helper run ')), '')
        self.assertEqual(shlex.split(recipe), '100x helper run --model <id> --effort <level> '
                         '--context 300k --task-file <file> --cwd <folder>'.split())
        for term in ('100x helper models', 'Task tool', 'cursor-agent', 'MAX mode', 'block_until_ms',
                     'finished notice', 'exit code 3', 'run.py recover'):
            self.assertIn(term.lower(), text.lower())
        self.assertIn('historical', text[:600].lower())
        self.assertNotIn('100x helper run', self.read('plans'))

    def test_host_facts_and_profiles_distinguish_old_claims_from_live_availability(self):
        text = self.read('app-calls')
        for term in ('~/.claude/skills', '--model', 'opus', 'sonnet', 'agy models', '90 days', 'SDK result'):
            self.assertIn(term, text)
        self.assertRegex(text, r'(?i)no command printed (?:the |a )?key')
        card = self.read('system-card')
        for term in ('22.28%', '11.09%', 'unverified'):
            self.assertIn(term, card.lower())
        for alias in ('plans', 'plan-notes', 'openai-notes'):
            text = self.read(alias)
            self.assertNotIn('Astra hides known obstacles', text)
            self.assertNotIn('out November 17', text)
            for term in ('Fable', 'high', 'Astra', 'Sol', 'Luna', 'Ultrafast', 'unmeasured', 'untested'):
                self.assertIn(term.lower(), text.lower())

    def test_waits_resume_the_same_job_and_closed_delivery_is_read_only(self):
        text = self.read('waits')
        for term in ('review-start ROUND HOST COMMIT START_UNIX END_UNIX', 'pending_reviews', 'sleep 240',
                     'about a minute', 'findings file', 'do not sleep or poll', 'read the result once'):
            self.assertIn(term.lower(), text.lower())
        closed = self.read('closed-runs')
        for term in ('cursor.general.disableHttp2', 'Cloudflare WARP', 'VPN', '100x finish --show',
                     'finish_summary', 'one line', 'once'):
            self.assertIn(term, closed)
        self.assertNotIn('run.py finish SUMMARY', closed)

    def test_ops_translation_is_accepted_as_data_by_the_native_validator(self):
        text = self.read('decisions')
        old = next(s for s in text.splitlines() if s.startswith('100x log ops '))
        argv = shlex.split(old)
        self.assertEqual(len(argv), 7)
        self.assertEqual(argv[:3], ['100x', 'log', 'ops'])
        self.assertTrue(argv[-2].startswith('inferred. '))
        self.assertEqual(argv[-1], 'open')
        native = next(s for s in text.splitlines() if s.startswith('python3 -IB "$HX/receipts.py" decision ops '))
        # Parse quoted fields, never execute a line from the playbook or write a receipt.
        args = shlex.split(native)[3:]
        api = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'toolkit/hundredx/receipts.py'))
        row = api['command'](args)
        ledger = api['Receipts']()
        ledger.apply(row)
        self.assertEqual(ledger.status()['open_rows'], 1)
        self.assertEqual(row['choice'], argv[3])
        self.assertEqual(row['result'], argv[-1])
        self.assertNotIn('.env', native)
        self.assertIn('Routine edits', text[:500])

        def assert_support(receipt):
            self.assertEqual(receipt['rationale'], argv[4])
            self.assertEqual(receipt['evidence'], argv[5])

        assert_support(row)
        # Each variant remains a valid open receipt, but no longer supports the same claim.
        for change in ({'evidence': 'inferred. A different source'},
                       {'evidence': argv[5].replace('inferred. ', 'measured. ', 1)},
                       {'rationale': 'A different reason'}):
            altered = row | change
            api['Receipts']().apply(altered)
            with self.subTest(change=change), self.assertRaises(AssertionError):
                assert_support(altered)

    def test_fix_and_feature_handoffs_separate_outcomes_from_proof(self):
        fix = self.read('fix-reply')
        for term in ('100x proof drop', 'receipts.py proof drop', 'stop-and-drop', 'last line', 'no receipt'):
            self.assertIn(term, fix)
        detail = self.read('fix-details')
        for term in ('git status', 'free port', '--before', 'receipts.py proof before', 'receipts.py proof done'):
            self.assertIn(term, detail)
        feature = self.read('feature-details')
        for term in ('--no-review', 'same model as the builder', 'another vendor', 'exits 1'):
            self.assertIn(term, feature)
        self.assertIn('last line', self.read('feature-reply'))

    def test_solo_chairs_and_whole_set_gate_survive_separate_lookups(self):
        text = self.read('solo')
        for term in ('staff engineer', 'tester', 'loop number', '## Recheck', '## Fixes', 'fixed'):
            self.assertIn(term, text)
        steps = self.read('solo-challenges')
        for verb in ('add', 'waive', 'mutate <id>', 'status'):
            self.assertIn('100x verify ' + verb, steps)
        for term in ('run.py rule', 'run.py waive', 'local_checks.py', 'run.py verify', 'run.py recover', 'bounded'):
            self.assertIn(term, steps)

    def test_owner_examples_preserve_literal_error_and_ask_once_at_the_end(self):
        voice = self.read('voice')
        quote = [s[2:] for s in voice.splitlines() if s.startswith('> ')]
        self.assertIn('failed', quote[0].lower())
        self.assertIn('EADDRINUSE', quote[1])
        self.assertTrue(quote[-1].endswith('?'))
        self.assertEqual(''.join(quote).count('?'), 1)
        self.assertIn('shorter', voice)
        words = self.read('words')
        sample = next((s for s in words.splitlines() if s.startswith('> ')), '')
        self.assertIn('this chat', sample)
        self.assertNotRegex(sample, r'(?i)thread|registry|unreviewed|reasoning_effort')
        self.assertIn('no judge looked', words.lower())
