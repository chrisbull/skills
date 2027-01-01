// Run from a trusted release checkout. Read only: no installed script is executed.
const { execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const repo = path.resolve(__dirname, '..');
const options = {cwd: repo, encoding: 'utf8', timeout: 30000, maxBuffer: 8 << 20, stdio: ['ignore','pipe','pipe']};
const git = (...args) => execFileSync('git', args, {...options, env: {...process.env, GIT_NO_LAZY_FETCH: '1'}});
const id = 'megapack@chrisbull';
let problem = 'cannot read the committed plugin';

function check(ok, reason) {
  if (!ok) {
    problem = reason;
    throw new Error();
  }
}

function verify() {
  const tree = git('rev-parse', '--verify', 'HEAD:plugins/megapack').trim();
  const manifest = JSON.parse(git('show', `${tree}:.claude-plugin/plugin.json`));
  const { version } = manifest;
  check(manifest.name === 'megapack' && typeof version === 'string' && /^\d+\.\d+\.\d+$/.test(version), 'unexpected release manifest');
  const expected = new Map();
  const dirs = new Set();
  for (const row of git('ls-tree', '-rlz', tree).split('\0')) {
    if (!row) continue;
    const [, mode, oid, length, name] = /^(100644|100755) blob ([a-f0-9]+) +(\d+)\t(.+)$/.exec(row) || [];
    check(name && !name.split('/').some(n => !n || n === '..' || n === '.' || n.startsWith('.env')), 'unexpected Git entry');
    expected.set(name, {mode: parseInt(mode, 8), oid, length: Number(length)});
    for (let d = path.dirname(name); d !== '.'; d = path.dirname(d)) dirs.add(d);
  }
  check(expected.has('.claude-plugin/plugin.json'), 'missing committed manifest');

  problem = 'cannot read the Claude plugin list';
  const records = JSON.parse(execFileSync('claude', ['plugin','list','--json'], options));
  const matches = records.filter(r => r.id === id && r.scope === 'user');
  check(matches.length === 1 && matches[0].enabled === true, 'expected one enabled user installation');
  const root = path.join(os.homedir(), '.claude/plugins/cache/chrisbull/megapack', version);
  problem = 'version or default cache location differs from this release';
  check(matches[0].version === version && matches[0].installPath === root && fs.realpathSync.native(root) === root, problem);
  let executables = 0;
  const files = expected.size;
  function visit(dir) {
    problem = 'cannot inspect the installed directory';
    for (const entry of fs.readdirSync(path.join(root, dir), {withFileTypes: true})) {
      const name = path.join(dir, entry.name);
      const file = path.join(root, name);
      if (entry.isDirectory()) {
        check(dirs.has(name) || name === '.in_use', 'unexpected directory');
        visit(name);
        continue;
      }
      // Claude creates process markers on demand; never read their contents.
      if (dir === '.in_use') {
        check(entry.isFile() && /^\d+$/.test(entry.name) && fs.lstatSync(file).nlink === 1, 'invalid host marker');
        continue;
      }
      const blob = expected.get(name);
      check(blob && entry.isFile(), 'unexpected file or link');
      problem = `mismatch: ${name}`;
      const s = fs.lstatSync(file);
      check(s.isFile() && s.nlink === 1 && s.mode === blob.mode && s.size === blob.length, problem);
      const bytes = fs.readFileSync(file);
      const hash = createHash(tree.length === 40 ? 'sha1' : 'sha256');
      check(hash.update(`blob ${bytes.length}\0`).update(bytes).digest('hex') === blob.oid, problem);
      if (s.mode & 0o111) executables++;
      expected.delete(name);
    }
  }
  visit('');
  check(expected.size === 0, `missing: ${expected.keys().next().value}`);
  // Count renamed copies as competitors, never as proof of the required installation.
  const otherEnabledRecords = records.filter(r => r !== matches[0] && r.enabled === true &&
    /^mega-?pack@/.test(r.id)).length;
  return {id, version, tree, files, executables, otherEnabledRecords};
}

try {
  console.log(JSON.stringify(verify(), null, 2));
} catch {
  // Never echo third-party CLI output, local paths or the contents of unexpected files.
  console.error(`Installation not verified: ${problem}`);
  process.exitCode = 1;
}
