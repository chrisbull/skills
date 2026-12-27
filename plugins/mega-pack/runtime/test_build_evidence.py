"""Offline operator examples: synthetic evidence, no actual dispatch or installs."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
import zlib


PACK = Path(__file__).resolve().parents[1]
HX = PACK / 'toolkit/hundredx'


def guide(name):
    return (PACK / 'collections/hundredx' / (name + '.md')).read_text(encoding='utf-8')


class BuildEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.env = dict(HOME=tmp.name, TMPDIR=tmp.name, PATH='/usr/bin:/bin', GIT_CONFIG_NOSYSTEM='1',
                        GIT_CONFIG_GLOBAL='/dev/null', GIT_ALLOW_PROTOCOL='', GIT_TERMINAL_PROMPT='0')
        self.end = (datetime.now(timezone.utc) + timedelta(hours=4)).replace(microsecond=0).isoformat()

    def cli(self, *args, tool='100x.py', data='', cwd=None, reject=None):
        raw = data if isinstance(data, str) else json.dumps(data)
        p = subprocess.run([sys.executable, '-IB', HX / tool, *args], cwd=cwd or self.root,
                           env=self.env, input=raw, text=True, capture_output=True, timeout=10)
        self.assertNotIn('Traceback', p.stderr)
        if reject:
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(reject, p.stderr)
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        if tool == 'run.py' and args == ('report',):
            return p.stdout
        return json.loads(p.stdout)

    def example(self, name, prefix, *, tool='100x.py', values=None, **kwargs):
        # Parse one literal helper's arguments, not a shell, a script or a guide-provided path.
        start = f'python3 -IB "$HX/{tool}" {prefix}'
        lines = [line.strip() for line in guide(name).splitlines() if line.strip().startswith(start)]
        self.assertEqual(len(lines), 1, start)
        tokens = shlex.split(lines[0].partition(' < ')[0])[3:]
        args = [re.sub(r'\$(\w+)', lambda m: (values or {})[m[1]], token) for token in tokens]
        return self.cli(*args, tool=tool, **kwargs)

    def test_fill_round_is_a_decision_not_a_second_ship_or_finish(self):
        self.cli('init', 'Export')
        self.cli('clock', 'set', self.end, '--fill')
        self.cli('ask', 'export', 'March only', tool='run.py')
        self.cli('rule', 'month', 'logic', 'Exclude April', 'bounded', 'probe', 'export.py', tool='run.py')
        for observation in ('fail', 'pass'):
            self.cli('verify', 'month', observation, 'Fixture ' + observation, tool='run.py')
        for stage in ('core', 'build', 'depth', 'polish', 'must-not-break', 'review'):
            self.cli('stage', stage, 'Fixture ' + stage)
        self.example('build', 'resolve export ', tool='run.py')
        self.example('build', 'stage ship ')
        before = self.cli('recover')
        self.example('build', 'log round ')
        self.example('build', 'log round ', reject='duplicate decision')
        self.assertEqual(self.cli('recover'), before)
        event = self.cli('log', 'report')['events'][0]
        self.assertEqual((event['stage'], event['result']), ('round', 'keep'))
        self.cli('finish', 'Not yet', reject='fill work time remains')

    def test_loop_planning_cannot_settle_a_partial_review(self):
        self.cli('init', 'Review export')
        plan = self.example('judge', 'review-call --plan --loop fill-1')
        self.assertEqual((plan['ask'], plan['launched']), ('.100x/loops/fill-1/ask.md', False))
        ids = dict(round='fill-1', host_id='fixture-1', commit='a'*40, start='10', deadline='70')
        self.example('judge', 'review-start ', tool='run.py', values=ids)
        self.cli('stage', 'core', 'Still pending', reject='reconcile pending reviews')
        self.example('judge', 'review-end ', tool='run.py', values=ids)
        self.assertEqual(self.cli('recover')['review_jobs']['fill-1']['outcome'], 'unreviewed')
        self.cli('triage', data={'status': 'partial'}, reject='partial or unreviewed')
        self.assertFalse((self.root / '.100x').exists())

    def test_queue_bound_reminder_is_a_receipt_only_and_needs_confirmed_cancellation(self):
        self.example('overnight', 'night start ', values=dict(end=self.end))
        self.example('overnight', 'watchdog prompt ')
        self.assertEqual(self.cli('watchdog', 'status'), {'recorded': False})
        values = dict(task='synthetic-1')
        self.example('overnight', 'watchdog record ', values=values)
        self.example('overnight', 'watchdog record ', values=values, reject='existing task')
        self.cli('night', 'end')
        self.assertTrue(self.cli('watchdog', 'status')['disarm'])
        self.cli('watchdog', 'clear', 'wrong', '--cancelled', reject='matching cancelled')
        self.assertFalse(self.example('overnight', 'watchdog clear ', values=values)['recorded'])
        self.assertIsNone(self.cli('clock')['mode'])

    def test_first_failure_retry_requires_new_claim_then_blocks_after_second_receipt(self):
        self.cli('night', 'start', '--reviewed', '--until', self.end, '--brief', 'habits', 'Show habit')
        first = self.cli('night', 'next')
        self.cli('night', 'claim', first['work'], 'child-1')
        self.cli('night', 'started', first['work'], 'child-1')
        one = self.cli('night', 'receipt', first['work'], 'child-1', 'failed', data='incomplete\nMissing list')
        self.assertEqual(one['state'], 'retry')
        retry = self.cli('night', 'next')
        self.assertEqual((retry['mode'], retry['attempt']), ('retry', 2))
        self.assertNotEqual(first['work'], retry['work'])
        values = dict(work2=retry['work'], child2='child-2')
        self.example('overnight', 'night started ', values=values, reject='matching running')
        self.example('overnight', 'night claim ', values=dict(values, child2='child-1'), reject='fresh child')
        self.example('overnight', 'night claim ', values=values)
        self.example('overnight', 'night started ', values=values)
        final = self.example('overnight', 'night receipt "$work2"', values=values, data='incomplete\nList empty')
        self.assertEqual((final['state'], final['reason']), ('blocked', 'incomplete'))
        self.assertEqual(self.cli('night', 'next')['reason'], 'no_pending_work')
        self.assertEqual(self.cli('night', 'history', 'habits')['history'][-1]['index'], final['last_receipt'])

    def test_preexisting_limits_and_legacy_records_survive_a_new_isolated_start(self):
        self.assertEqual(self.example('build-rules', 'config print')['subagents.atOnce'], 1)
        self.assertFalse(list(self.root.iterdir()))
        (self.root / '.100x').mkdir()
        state = self.root / '.100x/STATE.md'
        state.write_text('Legacy run')
        self.cli('config', 'set', 'subagents.atOnce', '2', '--local')
        self.assertEqual(self.example('build-rules', 'config print')['subagents.atOnce'], 2)
        self.cli('init', '--fresh', reject='unknown journal option')
        fresh = self.root / 'tip-splitter'
        fresh.mkdir()
        self.example('build-details', 'init ', values=dict(goal='Split a tip'), cwd=fresh)
        journal = fresh / '.megapack-100x.jsonl'
        rows = journal.read_text().splitlines()
        self.assertEqual([json.loads(line)[0] for line in rows], ['init'])
        self.assertEqual(self.example('build-details', 'status', cwd=fresh)['goal'], 'Split a tip')
        self.example('build-details', 'log ', tool='run.py', values=dict(base='a' * 40), cwd=fresh)
        rows = journal.read_text().splitlines()
        self.assertEqual([json.loads(line)[0] for line in rows], ['init', 'log'])
        self.assertIn('tip-splitter', json.loads(rows[-1])[1])
        self.cli('init', 'New task', cwd=fresh, reject='File exists')
        self.assertEqual(journal.read_text().splitlines(), rows)
        self.assertEqual(state.read_text(), 'Legacy run')
        self.assertFalse((self.root / '.megapack-100x.jsonl').exists())

    def test_named_family_requires_an_exact_allowed_profile_separate_from_lite(self):
        section = guide('setup-details').split('### Newest versions', 1)[1].split('### Judge and backup', 1)[0]
        samples = re.findall(r'```json\n(.*?)\n```', section, re.S)
        self.assertEqual(len(samples), 1, 'eligible.json must be a complete, separate example')
        inventory = json.loads(samples[0])
        self.assertEqual([row['model'] for row in inventory['models']], ['judge-r10', 'judge-r9'])
        self.example('setup-details', 'config role review --provider fixture --model judge-r10 ',
                     tool='control.py', data=dict(models=inventory['models'][1:]), reject='does not match')
        self.assertFalse(list(self.root.iterdir()))
        result = self.example('setup-details', 'config role review --provider fixture --model judge-r10 ',
                              tool='control.py', data=inventory)
        self.assertTrue(result['preview'])
        self.assertEqual(result['target'], inventory['models'][0])
        self.assertFalse(list(self.root.iterdir()))
        self.cli('config', 'preset', 'lite', tool='control.py')
        self.assertIsNone(self.cli('config', 'get', 'review.target'))

    def test_every_current_failure_is_reported_and_structured_resume_is_one_decision(self):
        self.cli('init', 'Export')
        for key in ('month', 'header'):
            self.cli('rule', key, 'logic', key, 'bounded', 'probe', key+'.py', tool='run.py')
            self.cli('verify', key, 'fail', key+' | missing', '0', '1', tool='run.py')
        summary = self.example('resume', 'verify status')
        self.assertEqual(summary['reported_checks'], {'month':'fail', 'header':'fail'})
        self.assertEqual(summary['evidence']['header']['note'], 'header | missing')
        partial = self.root / 'export.py'
        partial.write_text('half-written')
        self.cli('log', 'start', 'March', 'Requested month', 'measured. March requested', 'keep',
                 '--alternate', 'April', '--change', 'Scoped export')
        values = dict(interruption='pause-1', commit='a'*40)
        self.example('resume', 'log resume ', values=values)
        self.example('resume', 'log resume ', values=values, reject='duplicate decision')
        report = self.cli('log', 'report')
        self.assertEqual([e['stage'] for e in report['events']], ['start', 'resume'])
        self.assertIn('pause-1', str(report['events'][-1]))
        self.assertFalse(self.cli('recover')['resumes'])
        self.assertEqual(partial.read_text(), 'half-written')

    def test_report_distinguishes_a_broken_control_from_the_latest_implementation_result(self):
        self.cli('init', 'Export')
        self.cli('rule', 'month', 'logic', 'Only March rows', 'bounded', 'probe', 'export.py', tool='run.py')

        def check(expected, note):
            record = self.example('resume', 'verify status')
            self.assertEqual(record['reported_checks']['month'], expected)
            self.assertEqual(record['evidence']['month'], {'result': expected, 'note': note})
            return [event['result'] for event in record['observations']['month']]

        self.cli('verify', 'month', 'fail', 'Broken control: April leaked', tool='run.py')
        self.assertEqual(check('fail', 'Broken control: April leaked'), ['fail'])
        self.cli('verify', 'month', 'pass', 'Real export: March only', tool='run.py')
        self.assertEqual(check('pass', 'Real export: March only'), ['fail', 'pass'])
        self.cli('verify', 'changed', 'export.py')
        self.assertEqual(check('stale', 'Real export: March only'), ['fail', 'pass'])
        self.cli('verify', 'month', 'fail', 'Real export: April leaked', tool='run.py')
        self.assertEqual(check('fail', 'Real export: April leaked'), ['fail', 'pass', 'fail'])
        self.cli('verify', 'month', 'pass', 'Repaired export: March only', tool='run.py')
        self.assertEqual(check('pass', 'Repaired export: March only'), ['fail', 'pass', 'fail', 'pass'])
        report = guide('resume').split('## Check status', 1)[0]
        self.assertNotIn('the only red observation', report)
        self.assertIn('no subsequent valid result for the current implementation', report)
        self.assertIn('restored verification', report)

    def test_mockup_comparison_does_not_seal_a_run_or_prove_the_gesture(self):
        self.example('quick', 'decision core \'fine\'', tool='receipts.py')
        result = self.cli('log', 'report')
        self.assertEqual((result['events'][0]['choice'], result['events'][0]['alternate']), ('fine', 'dud'))
        self.assertFalse(result['decisions_closed'])
        self.assertFalse((self.root / '.megapack-100x.jsonl').exists())
        self.example('quick', 'decision core \'fine\'', tool='receipts.py', reject='duplicate decision')

    def test_solo_siblings_keep_their_own_red_control_and_no_independent_review(self):
        for i in range(3):
            sibling = self.root / f'direction-{i}'
            sibling.mkdir()
            values = dict(goal=f'Export {i}', model='fixture')
            self.example('quick', 'init ', values=values, cwd=sibling)
            self.example('quick', 'log "Mode: solo', tool='run.py', values=values, cwd=sibling)
            self.example('quick', 'verify cover export.py', cwd=sibling, reject='NO RULE')
            if i == 1:  # A dud stops without fictitious passes or a production finish.
                self.cli('finish', 'Dud', cwd=sibling, reject='expected core')
                continue
            self.example('quick', 'verify add month ', cwd=sibling)
            self.example('quick', 'verify run month --reported pass ', cwd=sibling, reject='failing check')
            self.example('quick', 'verify run month --reported fail ', cwd=sibling)
            self.example('quick', 'verify run month --reported pass ', cwd=sibling)
            self.assertEqual(self.cli('recover', cwd=sibling)['reported_checks'], {'month': 'pass'})
            self.cli('triage', data=dict(status='complete', builder='same', reviewer='same'),
                     cwd=sibling, reject='self-review')

    def test_solo_round_one_at_review_cannot_add_a_rule_or_claim_coverage(self):
        self.example('quick', 'init ', values=dict(goal='Export'))
        self.example('quick', 'log "Mode: solo', tool='run.py', values=dict(model='fixture'))
        self.cli('rule', 'totals', 'logic', 'Subtotal', 'bounded', 'probe', 'totals.py', tool='run.py')
        for observation in ('fail', 'pass'):
            self.cli('verify', 'totals', observation, 'Fixture ' + observation, tool='run.py')
        for stage in ('core', 'build', 'depth', 'polish', 'must-not-break'):
            self.cli('stage', stage, 'Fixture ' + stage)
        self.example('quick', 'verify cover export.py', reject='NO RULE')
        self.example('quick', 'verify add month ', reject='before closing verification')
        state = self.example('quick', 'verify status')
        self.assertEqual((state['next'], state['reported_checks']), ('review', {'totals': 'pass'}))
        self.assertFalse(state['review_jobs'])
        self.assertIsNone(state['finish_summary'])

    def test_wrapup_translates_a_deadline_without_starting_a_fill_or_asserting_a_clean_build(self):
        self.example('cook-wrapup', 'clock set ', values=dict(end='by 5pm'), reject='expected ISO')
        self.assertFalse(list(self.root.iterdir()))
        clock = self.example('cook-wrapup', 'clock set ', values=dict(end=self.end))
        self.assertEqual((clock['mode'], clock['deadline']), ('normal', self.end))
        self.assertFalse(clock['expired'])
        self.cli('init', 'Keep the total path')
        self.example('cook-wrapup', 'log ', tool='run.py')
        state = self.cli('recover')
        self.assertIsNone(state['finish_summary'])
        self.assertFalse(state['reported_checks'])
        self.assertIn('payments', (self.root / '.megapack-100x.jsonl').read_text())

    def git_fixture(self, name='fixture', inherited=False):
        # A private loose-object fixture with no commit command and no parent repository access.
        repo = self.root / name
        db = repo / '.git'
        (db / 'refs').mkdir(parents=True)

        def obj(kind, content):
            raw = f'{kind} {len(content)}\0'.encode() + content
            oid = hashlib.sha1(raw).hexdigest()
            path = db / 'objects' / oid[:2] / oid[2:]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(zlib.compress(raw))
            return oid

        ignore = obj('blob', b'.worktrees/\ngenerated/\n')
        entries = b'100644 .gitignore\0' + bytes.fromhex(ignore)
        if inherited:
            state = obj('blob', b'Stage: build\n')
            legacy = obj('tree', b'100644 STATE.md\0' + bytes.fromhex(state))
            entries = b'40000 .100x\0' + bytes.fromhex(legacy) + entries
        tree = obj('tree', entries)
        commit = obj('commit', f'tree {tree}\n\nfixture\n'.encode())
        (db / 'refs/heads').mkdir()
        (db / 'refs/heads/main').write_text(commit+'\n')
        (db / 'HEAD').write_text('ref: refs/heads/main\n')
        (repo / '.gitignore').write_text('.worktrees/\ngenerated/\n')

        def git(*args):
            return subprocess.run(['/usr/bin/git', *args], cwd=repo, env=self.env, capture_output=True,
                                  check=True, text=True, timeout=10).stdout.strip()

        self.assertEqual(git('rev-parse', '--show-toplevel'), str(repo.resolve()))
        git('read-tree', 'HEAD')
        git('check-ignore', '-q', '--no-index', '--', '.worktrees/')
        return repo, commit, git

    def test_fresh_task_keeps_the_dirty_source_brief_records_and_shared_tags(self):
        repo, base, git = self.git_fixture()
        old = repo / '.100x'
        old.mkdir()
        paths = ['brief.md', '.100x/STATE.md', '.100x/project.md']
        for path, text in zip(paths, ['Split a tip', 'Stage: build', 'Old invoice project']):
            (repo / path).write_text(text)
        refs = repo / '.git/refs/tags/100x'
        refs.mkdir(parents=True)
        (refs / 'core').write_text(base+'\n')
        fresh = repo / '.worktrees/tip-splitter'
        ns = ['tag', '--list', '100x', '100x/tip-splitter', '100x/tip-splitter/*']
        tags = ['for-each-ref', '--format=%(refname) %(objectname)', 'refs/tags']
        def snapshot():
            return (git('branch', '--show-current'), git('rev-parse', 'HEAD'), git(*tags),
                    git('hash-object', '--no-filters', '--', *paths),
                    git('status', '--porcelain=v1', '--untracked-files=all'))

        self.assertEqual(git(*ns), '')
        self.assertEqual(git('rev-parse', '--verify', 'refs/heads/main^{commit}'), base)
        self.assertEqual(git('ls-files', '--others', '--exclude-standard', '--', 'brief.md'), 'brief.md')
        before = snapshot()
        self.assertIn('?? brief.md', before[-1])
        self.assertIn('refs/tags/100x/core', before[2])
        text = guide('build-details')
        self.assertIn('git -C "$repo" tag --list 100x 100x/tip-splitter \'100x/tip-splitter/*\'', text)
        # Recognize only the demonstrated argv, never run Markdown as a shell program.
        add = 'git -C "$repo" worktree add -b task/tip-splitter "$fresh" "$base"'
        self.assertIn(add, text)
        self.assertEqual(git('branch', '--list', 'task/tip-splitter'), '')
        git('worktree', 'add', '-b', 'task/tip-splitter', str(fresh), base)
        self.assertEqual(git('-C', str(fresh), 'branch', '--show-current'), 'task/tip-splitter')
        self.assertEqual(git('-C', str(fresh), 'rev-parse', 'HEAD'), base)
        status = ('-C', str(fresh), 'status', '--porcelain=v1', '--untracked-files=all', '--ignored')
        self.assertEqual(git(*status), '')
        self.assertFalse((fresh / 'brief.md').exists())
        self.assertFalse((fresh / '.100x').exists())
        self.example('build-details', 'handoff status', cwd=fresh)
        self.example('build-details', 'config print', cwd=fresh)
        values = dict(goal='Split a tip')
        self.example('build-details', 'init ', values=values, cwd=fresh)
        state = self.example('build-details', 'status', cwd=fresh)
        self.assertEqual((state['goal'], state['next']), ('Split a tip', 'core'))
        self.example('build-details', 'log ', tool='run.py', values=dict(base=base), cwd=fresh)
        report = self.example('build-details', 'report', tool='run.py', cwd=fresh)
        self.assertIn('init | Split a tip', report)
        self.assertEqual(report.count(f'Started tip-splitter separately at {base}'), 1)
        self.example('build-details', 'init ', values=values, cwd=fresh, reject='File exists')
        self.assertEqual(before, snapshot())
        self.assertFalse((repo / '.megapack-100x.jsonl').exists())

    def fresh_gate(self, text, git, base, fresh=None):
        # Interpret only the two documented `test -z` gates. No shell or guide-supplied argv.
        block = next(b for b in text.split('```sh\n')[1:] if 'source_state()' in b).split('```')[0]
        lines = [line.strip() for line in block.splitlines()]
        self.assertEqual(lines[:2], ['(', 'set -eu'])
        if fresh is None:
            queries = {
                'branches': ['branch', '--list', 'task', 'task/tip-splitter', 'task/tip-splitter/*'],
                'tags': ['tag', '--list', '100x', '100x/tip-splitter', '100x/tip-splitter/*'],
                'prior': ['ls-tree', '--name-only', '$base', '--', 'brief.md', '.100x',
                          '.megapack-100x.jsonl', '.megapack-100x-control.json',
                          '.megapack-100x-receipts.jsonl', '.megapack-night']}
            end = lines.index('git -C "$repo" worktree add -b task/tip-splitter "$fresh" "$base"')
            location = '$repo'
        else:
            queries = {'state': ['status', '--porcelain=v1', '--untracked-files=all', '--ignored']}
            end = lines.index('cd "$fresh"')
            self.assertLess(end, lines.index('python3 -IB "$HX/100x.py" init "$goal"'))
            location = '$fresh'
        # Fail closed if the example changes shell options before the gate.
        self.assertEqual([line for line in lines[:end] if re.search(r'\bset\s+[+-]', line)], ['set -eu'])
        self.assertEqual(lines[end-1], 'test -z "' + ''.join('$' + k for k in queries) + '"')
        output = []
        for i, (name, args) in enumerate(queries.items(), end-1-len(queries)):
            self.assertTrue(lines[i].startswith(name + '=$(') and lines[i].endswith(')'))
            self.assertEqual(shlex.split(lines[i][len(name)+3:-1]), ['git', '-C', location, *args])
            cwd = [] if fresh is None else ['-C', str(fresh)]
            output.append(git(*cwd, *(base if x == '$base' else x for x in args)))
        return not ''.join(output)

    def test_fresh_task_refuses_colliding_tag_or_ignored_controller_without_removing_either(self):
        tagged, base, git = self.git_fixture('tagged')
        collision = tagged / '.git/refs/tags/100x/tip-splitter'
        collision.parent.mkdir(parents=True)
        collision.write_text(base+'\n')
        self.assertEqual(git('tag', '--list', '100x', '100x/tip-splitter', '100x/tip-splitter/*'),
                         '100x/tip-splitter')
        text = guide('build-details')
        self.assertFalse(self.fresh_gate(text, git, base))
        with self.assertRaises(AssertionError):
            self.fresh_gate(text.replace('test -z "$branches$tags$prior"', ':'), git, base)
        self.assertFalse((tagged / '.worktrees/tip-splitter').exists())
        self.assertEqual(git('rev-parse', 'refs/tags/100x/tip-splitter'), base)

        prior, base, git = self.git_fixture('inherited', inherited=True)
        paths = ['brief.md', '.100x', '.megapack-100x.jsonl', '.megapack-100x-control.json',
                 '.megapack-100x-receipts.jsonl', '.megapack-night']
        self.assertIn('git -C "$repo" ls-tree --name-only "$base" -- ' + ' '.join(paths), guide('build-details'))
        self.assertEqual(git('ls-tree', '--name-only', base, '--', *paths), '.100x')
        self.assertFalse(self.fresh_gate(text, git, base))
        self.assertFalse((prior / '.worktrees/tip-splitter').exists())

        repo, base, git = self.git_fixture('stale')
        fresh = repo / '.worktrees/tip-splitter'
        self.assertTrue(self.fresh_gate(text, git, base))
        git('worktree', 'add', '-b', 'task/tip-splitter', str(fresh), base)
        self.assertTrue(self.fresh_gate(text, git, base, fresh))
        (repo / '.git/info').mkdir(exist_ok=True)
        (repo / '.git/info/exclude').write_text('.megapack-100x-control.json\n')
        stale = fresh / '.megapack-100x-control.json'
        stale.write_text('{}')
        self.assertEqual(git('-C', str(fresh), 'status', '--porcelain=v1'), '')
        self.assertEqual(git('-C', str(fresh), 'status', '--porcelain=v1', '--untracked-files=all', '--ignored'),
                         '!! .megapack-100x-control.json')
        self.assertIn('git -C "$fresh" status --porcelain=v1 --untracked-files=all --ignored', guide('build-details'))
        self.assertFalse(self.fresh_gate(text, git, base, fresh))
        for query, directory in [('branches=$(', None), ('state=$(git -C "$fresh"', fresh)]:
            with self.subTest(query=query), self.assertRaises(AssertionError):
                self.fresh_gate(text.replace(query, 'set +e\n  ' + query), git, base, directory)
        with self.assertRaises(AssertionError):
            self.fresh_gate(text.replace('test -z "$state"', ':'), git, base, fresh)
        self.assertEqual(stale.read_text(), '{}')
        self.assertFalse((fresh / '.megapack-100x.jsonl').exists())

    def test_wrapup_checks_a_detached_fixture_and_detects_untracked_or_ignored_outputs(self):
        repo, commit, git = self.git_fixture()
        check = repo / '.worktrees/wrapup-check'
        git('worktree', 'add', '--detach', str(check), commit)
        self.assertEqual(git('-C', str(check), 'rev-parse', 'HEAD'), commit)
        self.assertEqual(git('-C', str(check), 'branch', '--show-current'), '')
        status = ['status', '--porcelain=v1', '--untracked-files=all', '--ignored']
        self.assertIn('git -C "$check" ' + ' '.join(status), guide('cook-wrapup'))
        self.assertEqual(git('-C', str(check), *status), '')
        (check / 'generated').mkdir()
        (check / 'generated/result').write_text('temporary')
        (check / 'unclaimed').write_text('unrelated')
        dirty = git('-C', str(check), *status)
        self.assertIn('!! generated/result', dirty)
        self.assertIn('?? unclaimed', dirty)
        self.assertEqual((check / 'unclaimed').read_text(), 'unrelated')
        # Only the fixture creator knows both outputs are disposable. Confirm the clean removal path.
        (check / 'unclaimed').unlink()
        (check / 'generated/result').unlink()
        (check / 'generated').rmdir()
        self.assertEqual(git('-C', str(check), *status), '')
        self.assertEqual(git('-C', str(check), 'rev-parse', '--verify', 'HEAD^{commit}'), commit)
        git('worktree', 'remove', str(check))
        self.assertFalse(check.exists())
        self.assertNotIn(str(check.resolve()), git('worktree', 'list', '--porcelain'))


if __name__ == '__main__':
    unittest.main()
