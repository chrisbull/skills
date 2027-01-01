'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const root = path.join(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');
const route = request => JSON.parse(execFileSync('python3', ['-IB', path.join(root, 'runtime/pack.py'), 'route', '--', request]));

test('ordinary requests find one existing quality or matching path and respect exclusions', () => {
  for (const [request, domain, skills] of [
    ['Clean up code comments without changing executable code', 'build', ['antislop']],
    ['Rewrite this landing page copy in our voice', 'writing', []],
    ['Check the mobile layout for clipping', 'frontend', []],
    ['Fix the mobile layout in SwiftUI', 'mobile', []],
    ['Review the code comments for redundant narration', null, ['antislop']],
    ['Audit the dashboard UI for placeholder KPIs', 'design', []],
    ['Review comments on the pull request', null, []],
    ['Fix mobile overflow on this website', 'frontend', []],
    ['Audit Core Web Vitals for this website', 'frontend', []],
    ['Fix navigation in my SwiftUI app', 'mobile', []],
    ['Match this screenshot in HTML', 'frontend', ['pixel-audit']],
    ['Extract design tokens from this screen recording', 'design', ['pixel-audit']],
    ['Match the live site pixel for pixel', null, ['pixel-audit']],
    ['Check keyboard focus and contrast', null, ['antislop-human']],
    ['Diagnose a database query timeout on the pricing page', 'data', []],
    ['Review this diff for regressions', 'review', []],
    ['Trim this screen recording', null, []],
    ['Review this UI copy without antislop', 'writing', []],
    ['Clean up code comments but skip antislop', 'build', []],
    ['Match this screenshot but skip pixel-audit', null, []],
  ]) {
    const result = route(request);
    if (domain) assert.equal(result.domains[0], domain, request);
    assert.deepEqual(result.own_skills, skills, request);
    assert.deepEqual(result.user_only, [], request);
  }
});

test('domain guides hand off only the relevant concern, with no separate installation or invocation loop', () => {
  for (const domain of ['writing', 'frontend', 'mobile', 'build', 'design']) {
    const guide = read(`megapack-${domain}/SKILL.md`);
    assert.match(guide, /Skill tool with `megapack:antislop`/, domain);
    assert.match(guide, /unless already active|once per task/, domain);
  }
  const core = read('skills/antislop/SKILL.md');
  assert.match(core, /Skill tool with `megapack:antislop-human`/);
  assert.match(core, /Skill tool with `megapack:pixel-audit`/);
  assert.match(read('skills/antislop-human/SKILL.md'), /\.\.\/antislop\/references\/layout.md/);
  const ui = read('skills/antislop/references/ui.md');
  for (const [name, checks] of Object.entries({
    comments: ['Signature Echo', 'licensing', 'directives', 'executable code'],
    copy: ['Voice calibration', 'Never invent facts', 'Draft, audit, final'],
    layout: ['Breakpoints', 'Overflow', 'Tap Targets', 'Mobile Navigation'],
    ui: ['Clear filters', 'Retry', 'First use', 'R-37', 'Motion', 'Performance', 'WEB-BASELINE.md', 'CORE-WEB-VITALS.md'],
    'CORE-WEB-VITALS': ['LCP', 'INP', 'CLS'], 'WEB-BASELINE': ['Security defaults'],
  })) {
    assert.ok((name.includes('-') ? ui : core).includes(`(${name.includes('-') ? '' : 'references/'}${name}.md)`), name);
    const body = read(`skills/antislop/references/${name}.md`);
    for (const item of checks) assert.ok(body.includes(item), `${name}: ${item}`);
    assert.doesNotMatch(body, /(?:^name:|antislop-(?:layoutmobile|ui|code|copywriting|pixel)|antislop\.md|mega-pack:)/m);
  }
});

test('pixel reference workflow is opt-in, local and complete', () => {
  const guide = read('skills/pixel-audit/SKILL.md');
  assert.match(guide, /\(references\/matching.md\)/);
  assert.match(guide, /Report only/);
  const workflow = read('skills/pixel-audit/references/matching.md');
  assert.match(workflow, /incomplete/i);
  assert.match(workflow, /requirements.txt/);
  assert.doesNotMatch(workflow, /antislop-pixel|mega-pack:|pip install|npx /);
  for (const script of ['doctor', 'capture', 'shots', 'record', 'measure', 'render', 'diff', 'gate', 'spec', 'freeze']) {
    assert.ok(workflow.includes(`${script}.py`), script);
    assert.doesNotMatch(read(`skills/pixel-audit/scripts/${script}.py`), /shell=True|pip install|storage_state|connect_over_cdp/);
  }
});
