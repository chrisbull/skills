"""Offline catalog and suggestion regressions. No host inventory, hook, CLI or API calls."""
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

PACK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACK / 'skill-suggest/scripts'))
import inventory as inv
import suggest as sg
import tune

PROMPT = 'review the monochrome editorial palette'


def candidate(row):
    return dict(row, summary='fixture', w=dict.fromkeys(sg.query_tokens(PROMPT), 40))


class Suggestions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plugins = {'mega-pack@fixture': str(PACK)}
        self.enabled = {'mega-pack@fixture': True}
        for mock in (patch.object(inv, 'install_paths', return_value=self.plugins),
                     patch.object(inv, 'load_json', return_value={'enabledPlugins': self.enabled}),
                     patch.dict(os.environ, {'HOME': tmp.name, 'TMPDIR': tmp.name}, clear=True)):
            mock.start()
            self.addCleanup(mock.stop)

    def put(self, rel, flags=''):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'---\nname: sample\n{flags}\n---\nfixture\n')
        return path

    def test_pack_inventory_and_legacy_locked_catalog(self):
        rows = {e['id']: e for e in inv.other_plugin_items()}
        for slug in ('keep-warm', 'minimalist-skill', 'crawl4ai-setup', 'skill-catalog-build', 'skill-catalog-tune'):
            key = f'mega-pack:{slug}'
            fresh = rows[key]
            stale = dict(id=key, source='plugin:mega-pack', name=slug, locked=True, visible=True,
                         invoke_type='skill', invoke=key, slash='/' + key, file='plugins.toml')
            with self.subTest(key=key):
                self.assertEqual((fresh['visible'], fresh['invoke_type'], fresh['slash']), (False, 'slash', '/' + key))
            for item in (fresh, stale):
                with self.subTest(key=key, mode=item['invoke_type']):
                    for decision in ('single', 'choice'):
                        text = sg.render(decision, [(1, 1, candidate(item), [])])
                        self.assertIn(f'tell the user to run `/{key}`', text)
                        self.assertNotRegex(text, r'Skill tool|Read |use it:|Use it only')
        self.assertIn('`mega-pack:pixel-audit` skill with the Skill tool', sg.how_to(rows['mega-pack:pixel-audit']))

    def test_omc_manual_commands_and_hidden_or_disabled_plugins(self):
        key = 'oh-my-claudecode@omc'
        self.plugins[key] = str(self.root)
        manual = 'disable-model-invocation: true'
        self.put('skills/opt-in/SKILL.md', manual)
        self.put('commands/plain.md', 'disable-model-invocation: "true" # user only')
        self.put('skills/never/SKILL.md', manual + '\nuser-invocable: false')
        self.put('skills/model/SKILL.md', 'user-invocable: false')
        self.enabled[key] = False
        self.assertEqual(inv.omc_items(), [])
        self.enabled[key] = True
        rows = {row['id']: row for row in inv.omc_items()}
        self.assertNotIn('omc:never', rows)
        self.assertIn('Skill tool', sg.how_to(rows['omc:model']))
        for name in ('opt-in', 'plain'):
            self.assertEqual(sg.how_to(rows['omc:' + name]), f'tell the user to run `/oh-my-claudecode:{name}`')

    def test_skillshare_and_legacy_read_entries_never_bypass_visibility(self):
        source = self.root / 'source'
        links = self.root / 'links'
        links.mkdir()
        items = []
        for name in ('manual', 'unlinked', 'disabled', 'ordinary'):
            self.put(f'source/{name}/SKILL.md', '' if name == 'ordinary' else 'disable-model-invocation: true')
            if name != 'unlinked':
                (links / name).symlink_to(source / name)
            items.append(dict(name=name, relPath=name, disabled=name == 'disabled'))
        with patch.object(inv, 'CLAUDE_SKILLS', str(links)), patch.object(inv, 'SKILLSHARE_SRC', str(source)), \
                patch.object(inv.subprocess, 'run') as command:
            command.return_value.stdout = json.dumps(items)
            rows = {e['id']: e for e in inv.skillshare_items()}
        self.assertEqual(set(rows), {'manual', 'ordinary'})
        self.assertEqual(sg.how_to(rows['manual']), 'tell the user to run `/manual`')
        self.assertIn('Skill tool', sg.how_to(rows['ordinary']))
        for mode in ('skill', 'read'):
            stale = candidate(dict(id='hidden', name='hidden', visible=False, invoke_type=mode, invoke='hidden/SKILL.md'))
            self.assertFalse(sg.rank({'entries': [stale]}, PROMPT))
            self.assertNotRegex(sg.how_to(stale), 'Skill tool|Read |SKILL.md')

    def test_conflicting_installs_cannot_share_a_command(self):
        for tag, flag in [('first', 'false'), ('second', 'true')]:
            key = f'other@{tag}'
            self.plugins[key] = str(self.root / tag)
            self.enabled[key] = True
            self.put(f'{tag}/skills/colliding/SKILL.md', f'disable-model-invocation: {flag}')
        with patch.object(inv, 'skillshare_items', return_value=[]), patch.object(sys, 'stderr', io.StringIO()):
            self.assertNotIn('other:colliding', {e['id'] for e in inv.inventory()})

    def test_refresh_one_plugin_preserves_unrelated_unlocked_entries(self):
        import generate as gen

        def entry(name):
            key = f'{name}:item'
            return dict(id=key, name='item', source=f'plugin:{name}', invoke=key, invoke_type='skill',
                        slash='/' + key, visible=True, examples=[PROMPT], triggers=[PROMPT],
                        summary='fixture', tags=['fixture'], source_hash='same')

        current, other = entry('selected'), entry('other')
        removed = dict(current, id='selected:gone')
        locked = dict(current, id='selected:locked', locked=True)
        catalog = self.root / 'plugins.toml'
        catalog.write_text('\n'.join(map(gen.entry_toml, [other, current, removed, locked])))
        before = catalog.read_bytes()
        items = [dict(current, model_invocable=True), dict(other, model_invocable=True)]
        with (patch.object(gen, 'CATALOG_DIR', str(self.root)), patch.object(gen, 'inventory', return_value=items),
              patch.object(gen, 'run_batch', side_effect=AssertionError('unexpected provider')),
              patch.object(sys, 'stderr', io.StringIO()), patch.object(sys, 'stdout', io.StringIO()) as out,
              patch.object(sys, 'argv', ['generate.py', '--only', 'plugin:selected', '--dry-run'])):
            self.assertEqual(gen.main(), 0)
            self.assertEqual(catalog.read_bytes(), before)
            self.assertIn('drop     selected:gone', out.getvalue())
            self.assertNotIn('other:item', out.getvalue())
            sys.argv.pop()
            self.assertEqual(gen.main(), 0)
        result = gen.load_catalog_file(catalog)
        self.assertEqual(set(result), {'selected:item', 'selected:locked', 'other:item'})
        self.assertEqual(result['other:item'][1], gen.entry_toml(other))
        self.assertTrue(result['selected:item'][0]['model_invocable'])

    def test_unavailable_duplicate_reserves_its_invocation_in_either_install_order(self):
        blocked = 'disable-model-invocation: true\nuser-invocable: false'
        for namespace, market, prefix in [('other', '', 'other'), ('oh-my-claudecode', 'omc-', 'omc')]:
            for unavailable in ('first', 'second'):
                with self.subTest(namespace=namespace, unavailable=unavailable):
                    for tag in ('first', 'second'):
                        key = f'{namespace}@{market}{tag}'
                        self.plugins[key] = str(self.root / tag)
                        self.enabled[key] = True
                        self.put(f'{tag}/skills/shared/SKILL.md', blocked if tag == unavailable else '')
                    self.put('first/skills/unique/SKILL.md')
                    with patch.object(inv, 'skillshare_items', return_value=[]), patch.object(sys, 'stderr', io.StringIO()):
                        keys = {e['id'] for e in inv.inventory()}
                    self.assertNotIn(f'{prefix}:shared', keys)
                    self.assertIn(f'{prefix}:unique', keys)

    def test_secondary_scope_and_marketplace_alias_only_reserve_names(self):
        blocked = 'disable-model-invocation: true\nuser-invocable: false'
        self.put('primary/skills/shared/SKILL.md')
        self.put('secondary/skills/shared/SKILL.md', blocked)
        self.put('secondary/skills/secondary-only/SKILL.md')
        scopes = [str(self.root / folder) for folder in ('primary', 'secondary')]
        self.plugins.update({'other@fixture': scopes, 'oh-my-claudecode@omc': scopes[0],
                             'oh-my-claudecode@alternate': scopes[1]})
        self.enabled.update(dict.fromkeys(self.plugins, True))
        self.assertFalse(any(e['source'] == 'plugin:other' for e in inv.other_plugin_items()))
        self.assertEqual(inv.omc_items(), [])
        self.enabled['oh-my-claudecode@alternate'] = False
        self.assertEqual([e['id'] for e in inv.omc_items()], ['omc:shared'])

    def test_plugin_root_is_literal_for_skills_and_commands(self):
        root = self.root / 'release[1]'
        for rel in ('skills/sample/SKILL.md', 'commands/check.md'):
            self.put('release[1]/' + rel, 'disable-model-invocation: true')
            self.put('release1/' + rel)
        rows = inv.plugin_items(root, 'omc', 'omc', 'oh-my-claudecode')
        self.assertEqual({r['id'] for r in rows}, {'omc:sample', 'omc:check'})
        for row in rows:
            self.assertTrue(Path(row['file']).is_relative_to(root))
            self.assertEqual(row['invoke_type'], 'slash')

    def test_command_cannot_reuse_a_skill_invocation_with_conflicting_policy(self):
        key = 'oh-my-claudecode@omc'
        self.plugins[key] = str(self.root)
        self.enabled[key] = True
        self.put('skills/shared/SKILL.md')
        self.put('commands/shared.md', 'disable-model-invocation: true\nuser-invocable: false')
        self.assertNotIn('omc:shared', {e['id'] for e in inv.omc_items()})

    @unittest.skipUnless(sys.version_info >= (3, 11), 'the TOML catalog requires Python 3.11')
    def test_old_external_skill_records_need_a_policy_refresh(self):
        # A pre-fix catalog has no evidence about model invocation. The hook
        # must not scan the user's installations or trust these cached flags.
        import generate
        self.put('skills/helper/SKILL.md')
        key = 'other@fixture'
        self.plugins[key] = str(self.root)
        self.enabled[key] = True
        row = next(e for e in inv.other_plugin_items() if e['id'] == 'other:helper')
        cached = dict(id=row['id'], name='helper', source=row['source'], visible=True, invoke_type='skill',
                      invoke=row['id'], slash='/' + row['id'], summary='fixture', triggers=[PROMPT])
        cat = self.root / 'catalog'
        cat.mkdir()
        def compiled(entry):
            (cat / 'plugins.toml').write_text(generate.entry_toml(entry))
            return sg.bi.compile_index(str(self.root))['entries'][0]
        self.assertNotIn('Skill tool', sg.how_to(compiled(cached)))
        cached.update({k: row[k] for k in generate.MECHANICAL})
        self.assertIn('`other:helper` skill with the Skill tool', sg.how_to(compiled(cached)))

    def test_log_and_default_report_omit_prompt_and_working_directory(self):
        prompt_marker, cwd_marker = 'PRIVATE_PROMPT_SENTINEL', 'PRIVATE_DIRECTORY_SENTINEL'
        event = dict(prompt=f'{prompt_marker} {PROMPT}', cwd=str(self.root / cwd_marker))
        rows = [candidate(dict(id=name, name=name, invoke_type='skill', invoke=name, visible=True))
                for name in ('first', 'second')]
        with patch.dict(os.environ, {'SKILL_CATALOG_DIR': str(self.root)}), \
                patch.object(sg, 'load_index', return_value=dict(entries=rows, n=2)):
            with patch.object(sys, 'stdin', io.StringIO(json.dumps(event))), patch.object(sys, 'stdout', io.StringIO()):
                sg.main()
            raw = (self.root / 'log.jsonl').read_bytes()
            fresh = json.loads(raw)
            self.assertEqual(fresh['decision'], 'choice')
            self.assertEqual([c['id'] for c in fresh['candidates']], ['first', 'second'])
            legacy = self.root / 'log.jsonl.1'
            old = json.dumps(dict(fresh, **event)).encode()
            legacy.write_bytes(old)
            with patch.object(sys, 'stdout', io.StringIO()) as out:
                self.assertEqual(tune.main([]), 0)
            report = out.getvalue()
            self.assertEqual(legacy.read_bytes(), old)
            for marker in (prompt_marker, cwd_marker):
                with self.subTest(marker=marker, output='new log'):
                    self.assertNotIn(marker.encode(), raw)
                with self.subTest(marker=marker, output='legacy report'):
                    self.assertNotIn(marker, report)
            self.assertEqual(set(fresh), {'ts', 'decision', 'candidates'})
            self.assertIn('choice=2', report)
            self.assertRegex(report, fresh['ts'][:10] + r'.*first.*second')

    def test_choice_disambiguates_names_and_provider_requires_explicit_tuning(self):
        key = 'other@fixture'
        self.plugins[key] = str(self.root)
        self.put('skills/minimalist-skill/SKILL.md').write_text('---\nname: minimalist-skill\n---\n')
        self.enabled[key] = False
        self.assertFalse(any(e['source'] == 'plugin:other' for e in inv.other_plugin_items()))
        self.enabled[key] = True
        entries = [candidate(e) for e in inv.other_plugin_items() if e['name'] == 'minimalist-skill']
        index = dict(entries=entries, n=2)
        event = json.dumps({'prompt': PROMPT, 'cwd': str(self.root)})
        with patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'synthetic'}), \
                patch.object(sg, 'haiku_filter', return_value=None) as provider, \
                patch.object(sg, 'load_index', return_value=index), patch.object(sg, 'log_decision'), \
                patch.object(sys, 'stdin', io.StringIO(event)), patch.object(sys, 'stdout', io.StringIO()) as out:
            sg.main()
            message = json.loads(out.getvalue())
            text = message['hookSpecificOutput']['additionalContext']
            self.assertIn('`/mega-pack:minimalist-skill`', text)
            self.assertIn('`other:minimalist-skill` skill with the Skill tool', text)
            self.assertIn('other:minimalist-skill', message['systemMessage'])
            self.assertIn('mega-pack:minimalist-skill', message['systemMessage'])
            sg.evaluate(index, PROMPT)
            tune.main(['--test', PROMPT])
            provider.assert_not_called()
            tune.main(['--test', PROMPT, '--haiku'])
            provider.assert_called_once()


if __name__ == '__main__':
    unittest.main()
