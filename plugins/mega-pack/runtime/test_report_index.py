"""Check the public failure index against the trial files, not the other way round."""
import json
import re
import unittest

import pack


BENCH = pack.BASE / 'benchmarks'


def failures():
    result = {}
    for prefix, filename in [('', 'workflows.json'), ('s-', 'direct-results.json')]:
        groups = json.loads((BENCH / filename).read_text(encoding='utf-8'))
        for family, records in groups.items():
            for index, (_, mask, _) in enumerate(records):
                if 'F' in mask:
                    result[family, prefix + str(index)] = tuple(i for i, mark in enumerate(mask, 1) if mark == 'F')
    return result


def published(text):
    heading = '## Current incomplete answers · '
    _, body = text.split(heading)
    rows = body.split('\n## ', 1)[0].splitlines()
    result = {}
    for line in rows:
        if not line.startswith('| ['):
            continue
        name, column = line.strip('|').split('|')
        family, folder = re.fullmatch(r'\[([a-z0-9]+)\]\(\.\./collections/([a-z0-9-]+)/cases.json\)', name.strip()).groups()
        if pack.BOOKS[family] != folder:
            raise ValueError('wrong linked collection')
        if column.strip() == 'None':
            continue
        for cell in column.strip().split(' · '):
            index, assertions = re.fullmatch(r'`((?:s-)?\d+) → (\d+(?:,\d+)*)`', cell).groups()
            if (family, index) in result:
                raise ValueError('duplicate case')
            result[family, index] = tuple(map(int, assertions.split(',')))
    return result


class ReportIndex(unittest.TestCase):
    def test_all_incomplete_answers_link_to_the_exact_missed_assertions(self):
        text = (BENCH / 'README.md').read_text(encoding='utf-8')
        self.assertEqual(published(text), failures())
        for family in ('craft', 'webmotion', 'hundredx', 'visual'):
            name = family + '-boundaries.md'
            self.assertIn(f']({name})', text)
            self.assertTrue((BENCH / name).is_file())

    def test_supplement_and_original_have_distinct_indices(self):
        row = '| [craft](../collections/craft/cases.json) | `0 → 2` · `s-0 → 1,3` |'
        text = '## Current incomplete answers · example\n' + row + '\n## Old results\n' + row
        self.assertEqual(published(text), {('craft', '0'): (2,), ('craft', 's-0'): (1, 3)})
        with self.assertRaisesRegex(ValueError, 'duplicate case'):
            published(text.replace('s-0', '0'))
        with self.assertRaisesRegex(ValueError, 'wrong linked collection'):
            published(text.replace('/craft/', '/visual/'))
