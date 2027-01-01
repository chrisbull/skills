"""A matched name or a passing prompt alone does not cover a whole original."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import pack


ROOT = Path(__file__).resolve().parents[1]


def data(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


@patch.object(pack, 'policy', side_effect=lambda include_books=False:
              tuple(set() for _ in range(4 if include_books else 2)))
class MethodDelivery(unittest.TestCase):
    def test_paired_inputs_cover_every_method_and_the_six_support_holds(self, _):
        inventory = data('collections/methods/map.json')
        held = {key for key, row in inventory.items() if row['retain']}
        self.assertFalse(held, f'Reopen the package decision for: {sorted(held)}')
        audit = data('benchmarks/method-comparison.json')
        # Pin the judged record separately, including misses in the reference arm.
        self.assertEqual(hashlib.sha256(json.dumps(audit, sort_keys=True).encode()).hexdigest(),
                         '474b25f86e0921c3446aaceb932359112916db1c6e64b88c64eb2bffae1cc4f5')
        self.assertEqual(audit['commit'], '522986dabe61efd8bee711a6ffe30df679cf6195')
        self.assertEqual(audit['tree'], 'b8e2f53fa53e93aa5e7c6372770a9ad97ec6cf33')
        cases = data('collections/methods/cases.json')
        self.assertCountEqual([case['source'] for case in cases], inventory.keys())
        self.assertCountEqual([case['source'] for case in audit['additional']], [
            'brainstorming', 'diagnosing-superpowers', 'executing-plans',
            'subagent-driven-development', 'systematic-debugging', 'writing-skills'])
        trials = cases + audit['additional']
        self.assertEqual(len(audit['pairs']), len(trials))
        self.assertEqual(sum(len(case['assertions']) for case in trials), 49)
        for case, pair in zip(trials, audit['pairs']):
            with self.subTest(case=case['source']):
                body = pack.playbook('superpowers:' + case['source'], show=True)['content']
                self.assertEqual(pair['input'], pack.trial_hash(body, case))
                self.assertRegex(pair['reference'], r'^[PF]+$')
                self.assertEqual(len(pair['reference']), len(case['assertions']))
                self.assertEqual(pair['bundled'], 'P' * len(case['assertions']))

    def tool(self, alias, name, args, source, status=0):
        result = pack.playbook(alias, show=True)
        tools = result['local_tools']
        self.assertTrue((ROOT / tools['guide']).is_file())
        path, = [ROOT / path for path in tools['scripts'] if Path(path).name == name]
        proc = subprocess.run([sys.executable, '-IB', str(path), *args], input=source,
                              text=True, capture_output=True, timeout=5)
        self.assertEqual(proc.returncode, status, proc.stderr)
        if status:
            self.assertEqual(proc.stdout, '')
        return proc.stdout

    def test_local_design_choice_is_explicit_and_matches_the_current_round(self, _):
        guide = pack.playbook('superpowers:brainstorming', show=True)
        self.assertIn('visual:kit', guide['content'])
        page = ('<!doctype html><html><head><title>Layout choice</title></head>'
                '<body><main><h1>Compare layouts</h1><ve-ask id="layout2" q="Which layout?">'
                '<ve-opt value="a">Summary first</ve-opt><ve-opt value="b">Items first</ve-opt>'
                '</ve-ask></main></body></html>')

        def render(*args, status=0):
            return self.tool('visual:kit', 'render.py', args, page, status)

        html = render('-')
        self.assertEqual(html.count('type="radio"'), 2)
        self.assertNotRegex(html, r'<script|<form|\bchecked\b')
        self.assertEqual(json.loads(render('reply')), {'layout2': None})
        self.assertEqual(json.loads(render('reply', 'layout2=b')), {'layout2': 'b'})
        render('reply', 'layout1=a', status=1)
        render('reply', 'layout2=b', 'layout2=a', status=1)

    def test_task_and_review_use_one_card_and_reject_missing_proof(self, _):
        task = '### Task 2: Read changes\n#### Task 2a: Check older payloads\nUse a fixture.\n'
        plan = '## Scope\nRead-only.\n' + task + '### Task 20: Other\nDo not include.\n'
        inline = 'superpowers:executing-plans'
        handoff = 'superpowers:subagent-driven-development'
        self.assertEqual(self.tool(handoff, 'task_brief.py', ['2'], plan), task)
        base, head = 'a' * 40, 'b' * 40
        start = self.tool(inline, 'plan_ledger.py', ['start', '2', base], plan)
        self.assertEqual(json.loads(start)['card_sha256'], hashlib.sha256(task.encode()).hexdigest())
        finish = ['finish', head, 'unit']
        for result in (['0', '0'], ['1', '3']):
            self.tool(inline, 'plan_ledger.py', finish + result, start, 2)
        entry = self.tool(inline, 'plan_ledger.py', finish + ['0', '3'], start)
        review = json.loads(self.tool(handoff, 'plan_ledger.py', ['review'], entry))
        self.assertEqual(review['ranges'][0]['revisions'], base + '..' + head)
        self.assertIs(review['results_verified'], False)
        self.assertIs(review['revisions_verified'], False)
        self.tool(handoff, 'plan_ledger.py', ['review'], entry + entry, 2)
