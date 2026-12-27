"""Local 100x forms must be discoverable on an authorized playbook read."""
import unittest
from unittest.mock import patch

import pack


class BuildRoutes(unittest.TestCase):
    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_shots_and_bakeoff_are_reachable_only_on_authorized_reads(self, _):
        for alias, command in [('hundredx:100x-ref-shots', 'shots'), ('hundredx:100x-bakeoff', 'eval')]:
            with self.subTest(alias=alias):
                self.assertNotIn('apply', pack.playbook(alias))
                result = pack.playbook(alias, show=True)
                self.assertIn(command, result['apply']['alternatives'])
                self.assertIn('toolkit/hundredx/bakeoff.py', result['local_tools']['scripts'])
                with patch.object(pack, 'policy', return_value=(set(), set(), {'hundredx'}, set())):
                    blocked = pack.playbook(alias, show=True)
                    self.assertNotIn('apply', blocked)
                    self.assertNotIn('local_tools', blocked)

    def test_quoted_compatibility_commands_and_native_equivalents(self):
        commands = 'init status report recover stage finish log proof verify shots triage review-call night clock watchdog prompt config handoff eval'
        for command in commands.split():
            with self.subTest(command=command):
                advice = pack.build_actions(f'python3 -IB "$HX/100x.py" {command}')['alternatives']
                self.assertIn({'stage': 'run', 'report': 'status'}.get(command, command), advice)
        for example, expected in [('"$HX/check.py" paired', 'eval'), ('"$HX/check.py" review', 'triage'),
                                  ('"$HX/control.py" review', 'review-call'), ("'toolkit/hundredx/100x.py' shots", 'shots'),
                                  ('"$HX/run.py" review-end', 'review-job'), ('"$HX/check.py" prompt', 'prompt'),
                                  ('100x.py config', 'config'), ('100x verify', 'verify')]:
            with self.subTest(example=example):
                self.assertIn(expected, pack.build_actions(example)['alternatives'])
        for not_command in ('100x-ref-config private', 'custom100x.py shots', '100x.py.bak config', '100x.py eval2'):
            self.assertFalse(pack.build_actions(not_command)['alternatives'])

    def test_local_advice_preserves_host_and_export_boundaries(self):
        commands = '\n'.join(f'python3 -IB "$HX/100x.py" {name}' for name in ['config', 'prompt', 'eval'])
        advice = pack.build_actions(commands)['alternatives']
        for name, snippets in {
            'eval': ('eval bakeoff init', '--first 3 --pin', 'request', 'submit', 'ballots', 'check.py paired', 'host'),
            'config': ('control.py config preset full --keep-mine', 'control.py config role', '--reviewed', 'stdin', 'No global writes'),
            'prompt': ('blocks export', 'check.py prompt --quote-only --reviewed --with-brief', 'JSON'),
        }.items():
            for snippet in snippets:
                with self.subTest(advice=name, snippet=snippet):
                    self.assertIn(snippet, advice[name])


if __name__ == '__main__':
    unittest.main()
