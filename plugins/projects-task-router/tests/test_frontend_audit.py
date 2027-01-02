"""Exercise the registered hook commands in a disposable user environment."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOOKS = json.loads((ROOT / 'hooks/hooks.json').read_text())['hooks']
SKILL = 'megapack:pixel-audit'


class FrontendAudit(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.home = Path(sandbox.name)
        self.tmp = self.home / 'tmp'
        self.tmp.mkdir()
        self.skill = self.home / '.claude/skills' / SKILL / 'SKILL.md'
        self.skill.parent.mkdir(parents=True)
        self.skill.touch()

    def fire(self, tool='', data=None, *, event='PostToolUse', session='test-session',
             agent=None, active=False, response=None, project='', cwd=''):
        payload = dict(session_id=session, hook_event_name=event, tool_name=tool, cwd=cwd,
                       tool_input=data or {}, tool_response=response, stop_hook_active=active)
        if agent:
            payload['agent_id'] = agent
        outputs = []
        for group in HOOKS[event]:
            if not re.search(group.get('matcher', ''), tool):
                continue
            for hook in group['hooks']:
                command = hook['command'].replace('${CLAUDE_PLUGIN_ROOT}', str(ROOT))
                result = subprocess.run(shlex.split(command), cwd=self.home, check=True,
                                        env=dict(HOME=str(self.home), TMPDIR=str(self.tmp),
                                                 CLAUDE_PROJECT_DIR=project, PATH=os.environ['PATH']),
                                        input=json.dumps(payload), text=True, capture_output=True, timeout=5)
                self.assertFalse(result.stderr)
                if result.stdout.strip():
                    outputs.append(json.loads(result.stdout))
        self.assertLessEqual(len(outputs), 1)
        return outputs[0] if outputs else {}

    def edit(self, path='pages/private-name.tsx', **kwargs):
        return self.fire('Edit', {'file_path': path, 'new_string': 'private text'}, **kwargs)

    def test_session_start_preserved(self):
        out = self.fire(event='SessionStart')['hookSpecificOutput']
        hint = out['additionalContext']
        self.assertIn('projects-task-router', hint)
        self.assertIn('multi-project', hint)
        self.assertIn('project and topic', hint)
        self.assertIn('projects-task-router:projects-task-router', hint)
        self.assertRegex(hint, r'(?i)dispatch .*before .*repo')
        self.assertIn('explicit delegation', hint.lower())
        self.assertIn('standalone questions', hint.lower())
        self.assertIn('assigned worker', hint.lower())
        self.assertRegex(hint.lower(), r'trivial direct edits[^.]*inline verification')

    def test_frontend_writes(self):
        for name, data in [
            ('Write', {'file_path': 'index.HTML'}), ('Edit', {'file_path': 'src/site.module.css'}),
            ('MultiEdit', {'file_path': 'ui/layout.scss'}), ('Edit', {'file_path': 'Root.jsx'}),
            ('Edit', {'file_path': 'Box.tsx'}), ('Edit', {'file_path': 'src/hooks/useOpen.ts'}),
            ('Edit', {'file_path': 'src/App.js'}), ('Edit', {'file_path': 'app/page.ts'}),
            ('Write', {'file_path': 'frontend/src/state.ts'}), ('Edit', {'file_path': 'src/usePanel.js'}),
            ('Write', {'file_path': 'src/state.ts', 'content': "import { useRef } from 'react'"}),
            ('Edit', {'file_path': 'src/Button.js', 'new_string': 'Cancel'}),
            ('Edit', {'file_path': 'src/card.js', 'new_string': 'className="open"'}),
            ('apply_patch', {'patch_text': "*** Update File: src/copy.js\n@@\n+import React from 'react'"}),
            ('Edit', {'file_path': 'src/h.js', 'new_string': 'return <Panel />'}),
            ('apply_patch', {'input': '*** Begin Patch\n*** Update File: src/Page.tsx\n@@\n+x\n*** End Patch'}),
            ('ApplyPatch', {'patch': '*** Move to: site/theme.css'}),
            ('mcp__editor__apply_patch', {'patch': '--- a/site.css\n+++ b/site.css\n@@'}),
            ('mcp__filesystem__edit_file', {'path': 'site.css'}),
            ('apply_patch', {'changes': {'src/static/admin.html': {'type': 'delete'}}}),
        ]:
            with self.subTest(name=name, data=data):
                out = self.fire(name, data)['hookSpecificOutput']
                self.assertEqual(out['hookEventName'], 'PostToolUse')
                self.assertIn(SKILL, out['additionalContext'])
                self.assertEqual(self.fire(event='Stop')['decision'], 'block')

    def test_relative_to_project(self):
        self.assertFalse(self.edit('/app/repo/scripts/deploy.ts', project='/app/repo', cwd='/app'))
        self.assertFalse(self.edit('/app/repo/scripts/deploy.ts', cwd='/app/repo'))
        self.assertTrue(self.edit('/build/repo/a.css', cwd='/build/repo'))
        self.fire(event='Stop')
        self.assertTrue(self.fire('Bash', {'command': 'touch /build/repo/a.css'}, project='/build/repo'))
        self.fire(event='Stop')
        self.assertTrue(self.fire('apply_patch', {'input': '*** Update File: /build/repo/a.css'}, project='/build/repo'))

    def test_non_react_generic(self):
        generic = 'const id = <T>(x:T) => x'
        self.assertFalse(self.fire('Write', {'file_path': 'src/lib/id.ts', 'content': generic}))
        self.assertFalse(self.edit('src/lib/id.ts', response={'originalFile': generic}))

    def test_constrained_generics_are_not_jsx_in_typescript(self):
        for ext in ('ts', 'cts', 'mts'):
            for bound in ('T extends object', 'T = string', 'T extends Record<string,number>'):
                with self.subTest(ext=ext, bound=bound):
                    self.assertFalse(self.edit(f'src/lib/id.{ext}', response={
                        'originalFile': f'const id = <{bound}>(x:T) => x'}))
                self.fire(event='Stop')
            self.assertTrue(self.edit(f'src/lib/id.{ext}', response={'originalFile': 'const x = useRef(null)'}))
            self.fire(event='Stop')
        self.assertTrue(self.edit('src/lib/id.js', response={'originalFile': 'return <Panel open />'}))
        self.fire(event='Stop')
        self.assertTrue(self.edit('src/lib/id.tsx'))

    def test_preview_only(self):
        for flag in ['dryRun', 'dry_run']:
            self.assertFalse(self.fire('mcp__filesystem__edit_file', {'path': 'x.css', flag: True}))
            self.assertFalse(self.edit(response={flag: True}))
        self.assertFalse(self.fire(event='Stop'))

    def test_active_marker_refreshed(self):
        self.assertTrue(self.edit())
        marker = next(p for p in self.tmp.rglob('*') if p.is_file())
        old = marker.stat().st_mtime - 3600
        os.utime(marker, (old, old))
        self.assertFalse(self.edit())
        self.assertGreater(marker.stat().st_mtime, old + 3500)
        self.assertEqual(self.fire(event='Stop')['decision'], 'block')

    def test_original_file_in_payload_only(self):
        self.assertFalse(self.fire('Write', {'file_path': 'src/util.ts', 'content': 'function identity<T>(x:T) { return x; }'}))
        self.assertTrue(self.edit('src/drawer.ts', response={'originalFile': "import React from 'react'"}))

    def test_shell_quotes_and_heredoc(self):
        for command, expected in [('echo ">" site.css', False), ('cat <<A\nnone\nA\nprintf x > site.css', True),
                                  ("printf 'a\nb' > site.css", True), ("cat <<'A'\nprintf x > site.css\nA", False)]:
            with self.subTest(command=command):
                self.assertEqual(bool(self.fire('Bash', {'command': command})), expected)
                self.fire(event='Stop')

    def test_shell_writes(self):
        for command in ['(cd src && printf x > layout.css)', 'cd src && sed -i \'\' s/red/blue/g styles.css', 'cat > "my page.html" <<EOF\nX\nEOF',
                        'printf x >> src/style.less', 'cp template.txt pages/app.jsx', 'mv page.tsx sample.txt',
                        'tee -a styles.css', 'perl -pi -e s/x/y/ src/App.js', 'rm -f src/App.tsx',
                        "apply_patch <<'PATCH'\n*** Begin Patch\n*** Add File: ui.css\n*** End Patch\nPATCH",
                        '''python3 -c "Path('page.html').write_text('x')"''']:
            with self.subTest(command=command):
                self.assertTrue(self.fire('Bash', {'command': command}))
                self.fire(event='Stop')

    def test_nonmatches(self):
        for path in ['api/users.ts', 'apps/web/app/api/account/route.ts', 'src/server/index.js',
                     'src/lib/util.ts', 'foo.md', 'docs/example.css.md', 'node_modules/ui/a.tsx',
                     'dist/site.css', 'app/.next/chunk.js', 'build/page.html', 'styles.min.css',
                     'src/components/schema.generated.ts', 'vendor/lib.jsx']:
            self.assertFalse(self.edit(path), path)
        for command in ['cat src/Title.tsx', 'git diff -- site.css', 'rg site.css', 'sed -n 1p x.css',
                        'printf "*** Update File: sample.html"', 'cp page.html backup.txt',
                        'git apply --stat fix.patch', 'pnpm test', 'echo "cat > app.css"',
                        'cat page.html > report.txt', 'python3 -c "print(open(\'index.html\').read())"']:
            self.assertFalse(self.fire('Bash', {'command': command}), command)
        self.assertFalse(self.fire('Read', {'file_path': 'a.jsx'}))
        self.assertFalse(self.fire('Write', {'file_path': 'x.css'}, response={'is_error': True}))
        self.assertFalse(self.fire(event='Stop'))

    def test_batch_lifecycle(self):
        for name in [SKILL, 'pixel-audit', 'chrisbull-skills:pixel-audit', '_chrisbull__skills__engineering__pixel-audit']:
            self.assertTrue(self.edit())
            self.assertFalse(self.edit('site.css'))
            self.assertFalse(self.fire('Skill', {'skill': name}))
            self.assertFalse(self.fire(event='Stop'))
        self.assertTrue(self.edit())
        self.fire('Skill', {'skill': 'not-pixel-audit', 'args': SKILL})
        self.fire('Skill', {'skill': SKILL}, response={'success': False})
        self.assertIn(SKILL, self.fire(event='Stop')['reason'])
        self.assertFalse(self.fire(event='Stop'))
        self.assertTrue(self.edit())
        self.assertFalse(self.fire(event='Stop', active=True))
        self.assertFalse(self.fire(event='Stop'))

    def test_delegated_skill_event(self):
        self.assertTrue(self.edit(agent='worker'))
        self.assertFalse(self.fire(event='Stop'))
        self.assertFalse(self.fire('Skill', {'skill': SKILL}, agent='worker',
                                   response={'success': True, 'commandName': SKILL}))
        self.assertFalse(self.fire(event='SubagentStop', agent='worker'))
        self.assertTrue(self.edit(agent='worker'))
        self.assertFalse(self.fire(event='Stop'))
        self.assertEqual(self.fire(event='SubagentStop', agent='worker')['decision'], 'block')

    def test_agent_isolation_and_private_state(self):
        self.assertTrue(self.edit(agent='worker-a'))
        self.assertTrue(self.edit())
        markers = [p for p in self.tmp.rglob('*') if p.is_file()]
        self.assertEqual(len(markers), 2)
        for p in markers:
            self.assertEqual(p.read_bytes(), b'')
            self.assertRegex(p.name, '^[a-f0-9]{64}$')
            self.assertEqual(p.parent.stat().st_mode & 0o077, 0)
        self.fire('Skill', {'skill': SKILL})
        self.assertFalse(self.fire(event='Stop'))
        self.assertFalse(self.fire(event='SubagentStop', agent='worker-b'))
        self.assertFalse(self.fire(event='SubagentStop', agent='worker-a', session='other'))
        self.assertEqual(self.fire(event='SubagentStop', agent='worker-a')['decision'], 'block')
        self.assertFalse(self.fire(event='SubagentStop', agent='worker-a'))

    def test_unavailable_or_stale(self):
        self.skill.unlink()
        self.assertFalse(self.edit())
        self.assertFalse(list(self.tmp.iterdir()))
        self.skill.touch()
        self.assertFalse(self.edit(session=''))
        self.assertTrue(self.edit())
        for p in self.tmp.rglob('*'):
            if p.is_file():
                os.utime(p, (1, 1))
        self.assertFalse(self.fire(event='Stop'))
        self.assertTrue(self.edit())
        self.skill.unlink()
        self.assertFalse(self.fire(event='Stop'))
        self.skill.touch()
        self.assertFalse(self.fire(event='Stop'))


if __name__ == '__main__':
    unittest.main()
