"""Check the live workflow index and distinguish inspection from actual execution."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'benchmarks/check_workflows.py'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pack = load('pack', ROOT / 'runtime/pack.py')


class Acceptance(unittest.TestCase):
    def test_retained_population_includes_every_craft_and_webmotion_case(self):
        scores = pack.decode(pack.read(ROOT, 'benchmarks/workflows.json'))
        craft = pack.decode(pack.read(ROOT, 'collections/craft/cases.json'))
        self.assertEqual([c['source'] for c in craft], ['lower-thirds'] * 3 + ['kinetic-typography'] * 3)
        self.assertEqual([row[:2] for row in scores['craft']], [
            [c['source'], 'P' * len(c['assertions'])] for c in craft])
        self.assertEqual(sum(len(c['assertions']) for c in craft), 28)
        self.assertEqual(len(scores['webmotion']), 33)
        web = {row[0] for row in scores['webmotion']}
        self.assertEqual(len(web), 17)
        self.assertIn('lottie-animation', web)
        self.assertEqual(sum(map(len, scores.values())), 253)
        self.assertEqual(sum(len(row[1]) for group in scores.values() for row in group), 868)
        _, supplement = pack.supplemental_trials()
        main_ids = {(family, row[0]) for family, group in scores.items() for row in group}
        extra_ids = {(family, row[0]) for family, group in supplement.items() for row in group}
        self.assertEqual((len(main_ids), len(extra_ids), len(main_ids | extra_ids)), (199, 13, 212))
        self.assertEqual(sum(map(len, supplement.values())), 13)
        self.assertEqual(sum(len(row[1]) for group in supplement.values() for row in group), 39)
        self.assertEqual({p.stem for p in (ROOT / 'benchmarks').glob('acceptance-*.json')},
                         {'acceptance-visual', 'acceptance-webmotion'})

    def test_exact_read_has_scoped_expectations_not_a_pass(self):
        key = 'visual:references.video.md'
        shown = pack.playbook(key, show=True)
        self.assertEqual(shown['matches'][0]['note'], pack.PARTIAL)
        checks = shown['verification']
        self.assertEqual(checks['status'], 'not-run')
        self.assertEqual(checks['inspect'], 'python3 -IB benchmarks/check_workflows.py --case visual-28 --case visual-30')
        self.assertTrue((ROOT / checks['guide']).is_file())
        self.assertEqual([(row['case'], row['missed']) for row in checks['cases']],
                         [('visual-28', [3]), ('visual-30', [1, 3])])
        for entry in checks['cases']:
            self.assertIn('difference', entry)
            self.assertNotIn('tests', entry)
        self.assertNotIn('verification', pack.playbook(key))
        # This alias shares the same section but has no incomplete scenarios.
        self.assertNotIn('verification', pack.playbook('visual:generate-video', show=True))
        with patch.object(pack, 'policy', return_value=(set(), set(), {'visual'}, set())):
            self.assertEqual(pack.playbook(key, show=True), {'status': 'disabled', 'matches': []})

    def test_execution_flag_cannot_be_abbreviated(self):
        for option in ('--r', '--ru'):
            with self.subTest(option=option):
                result = subprocess.run([sys.executable, '-IB', SCRIPT, '--case', 'visual-18', option],
                                        text=True, capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 2)
                self.assertIn('unrecognized arguments', result.stderr)
                self.assertEqual(result.stdout, '')

    def test_real_commands_are_discoverable_on_their_normal_routes(self):
        def actions(key):
            return pack.playbook(key, show=True)['apply']['alternatives']
        deck = actions('visual:generate-slides')
        self.assertIn('deck --storyboard', deck['slides'])
        self.assertIn('--slides COUNT', deck['slides'])
        self.assertIn('MEGAPACK_TRUST_PAGE=1', deck['inspect'])
        self.assertIn('shots.mjs', deck['inspect'])
        self.assertNotIn('slides', actions('visual:compare'))
        self.assertNotIn('video', actions('visual:compare'))
        video = actions('visual:generate-video')['video']
        for term in ('movie.py', 'USAGE.md', 'per-call trust'):
            self.assertIn(term, video)

    def test_only_the_requested_web_workflow_gets_its_reviewed_checks(self):
        records = pack.decode(pack.read(ROOT, 'benchmarks/workflows.json'))['webmotion']
        checks = pack.checked_index('webmotion', records)
        for key, number, kind, missed in [
            ('accessible-animation', '2', 'equivalent', [2, 4]),
            ('page-transition-animation', '6', 'alternative', [1, 3, 4]),
        ]:
            with self.subTest(key=key):
                result = pack.playbook('webmotion:' + key, show=True)
                self.assertEqual(result['matches'][0]['note'], pack.PARTIAL)
                self.assertEqual(result['verification']['status'], 'not-run')
                case, = result['verification']['cases']
                self.assertEqual((case['case'], case['kind'], case['missed']),
                                 ('webmotion-' + number, kind, missed))
                self.assertEqual(case['difference'], checks[number]['difference'])
                self.assertTrue(any(test.startswith('js:webmotion-boundaries.test.js#webmotion-' + number + ':')
                                    for test in checks[number]['tests']))
        self.assertNotIn('verification', pack.playbook('webmotion:lottie-animation', show=True))

    def test_broken_index_does_not_disable_guide_or_supply_stale_advice(self):
        real = pack.read
        def broken(root, rel, *args):
            if rel == 'benchmarks/acceptance-visual.json':
                return b'{"18":{},"18":{}}'
            return real(root, rel, *args)
        with patch.object(pack, 'read', broken):
            shown = pack.playbook('visual:compare', show=True)
            self.assertEqual(shown['status'], 'matched')
            self.assertEqual(shown['verification'], {'status': 'unavailable'})
            issues = []
            pack.inspect_books({}, lambda level, code, family, message: issues.append((code, family)))
            self.assertIn(('invalid_workflow_checks', 'visual'), issues)

    def test_pinned_family_cannot_disappear_when_all_failures_are_relabelled(self):
        real = pack.read
        def relabelled(root, rel, *args):
            raw = real(root, rel, *args)
            if rel == 'benchmarks/workflows.json':
                records = json.loads(raw)
                for row in records['webmotion']:
                    row[1] = row[1].replace('F', 'P')
                return json.dumps(records).encode()
            return raw
        issues = []
        with patch.object(pack, 'read', relabelled):
            pack.inspect_books({}, lambda level, code, family, message: issues.append((code, family)))
        self.assertIn(('invalid_workflow_checks', 'webmotion'), issues)

    def test_cli_ignores_cached_tests_and_cached_fixture_imports(self):
        import py_compile
        with tempfile.TemporaryDirectory() as folder:
            stub = Path(folder) / 'unused.py'
            stub.write_text("raise RuntimeError('wrong cached module')\n")
            with patch.object(sys, 'pycache_prefix', folder):
                for name in ('test_host_deck', 'test_host_process'):
                    cache = importlib.util.cache_from_source(str(ROOT / 'runtime' / (name + '.py')))
                    self.assertTrue(Path(cache).is_relative_to(folder))
                    py_compile.compile(str(stub), cfile=cache, doraise=True,
                                       invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
            proc = subprocess.run([sys.executable, '-IB', '-X', f'pycache_prefix={folder}', SCRIPT,
                                   '--case', 'visual-2', '--run'], capture_output=True, timeout=60)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)['local'], 'passed')

    def test_crlf_does_not_change_reviewed_test_identity(self):
        real = pack.read
        def converted(root, rel, *args):
            data = real(root, rel, *args)
            if rel.endswith(('.py', '.js')):
                return data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
            return data
        with patch.object(pack, 'read', converted):
            pack.verify_probe_sources()

    def test_mapped_test_code_and_indirect_fixtures_are_checked_before_execution(self):
        runner = load('check_workflows', SCRIPT)
        real = pack.read
        paths = pack.probe_files()
        self.assertEqual(len(paths), 9)
        self.assertIn('runtime/test_host_deck.py', paths)
        self.assertIn('runtime/test_host_process.py', paths)  # Also imported by the deck fixture.
        self.assertIn('tests/webmotion-boundaries.test.js', paths)
        for name in sorted(paths):
            def changed(root, rel, *args):
                if rel == name:
                    return b'# substituted test\n'
                return real(root, rel, *args)
            with self.subTest(name=name), patch.object(pack, 'read', changed):
                issues = []
                pack.inspect_tool_files({}, lambda level, code, path, message: issues.append(code))
                self.assertIn('changed_workflow_tests', issues)
            def absent(root, rel, *args):
                if rel == name:
                    raise FileNotFoundError(name)
                return real(root, rel, *args)
            with self.subTest(missing=name), patch.object(runner.pack, 'read', absent):
                with self.assertRaises(FileNotFoundError):
                    runner.pack.verify_probe_sources()

    def test_aliased_or_inherited_method_cannot_stand_in_for_a_check(self):
        runner = load('check_workflows', SCRIPT)
        import test_visual_evidence as mod
        name = 'test_brief_only_recap_has_no_measured_activity'
        probe = 'test_visual_evidence.VisualEvidence.' + name
        other = mod.VisualEvidence.test_retention_revision_needs_a_replacement_and_keeps_parent_unanswered
        with patch.object(mod.VisualEvidence, name, other):
            self.assertFalse(runner.execute(probe))
        class Inherited(mod.VisualEvidence):
            pass
        Inherited.__module__ = mod.__name__
        with patch.object(mod, 'VisualEvidence', Inherited):
            self.assertFalse(runner.execute(probe))

    def test_diagnostics_distinguish_skips_without_exposing_fixture_text(self):
        runner = load('check_workflows', SCRIPT)
        class Missing(unittest.TestCase):
            def test_missing(self):
                self.skipTest('requires Playwright and Chrome PRIVATE_TEXT')
            def test_voice(self):
                self.skipTest('offline Samantha voice unavailable PRIVATE_TEXT')
            def test_failed(self):
                self.fail('PRIVATE_TEXT')
        for name, expected in [('test_missing', 'browser-required'), ('test_voice', 'voice-required'),
                               ('test_failed', 'assertion-failed')]:
            reasons = []
            self.assertFalse(runner.python_check(Missing(name), reasons))
            self.assertEqual(reasons, [expected])
        with tempfile.TemporaryDirectory() as folder:
            fixture = Path(folder) / 'missing.test.js'
            fixture.write_text("require('node:test')('missing', {skip:'requires Playwright PRIVATE_TEXT'}, () => {});")
            reasons = []
            self.assertFalse(runner.node_checks(fixture, ['missing'], reasons))
            self.assertEqual(reasons, ['browser-required'])

    def test_missing_runner_is_diagnosed_without_starting_it(self):
        names = {'benchmarks/check_workflows.py', 'benchmarks/workflow-node.cjs',
                 'runtime/test_visual_delivery.py', 'tests/webmotion-boundaries.test.js'}
        real = pack.read
        def missing(root, rel, *args):
            if rel in names:
                raise FileNotFoundError(rel)
            return real(root, rel, *args)
        issues = set()
        with patch.object(pack, 'read', missing), patch.object(subprocess, 'run', side_effect=AssertionError):
            pack.inspect_tool_files({}, lambda level, code, name, message: issues.add(name))
        self.assertEqual(issues, names)

    def test_all_misses_link_to_current_inputs_and_nonempty_probes(self):
        records = pack.decode(pack.read(ROOT, 'benchmarks/workflows.json'))
        expected = {f'{family}-{i}' for family, results in records.items()
                    for i, (_, mask, _) in enumerate(results) if 'F' in mask}
        result = subprocess.run([sys.executable, '-IB', SCRIPT], capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr[:500])
        report = json.loads(result.stdout)
        self.assertEqual(set(report['cases']), expected)
        self.assertEqual(len(expected), 12)
        self.assertEqual(len(report['checks']), 34)
        self.assertEqual({row['kind'] for row in report['cases'].values()}, {'equivalent', 'alternative'})
        self.assertEqual(report['local'], 'not-run')
        for row in report['cases'].values():
            self.assertTrue(row['tests'])
            self.assertEqual(row['local'], 'not-run')
            self.assertIn(row['kind'], {'alternative', 'equivalent', 'gap', 'host-required'})
        invalid = subprocess.run([sys.executable, '-IB', SCRIPT, '--case', '../x', '--run'],
                                 capture_output=True, timeout=30)
        self.assertNotEqual(invalid.returncode, 0)

    def test_wrong_fingerprint_and_unsafe_or_duplicate_test_names_refused(self):
        records = pack.decode(pack.read(ROOT, 'benchmarks/workflows.json'))['visual']
        entries = pack.decode(pack.read(ROOT, 'benchmarks/acceptance-visual.json'))
        for change in ({'trial': '0'*64}, {'tests': []}, {'tests': ['js:../oops.test.js#demo']},
                       {'tests': ['os.system']}, {'tests': ['test_a.A.test_m']*2},
                       {'kind': 'passed'}, {'tests': [True]}, {'difference': ''}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                pack.validate_acceptance(records, {**entries, '2': {**entries['2'], **change}})
        with self.assertRaises(ValueError):
            pack.validate_acceptance(records, {k: v for k, v in entries.items() if k != '2'})

    def test_unfiltered_inventory_rejects_a_removed_family_before_any_execution(self):
        runner = load('check_workflows', SCRIPT)
        real = runner.pack.read
        def missing(root, rel, *args):
            data = real(root, rel, *args)
            if rel == 'benchmarks/workflows.json':
                groups = json.loads(data)
                del groups['webmotion']
                return json.dumps(groups).encode()
            return data
        with patch.object(runner.pack, 'read', missing), self.assertRaisesRegex(ValueError, 'population'):
            runner.inventory(None)

    def test_replacing_a_check_or_promoting_a_handoff_requires_review(self):
        data = {'0': {'trial': 'c'*64, 'kind': 'host-required', 'outcome': 'one', 'difference': 'two',
                      'tests': ['test_one.Foo.test_first', 'test_two.Bar.test_second']}}
        records = [['example', 'PF', 'c'*64]]
        with patch.dict(pack.ACCEPTANCE_PINS, example=pack.acceptance_hash(records, data)):
            with patch.object(pack, 'read', return_value=json.dumps(data).encode()):
                self.assertEqual(pack.checked_index('example', records), data)
            for change in ({'tests': ['test_one.Foo.test_first']}, {'tests': ['test_other.Baz.test_good']},
                           {'kind': 'equivalent'}, {'difference': 'no limitations'}):
                altered = json.dumps({'0': {**data['0'], **change}}).encode()
                with self.subTest(change=change), patch.object(pack, 'read', return_value=altered):
                    with self.assertRaisesRegex(ValueError, 'unreviewed'):
                        pack.checked_index('example', records)

    def test_js_names_require_exactly_one_executed_success(self):
        runner = load('check_workflows', SCRIPT)
        with tempfile.TemporaryDirectory() as folder:
            demo = Path(folder) / 'fixture.test.js'
            demo.write_text("const test = require('node:test');\n"
                            "test('one (a+b)', () => {});\n"
                            "test('one aaab', () => {throw Error()});\n"
                            "test.skip('skip', () => {});test.todo('todo');\n"
                            "test('same',()=>{});test('same',()=>{});\n")
            self.assertTrue(runner.node_checks(demo, ['one (a+b)']))
            for name in ['absent', 'one aaab', 'skip', 'todo', 'same']:
                with self.subTest(name=name):
                    self.assertFalse(runner.node_checks(demo, [name]))

    def test_node_success_needs_exact_positive_evidence(self):
        runner = load('check_workflows', SCRIPT)
        for output in (b'', b'not JSON', b'[]', b'["unrelated"]', b'["a","a"]', b'["a","b"]'):
            with self.subTest(output=output), patch.object(subprocess, 'run',
                    return_value=subprocess.CompletedProcess([], 0, stdout=output)):
                self.assertFalse(runner.node_checks('fixture.test.js', ['a']))

    def test_empty_node_suite_is_not_evidence(self):
        import tempfile
        from pathlib import Path
        runner = load('check_workflows', SCRIPT)
        with tempfile.TemporaryDirectory() as folder:
            fixture = Path(folder) / 'empty.test.js'
            fixture.write_text("require('node:test').describe('empty', () => {});")
            self.assertFalse(runner.node_checks(fixture, ['empty']))

    def test_wrapped_test_bodies_must_finish_and_return_none(self):
        runner = load('check_workflows', SCRIPT)
        def forward(fn):
            return lambda self: fn(self)
        class Wrapped(unittest.TestCase):
            @forward
            async def test_awaitable(self):
                self.fail('not awaited')
            @forward
            def test_generator(self):
                yield self.fail('not iterated')
            def test_return(self):
                return False
        for name in ('test_awaitable', 'test_generator', 'test_return'):
            with self.subTest(name=name):
                self.assertFalse(runner.python_check(Wrapped(name)))

    def test_python_unawaited_body_is_not_a_pass(self):
        runner = load('check_workflows', SCRIPT)
        class Invalid(unittest.TestCase):
            async def test_not_run(self):
                self.fail('must not be silently ignored')
        with patch.object(unittest.TestSuite, 'run', side_effect=AssertionError('reject before running')):
            self.assertFalse(runner.python_check(Invalid('test_not_run')))

    def test_python_skip_expected_failure_and_partial_subtest_are_not_evidence(self):
        runner = load('check_workflows', SCRIPT)
        class Fixture(unittest.TestCase):
            def test_good(self):
                self.assertEqual(1 + 1, 2)

            @unittest.expectedFailure
            def test_xfail(self):
                self.fail()

            def test_some(self):
                with self.subTest(view='portrait'):
                    self.skipTest('unavailable')

            def test_missing(self):
                self.skipTest('unavailable')
        for name in ['test_good', 'test_xfail', 'test_some', 'test_missing']:
            self.assertEqual(runner.python_check(Fixture(name)), name == 'test_good')

    def test_local_checks_do_not_erase_a_host_requirement(self):
        runner = load('check_workflows', SCRIPT)
        # No retained case requires a host verdict. Exercise that classification
        # on a synthetic row using the real video probes, including a shared check.
        records = pack.decode(pack.read(ROOT, 'benchmarks/workflows.json'))['visual']
        entries = pack.checked_index('visual', records)
        rows = {'example-0': dict(entries['18'], kind='host-required'), 'visual-28': entries['28']}
        shared, = set(entries['28']['tests']) & set(entries['18']['tests'])
        results = {test: True for row in rows.values() for test in row['tests']}
        bad = runner.describe(rows, {**results, shared: False})
        self.assertEqual(bad['local'], 'failed')
        self.assertEqual([row['local'] for row in bad['cases'].values()], ['failed', 'failed'])
        good = runner.describe(rows, results)
        self.assertEqual(good['local'], 'passed')
        self.assertEqual(good['cases']['example-0']['kind'], 'host-required')
        self.assertEqual(good['checks'], {test: 'passed' for test in results})
        self.assertEqual(good['cases']['visual-28']['kind'], 'alternative')
