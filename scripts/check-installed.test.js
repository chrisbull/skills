// Exercise the public command with a disposable Git release and a local CLI stub.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync, spawnSync } = require('node:child_process');

function fixture(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'install check ')));
  t.after(() => fs.rmSync(root, {recursive: true, force: true}));
  const env = {HOME: root, TMPDIR: root, PATH: `${root}:/usr/bin:/bin`, GIT_CONFIG_NOSYSTEM: '1'};
  const git = (...args) => execFileSync('git', args, {cwd: root, env, encoding: 'utf8'}).trim();
  function put(name, text, mode = 0o644) {
    fs.mkdirSync(path.dirname(name), {recursive: true});
    fs.writeFileSync(name, text, {mode});
    fs.chmodSync(name, mode);
  }
  const script = path.join(root, 'scripts/check-installed.js');
  put(script, fs.readFileSync(path.join(__dirname, 'check-installed.js')));
  const source = path.join(root, 'plugins/megapack');
  const install = path.join(root, '.claude/plugins/cache/chrisbull/megapack/0.32.0');
  const id = 'megapack@chrisbull';
  const row = {id, scope: 'user', version: '0.32.0', enabled: true, installPath: install};
  put(path.join(root, 'claude'), `#!/bin/sh
[ "$*" = 'plugin list --json' ] || exit 3
printf '%s' "$LISTING"
`, 0o755);
  put(path.join(source, '.claude-plugin/plugin.json'), JSON.stringify({name:'megapack',version:row.version}));
  put(path.join(source, 'skills/keep-warm/scripts/plan.py'), 'print("fixture")\n');
  put(path.join(source, 'hooks/check.sh'), 'exit 8\n', 0o755);
  git('init', '-q', '--template=');
  git('add', 'plugins');
  git('update-index', '--chmod=+x', 'plugins/megapack/hooks/check.sh');
  git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture');
  fs.cpSync(source, install, {recursive: true});
  const plan = path.join(install, 'skills/keep-warm/scripts/plan.py');
  const run = (records = [row], success = false) => {
    const r = spawnSync(process.execPath, [script], {cwd: root, env: {...env, LISTING: JSON.stringify(records)}, encoding:'utf8', timeout:15000});
    assert.equal(r.status, success ? 0 : 1, r.stdout + r.stderr);
    assert.ok(!(r.stderr + r.stdout).includes(root));
    if (!success) {
      assert.equal(r.stdout, '');
      assert.match(r.stderr, /not verified/i);
      return;
    }
    return JSON.parse(r.stdout);
  };
  return {source, install, plan, row, run, git, put};
}

test('installed files match committed blobs, not edits or a separate synced listing', t => {
  const {source, install, row, run, git, put} = fixture(t);
  put(path.join(source, 'hooks/check.sh'), 'uncommitted');
  put(path.join(install, '.in_use/1234'), '');
  const audit = run([{id:'megapack@synced',scope:'synced',enabled:true},row], true);
  assert.equal(audit.tree, git('rev-parse', 'HEAD:plugins/megapack'));
  assert.equal(audit.files, 3);
  assert.equal(audit.executables, 1);
  assert.equal(audit.version, '0.32.0');
  assert.equal(audit.otherEnabledRecords, 1);
});

test('competing hyphenated IDs count but cannot substitute for the canonical install', t => {
  const {row, run} = fixture(t);
  const competing = {...row, id: row.id.replace('pack@', '-pack@')};
  run([competing]);
  const audit = run([row, competing, {...competing, enabled:false}, {...row, id:'megapack-tools@other'},
    {...row, id:'me-ga-pack@other'}], true);
  assert.equal(audit.otherEnabledRecords, 1);
});

test('missing, substituted, disabled, duplicated or stale official install fails closed', t => {
  const {row, run} = fixture(t);
  for (const list of [[], [row,row], [{...row,id:'megapack@synced'}], [{...row,enabled:false}],
      [{...row,scope:'local'}], [{...row,version:'0.31.0'}], [{...row,installPath:row.installPath+'/..'}]]) run(list);
});

test('missing planner, changed bytes, lost execution bit and extra files all fail', t => {
  const {install, plan, run, put} = fixture(t);
  const original = fs.readFileSync(plan);
  fs.unlinkSync(plan); run();
  put(plan, 'print("changed")\n'); run();
  put(plan, original); run(undefined,true);
  const executable = path.join(install,'hooks/check.sh');
  fs.chmodSync(executable,0o644); run();
  fs.chmodSync(executable,0o755); run(undefined,true);
  put(path.join(install, 'extra.js'), ''); run();
});

test('reject links, including directory links and non-marker content in the host usage directory', t => {
  const {source,install,plan,run,put} = fixture(t);
  const original = fs.readFileSync(plan);
  const target = path.join(source,'skills/keep-warm/scripts/plan.py');
  fs.unlinkSync(plan); fs.symlinkSync(target,plan); run();
  fs.unlinkSync(plan); fs.linkSync(target,plan); run();
  fs.unlinkSync(plan); put(plan,original); run(undefined,true);
  const skills = path.join(install,'skills');
  fs.rmSync(skills, {recursive: true});
  fs.symlinkSync(path.join(source, 'skills'), skills); run();
  fs.unlinkSync(skills);
  fs.cpSync(path.join(source, 'skills'), skills, {recursive: true});
  run(undefined, true);
  put(path.join(install,'.in_use/helper.js'),''); run();
});
