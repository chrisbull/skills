"""Exercise only local files and reported, synthetic identities. Never launch a provider."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
HX = PACK / 'toolkit' / 'hundredx'
JUDGE = dict(provider='fixture', model='judge-v2', context=200000, options={'reasoning_effort': 'high'})
CHAT = dict(provider='fixture', model='build-r3', context=180000, options={'effort': '2'})
CURSOR = dict(provider='cursor', model='vendor/example-fast:v2', context=300000,
              options={'reasoning_effort': 'max', 'contextWindow': '300k'})
LIST = dict(models=[JUDGE, CHAT, CURSOR], chat=CHAT)
BRIEF = '''## Brief
Use 3\x20\x20
  versions for café.\x20\x20
## Read first
none: new fixture
## Goal
Add a counter
## Rules
No uploads
No edits
No payment
## Riskiest unknown
Is the count exact?
## Asks
Open a file
Read a row
Compare totals
## Scope
Local
~~~text
private-example overnight
~~~
## Modifiers
5 rounds
## Test material
fixture
## Do not
none: isolated model
## Assumptions
Offline
## Properties
Count all
Count once
No writes
## Must not break
Empty list
## Moment
Show total
## Judge focus
Total?
Empty?'''


def role_args(name, row):
    return ['role', name, '--provider', row['provider'], '--model', row['model'], '--context', str(row['context']),
            *(token for key, val in row['options'].items() for token in ('--option', f'{key}={val}'))]


class Profiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.state = self.cwd / '.megapack-100x-control.json'

    def call(self, script, *args, data='', ok=True):
        proc = subprocess.run([sys.executable, '-IB', HX / script, *args], cwd=self.cwd,
                              input=data, text=True, capture_output=True, timeout=10)
        self.assertNotIn('Traceback', proc.stderr)
        self.assertNotIn('private-example', proc.stderr)
        if ok:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse(proc.stdout)
            self.assertTrue(proc.stderr)
        return proc

    def config(self, *args, inventory=None, ok=True):
        flags = ['--reviewed'] if inventory is not None else []
        raw = inventory if isinstance(inventory, str) else json.dumps(inventory)
        result = self.call('control.py', 'config', *args, *flags, data=raw, ok=ok)
        if ok:
            return json.loads(result.stdout)

    def test_full_is_a_bounded_plan_and_replays_without_overwriting(self):
        before = self.config('print')
        preview = self.config('preset', 'full', '--keep-mine', '--preview')
        full = {'polish.passes': 3, 'polish.judge': True, 'review.rounds': 5, 'depth.max': 5}
        self.assertEqual(preview['after'], full)
        self.assertEqual(preview['before'], {key: before[key] for key in full})
        self.assertFalse(list(self.cwd.iterdir()))
        self.config('set', 'review.enabled', 'false')
        self.config('set', 'review.rounds', '2')  # Explicit, even though it equals the default.
        self.config('set', 'polish.judge', 'false')
        self.config('set', 'depth.max', '0')
        result = self.config('preset', 'full', '--keep-mine')
        self.assertEqual(result['after'], full | {'polish.judge': False, 'review.rounds': 2, 'depth.max': 0})
        self.assertEqual(set(result['kept']), {'review.rounds', 'polish.judge', 'depth.max'})
        self.assertIs(self.config('get', 'review.enabled'), False)
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o600)
        saved = self.state.read_bytes()
        self.config('preset', 'full')
        self.assertEqual(self.state.read_bytes(), saved)
        self.config('preset', 'standard')
        self.config('preset', 'full', '--keep-mine')
        self.assertEqual(self.config('print'), before | full | {'review.enabled': False})
        self.assertEqual(json.loads(self.call('control.py', 'review').stdout)['decision'], 'disabled')
        self.assertEqual(list(self.cwd.iterdir()), [self.state])

    def test_lite_pins_all_four_keys_but_does_not_change_jobs_or_limits(self):
        self.config(*role_args('review', JUDGE), inventory=LIST)
        self.config('set', 'subagents.atOnce', '2')
        self.config('preset', 'medium')
        self.assertEqual(self.config('get', 'review.rounds'), 3)
        self.config('preset', 'lite')
        self.config('preset', 'full', '--keep-mine')
        plan = self.config('print')
        self.assertEqual([plan[k] for k in ('polish.passes', 'polish.judge', 'review.rounds', 'depth.max')],
                         [1, False, 2, 0])
        self.assertEqual(plan['review.target'], JUDGE)
        self.assertEqual(json.loads(self.call('control.py', 'helpers', '1').stdout), {'child_limit': 1})
        saved = self.state.read_bytes()
        for args in [('preset', 'unknown'), ('preset', 'full', '--global'), ('set', 'depth.max', '13'),
                     ('set', 'polish.passes', '11'), ('set', 'polish.judge', '1'), ('set', 'depth.max', '-1')]:
            self.config(*args, ok=False)
        self.assertEqual(self.state.read_bytes(), saved)

    def test_five_roles_keep_option_names_and_follow_the_reviewed_builder(self):
        self.assertIsNone(self.config('target', 'overnight'))
        self.config(*role_args('review', JUDGE), '--preview', inventory=LIST)
        self.assertFalse(self.state.exists())
        for name, row in [('builder', CHAT), ('review', JUDGE), ('fallback', CURSOR), ('quick', CHAT)]:
            result = self.config(*role_args(name, row), inventory=LIST)
            self.assertIsNone(result['before'])
            self.assertEqual(result['after'], row)
            self.assertEqual(self.config('target', name, inventory=LIST), row)
        settings = self.config('role', 'overnight', '--inherit', 'builder', inventory=LIST)
        self.assertEqual(settings['after'], {'inherit': 'builder'})
        self.assertEqual(self.config('target', 'overnight', inventory=LIST), CHAT)
        self.config(*role_args('builder', CURSOR), inventory=LIST)
        self.assertEqual(self.config('target', 'overnight', inventory=LIST), CURSOR)
        self.config('role', 'overnight', '--inherit', 'chat', inventory=LIST)
        self.assertEqual(self.config('target', 'overnight', inventory=LIST), CHAT)
        self.assertEqual(self.config('target', 'overnight', inventory=LIST | {'chat': JUDGE}), JUDGE)
        self.assertEqual(self.config('get', 'overnight.target'), {'inherit': 'chat'})
        self.assertTrue(self.config('validate', inventory=LIST)['valid'])
        self.assertTrue(self.config('validate')['valid'])
        saved = self.state.read_bytes()
        self.config('role', 'overnight', '--inherit', 'chat', inventory=LIST)
        self.config('validate', inventory={'models': [JUDGE]}, ok=False)
        self.config('target', 'overnight', inventory={'models': [CHAT]}, ok=False)
        self.assertEqual(self.state.read_bytes(), saved)
        self.assertNotIn('models', self.state.read_text())
        self.assertIsNone(self.config('unset', 'overnight.target'))

    def test_builder_inheritance_rechecks_chat_and_cannot_dangle(self):
        self.config('role', 'builder', '--inherit', 'chat', inventory=LIST)
        self.config('role', 'overnight', '--inherit', 'builder', inventory=LIST)
        self.assertEqual(self.config('validate', inventory=LIST)['targets'], {'builder': CHAT, 'overnight': CHAT})
        saved = self.state.read_bytes()
        self.config('unset', 'builder.target', ok=False)
        self.config('target', 'overnight', inventory={'models': [CHAT]}, ok=False)
        self.assertEqual(self.config('target', 'overnight', inventory=LIST | {'chat': CURSOR}), CURSOR)
        self.assertEqual(self.state.read_bytes(), saved)
        self.config('unset', 'overnight.target')
        self.assertIsNone(self.config('unset', 'builder.target'))

    def test_local_record_cannot_smuggle_a_second_effort_or_unsafe_context(self):
        self.config(*role_args('review', CURSOR), inventory=LIST)
        state = json.loads(self.state.read_bytes())
        for forged in [CURSOR | {'options': {'effort': 'low', 'reasoning_effort': 'high'}},
                       CURSOR | {'context': 1000000}, CURSOR | {'command': 'private-example'},
                       {'inherit': 'chat'}, {'inherit': 'review'}]:
            state['settings']['review.target'] = forged
            raw = json.dumps(state)
            self.state.write_text(raw)
            self.config('validate', ok=False)
            self.config('preset', 'full', '--keep-mine', ok=False)
            self.assertEqual(self.state.read_text(), raw)

    def test_old_four_argument_targets_are_not_silently_relabelled(self):
        self.config('set', 'review.target', 'fixture', 'judge-v2', 'high', '200000')
        self.config('set', 'overnight.target', 'fixture', 'build-r3', '2', '180000')
        saved = self.state.read_bytes()
        self.assertEqual(self.config('get', 'overnight.target')['effort'], 2)
        self.assertEqual(self.config('target', 'overnight', inventory=LIST), CHAT)
        self.config('validate', inventory=LIST, ok=False)  # effort is not reasoning_effort
        self.assertEqual(self.state.read_bytes(), saved)
        self.config(*role_args('review', JUDGE), inventory=LIST)
        self.assertTrue(self.config('validate', inventory=LIST)['valid'])

    def test_invalid_inventory_or_request_leaves_previous_profile_intact(self):
        self.config(*role_args('review', JUDGE), inventory=LIST)
        saved = self.state.read_bytes()
        args = role_args('review', JUDGE)
        for data in ['', '{', '{"models":[],"models":[]}', ' ' * (128 * 1024 + 1), [], {},
                     {'models': []}, {'models': [CHAT]}, {'models': [JUDGE, JUDGE]},
                     LIST | {'review.command': 'private-example'}, LIST | {'chat': {}},
                     {'models': [JUDGE | {'model': 'private-example;bad'}]},
                     {'models': [JUDGE | {'options': {'reasoning_effort': True}}]}]:
            self.config(*args, inventory=data, ok=False)
        self.config(*args, ok=False)
        for bad in [args + ['--global'], args + ['--option', 'reasoning_effort=low'],
                    args + ['--model', 'more'], args + ['--option', 'review.command=private-example'],
                    args[:-1] + ['effort=high'], args[:-1] + ['reasoning_effort=low'],
                    role_args('review', JUDGE | {'provider': 'wrong'}), role_args('review', JUDGE | {'model': 'judge'}),
                    ['role', 'builder', '--inherit', 'builder'], ['role', 'review', '--inherit', 'chat'],
                    ['role', 'overnight', '--inherit', 'builder'], ['role', 'other', '--inherit', 'chat']]:
            self.config(*bad, inventory=LIST, ok=False)
        for bad in [JUDGE | {'context': 1000000}, CURSOR | {'context': 200000},
                    CURSOR | {'options': {'contextWindow': '1m'}}, JUDGE | {'options': {'effort': '11'}},
                    JUDGE | {'options': {'maxMode': 'true'}}, JUDGE | {'options': {'command': 'private-example'}}]:
            self.config(*role_args('review', bad), inventory={'models': [bad]}, ok=False)
        self.assertEqual(self.state.read_bytes(), saved)
        self.state.chmod(0o644)
        self.config(*args, inventory=LIST, ok=False)
        self.state.chmod(0o600)
        self.assertEqual(self.state.read_bytes(), saved)

    def test_identity_check_is_read_only_and_fails_closed_on_missing_or_changed_receipts(self):
        self.config(*role_args('review', CURSOR), inventory=LIST)
        saved = self.state.read_bytes()
        result = CURSOR | {'max_mode': False}
        report = self.config('match', 'review', inventory=LIST | {'observed': result})
        self.assertIs(report['matched'], True)
        for row in [None, CURSOR, result | {'max_mode': True}, result | {'max_mode': 0},
                    result | {'model': 'vendor/example-fast'}, result | {'context': 1000000},
                    result | {'options': {'reasoning_effort': 'high'}}, JUDGE]:
            self.config('match', 'review', inventory=LIST | {'observed': row}, ok=False)
        self.config('match', 'review', inventory=LIST, ok=False)
        self.config('match', 'quick', inventory=LIST | {'observed': result}, ok=False)
        self.assertEqual(self.state.read_bytes(), saved)
        self.assertEqual(list(self.cwd.iterdir()), [self.state])

    def test_quoted_exact_words_warn_on_original_and_attachment_lines_without_live_export(self):
        raw = BRIEF.replace('\n', '\r\n')
        args = ['prompt', '--quote-only', '--reviewed', '--with-brief', '--where', '~/work/habits']
        proc = self.call('check.py', *args, data=raw)
        attachment = json.loads(proc.stdout)
        self.assertEqual(attachment['kind'], 'quote-only')
        self.assertIs(attachment['executable'], False)
        self.assertEqual(attachment['where'], '~/work/habits')
        self.assertIn('Use 3  \r\n  versions for café.  \r\n', ''.join(attachment['lines']))
        self.assertNotIn('5 rounds', proc.stdout + proc.stderr)
        self.assertNotIn('## Read first', proc.stdout)
        self.assertNotIn('\n## ', proc.stdout)
        self.assertIn('source line 2-3 (output line 3-4): 3 versions', proc.stderr)
        src = next(n for n, line in enumerate(raw.splitlines(), 1) if 'overnight' in line)
        out = next(n for n, line in enumerate(proc.stdout.splitlines(), 1) if 'overnight' in line)
        self.assertIn(f'source line {src} (output line {out}): overnight', proc.stderr)
        self.assertIn('never paste', proc.stderr.lower())
        self.assertEqual(proc.stdout, self.call('check.py', *args, data=raw).stdout)
        self.call('check.py', 'prompt', '--print', '--reviewed', data=proc.stdout, ok=False)
        self.assertFalse(list(self.cwd.iterdir()))

    def test_quote_mode_cannot_be_used_as_a_print_override_or_structural_bypass(self):
        quote = ['--quote-only', '--reviewed', '--with-brief']
        for flags in [quote + ['--print'], quote[:-1], ['--quote-only', '--with-brief'],
                      ['--print', '--reviewed', '--with-brief'], quote + ['--where', '../outside'],
                      quote + ['--where', 'apps/overnight'], quote + ['--where', '.env']]:
            self.call('check.py', 'prompt', *flags, data=BRIEF, ok=False)
        self.call('check.py', 'prompt', *quote, data=BRIEF.replace('exact?', 'exact'), ok=False)
        clean = BRIEF.replace('overnight', 'ordinary').replace('3  \n  versions', 'a counter')
        normal = self.call('check.py', 'prompt', '--print', '--reviewed', data=clean)
        self.assertNotIn('## Brief', normal.stdout)
        self.assertIn('## Goal', normal.stdout)
        self.assertFalse(normal.stderr)
        self.assertFalse(list(self.cwd.iterdir()))


if __name__ == '__main__':
    unittest.main()
