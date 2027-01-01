"""Only synthetic plans, diffs, terminal answers, and throwaway local runners."""
import json
import os
from pathlib import Path
import runpy
from unittest.mock import patch
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
BASE, HEAD = '1' * 40, '3' * 40


class Workflows(unittest.TestCase):
    def setUp(self):
        # MCP fixtures copy runtime/ while the Node suite runs; keep scratch data out of it.
        temp = tempfile.TemporaryDirectory(dir=HERE.parent / 'tests')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, tool, *args, data='', code=0):
        p = subprocess.run([sys.executable, '-IB', str(HERE / f'{tool}.py'), *args],
                           cwd=self.root, input=data, capture_output=True, text=True)
        self.assertEqual(p.returncode, code, p.stderr or p.stdout)
        self.assertNotIn('Traceback', p.stderr)
        self.assertNotIn('private-example', p.stdout + p.stderr)
        return p.stdout

    def test_idea_directory_idempotent_without_following_links(self):
        self.cli('project_checks', 'ideas')
        doc = self.root / 'docs/ideas/note.md'
        doc.write_text('keep')
        self.cli('project_checks', 'ideas')
        self.assertEqual(doc.read_text(), 'keep')
        (self.root / 'docs').rename(self.root / 'other')
        (self.root / 'docs').symlink_to('other')
        self.cli('project_checks', 'ideas', code=2)

    def test_floor_reports_only_changed_lines_and_checks_hunk_sizes(self):
        header = 'diff --git a/ci.yml b/ci.yml\n--- a/ci.yml\n+++ b/ci.yml\n'
        changes = '@@ -2,2 +2,3 @@\n # skip\n-coverage: 95\n+coverage: 60\n+test.skip("private-example")\n'
        result = self.cli('project_checks', 'floor', data=header + changes, code=1)
        self.assertIn('coverage', result)
        self.assertIn('skip', result)
        self.assertNotIn('private-example', result)
        self.cli('project_checks', 'floor', data=header + changes.replace('60', '98').replace('test.skip', 'test'))
        self.cli('project_checks', 'floor', data=header + changes[:-4].rsplit('\n', 1)[0], code=2)
        self.cli('project_checks', 'floor', data='broken', code=2)
        safe = header + '@@ -1 +1 @@\n-# before\n+# after\n'
        for trailing in (header, 'diff --git a/a b/a\n'):
            self.cli('project_checks', 'floor', data=safe + trailing, code=2)
        self.cli('project_checks', 'floor', data=header + '@@ -1 +1 @@\n-assert x\n+pass\n', code=1)
        self.cli('project_checks', 'floor', data='--- a/tests/one.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-assert expected\n', code=1)

    def test_ledger_respects_failed_empty_and_duplicate_work(self):
        start = self.cli('plan_ledger', 'start', '2', BASE, data='### Task 2: solve\nprivate-example\n')
        self.assertIn(BASE, start)
        for head, status, count in [(HEAD, '1', '10'), (HEAD, '0', '0'), (BASE, '0', '4')]:
            self.assertEqual(self.cli('plan_ledger', 'finish', head, 'unit', status, count,
                                      data=start, code=2), '')
        done = self.cli('plan_ledger', 'finish', HEAD, 'unit', '0', '4', data=start)
        summary = self.cli('plan_ledger', 'review', data=done)
        self.assertIn(BASE + '..' + HEAD, summary)
        self.assertIn('unit', summary)
        ambiguous = done.replace('"exit": 0', '"exit": 1, "exit": 0')
        for invalid in (done + done, start, '', ambiguous, done.replace('"tests": 4', '"tests": 0')):
            self.cli('plan_ledger', 'review', data=invalid, code=2)
        self.cli('plan_ledger', 'start', '2', BASE, data='### Task 21: other\nno\n', code=2)

    def test_manual_steps_stop_without_accepting_free_text(self):
        trace = self.cli('manual_steps', 'repro', 'Open fixture', 'Press submit', data='pass\nfail\n', code=1)
        self.assertEqual(json.loads(trace)['outcomes'], ['pass', 'fail'])
        self.cli('manual_steps', 'setup', 'Check permission', 'Verify locally', data='done\nready\n')
        self.cli('manual_steps', 'setup', 'Check permission', data='blocked\n', code=1)
        self.cli('manual_steps', 'repro', 'Open fixture', data='private-example\n', code=2)
        self.cli('manual_steps', 'setup', 'Check permission', data='', code=2)

    def runner(self, body):
        path = self.root / 'fixture tool'
        path.write_text('#!/bin/sh\nset -eu\n' + body + '\n')
        path.chmod(0o700)
        return str(path)

    def test_offline_runner_gets_html_on_stdin_and_must_produce_valid_results(self):
        mock = self.runner('read -r line; test "$line" = "<main>"; printf \'%s\\n\' \'{"violations":[{"impact":"critical"}]}\'')
        out = self.cli('local_checks', 'accessibility', mock, data='<main>\n', code=1)
        self.assertEqual(json.loads(out)['blocking'], 1)
        for body in ('exit 1', 'printf private-example', 'printf \'{"violations":[],"errors":[1]}\''):
            self.cli('local_checks', 'accessibility', self.runner(body), data='<main>\n', code=2)
        self.cli('local_checks', 'accessibility', self.runner('printf \'{"violations":[]}\''), data='<main>\n')
        self.cli('local_checks', 'accessibility', 'npx', data='<main>\n', code=2)
        self.assertEqual([p.name for p in self.root.iterdir()], ['fixture tool'])

    def test_isolation_runs_in_separate_empty_workspaces(self):
        runner = self.runner('test ! -e marker; : > marker; if [ "$1" = b ]; then : > found; fi')
        out = self.cli('local_checks', 'isolate', runner, 'found', 'a', 'b', 'c', code=1)
        self.assertEqual(json.loads(out)['polluter'], 'b')
        self.cli('local_checks', 'isolate', runner, 'found', 'a', 'c')
        self.cli('local_checks', 'isolate', runner, '../found', 'a', code=2)
        self.cli('local_checks', 'isolate', self.runner('exit 1'), 'found', 'a', code=2)
        # A setup failure can leave the same marker as the bug. It is not a hit.
        self.cli('local_checks', 'isolate', self.runner(': > found; exit 1'), 'found', 'a', code=2)
        self.cli('local_checks', 'isolate', runner, 'found', code=2)
        self.assertEqual([p.name for p in self.root.iterdir()], ['fixture tool'])

    def test_swapping_docs_during_creation_does_not_redirect_the_write(self):
        (self.root / 'docs').mkdir()
        other = self.root / 'other'
        other.mkdir()
        original = os.mkdir
        def swap(path, *args, **kwargs):
            if Path(path).name == 'ideas':
                (self.root / 'docs').rename(self.root / 'saved')
                (self.root / 'docs').symlink_to(other)
            return original(path, *args, **kwargs)
        previous = Path.cwd()
        try:
            os.chdir(self.root)
            with patch('os.mkdir', swap):
                runpy.run_path(str(HERE / 'project_checks.py'))['ideas']()
        finally:
            os.chdir(previous)
        self.assertFalse((other / 'ideas').exists())
        self.assertTrue((self.root / 'saved/ideas').is_dir())

    def test_threshold_changes_are_scoped_even_when_lines_move(self):
        diff = ('--- a/coverage.yml\n+++ b/coverage.yml\n@@ -1,2 +1,2 @@\n'
                '-frontend: {lines: 95}\n-backend: {lines: 60}\n')
        self.cli('project_checks', 'floor', data=diff + '+frontend: {lines: 60}\n+backend: {lines: 95}\n', code=1)
        self.cli('project_checks', 'floor', data=diff + '+backend: {lines: 60}\n+frontend: {lines: 95}\n')

    def test_yaml_thresholds_belong_to_their_indented_parent(self):
        diff = ('--- a/coverage.yml\n+++ b/coverage.yml\n@@ -1,5 +1,5 @@\n'
                ' modules:\n-  frontend:\n-    lines: 95\n-  backend:\n-    lines: 60\n')
        self.cli('project_checks', 'floor', data=diff + '+  backend:\n+    lines: 95\n+  frontend:\n+    lines: 60\n', code=1)
        self.cli('project_checks', 'floor', data=diff + '+  backend:\n+    lines: 60\n+  frontend:\n+    lines: 95\n')

    def test_yaml_metric_context_can_move_to_a_different_owner(self):
        header = '--- a/coverage.yml\n+++ b/coverage.yml\n@@ -1,4 +1,4 @@\n'
        self.cli('project_checks', 'floor', data=header + '-frontend:\n+backend:\n   lines: 95\n-backend:\n+frontend:\n   lines: 60\n', code=1)

    def test_scope_ignores_cosmetic_indentation(self):
        header = '--- a/coverage.yml\n+++ b/coverage.yml\n@@ -1,3 +1,3 @@\n'
        self.cli('project_checks', 'floor', data=header + ' modules:\n-  api:\n-    lines: 95\n+    api:\n+        lines: 95\n')

    def test_manual_steps_do_not_split_one_long_line(self):
        self.assertEqual(self.cli('manual_steps', 'repro', 'one', 'two',
                                  data='pass' + ' ' * 28 + 'pass\n', code=2), '')

    def test_adapter_stops_at_the_output_limit_before_it_finishes(self):
        runner = self.runner('exec "' + sys.executable + '" -IB -c \'import sys, pathlib; '
                             'sys.stdout.buffer.write(b"x" * (18 * 1024 * 1024)); '
                             'pathlib.Path(sys.argv[1]).touch()\' "${0%/*}/finished"')
        self.cli('local_checks', 'accessibility', runner, data='<main>\n', code=2)
        self.assertFalse((self.root / 'finished').exists())

    def test_receipt_example_captures_test_failure_before_other_commands(self):
        guide = (HERE / 'workflows.md').read_text()
        self.assertIn('"$test_command" || test_status=$?', guide)
        self.assertIn('finish "$head" unit "$test_status" "$tests"', guide)
        self.assertNotIn('"$status"', guide)

    def test_boundary_template_separates_package_apis_and_internals(self):
        script = """
          const {forbidden: rules} = require(process.argv[1]);
          const blocked = (from, to) => rules.some(rule => {
            if (rule.to.circular) return false;
            const captures = new RegExp(rule.from.path || '').exec(from);
            const allowed = (p, s) => !p || !new RegExp(p.replace('$1', captures[1])).test(s);
            return captures && allowed(rule.from.pathNot, from) && new RegExp(rule.to.path).test(to) && allowed(rule.to.pathNot, to);
          });
          const checks = [ ['apps/web.ts', 'packages/a/api.ts', false], ['apps/web.ts', 'packages/a/lib/db.ts', true],
            ['packages/a/api.ts', 'packages/a/lib/db.ts', false], ['packages/a/api.ts', 'packages/b/lib/db.ts', true],
            ['packages/a/tests/test.ts', 'packages/a/lib/db.ts', true], ['packages/a/tests/test.ts', 'packages/a/tests/data.ts', false] ];
          for (const [from, to, expected] of checks) if (blocked(from, to) !== expected) throw Error(from + ' -> ' + to);
        """
        p = subprocess.run(['node', '-e', script, str(HERE / 'deep_modules.cjs')],
                           cwd=self.root, text=True, capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)


if __name__ == '__main__':
    unittest.main()
