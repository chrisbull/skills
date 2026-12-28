// Run only the named top-level Node checks. A zero exit alone can also mean no match.
const { run } = require('node:test');
const [file, ...names] = process.argv.slice(2);
const wanted = new Set(names);
const patterns = names.map(name => new RegExp('^' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$'));
let invalid = !names.length || names.length !== wanted.size;
const events = run({files: [file], testNamePatterns: patterns, concurrency: 1});
let reason = 'missing-or-invalid-test';
events.on('test:fail', () => { invalid = true; reason = 'test-failed'; });
events.on('test:pass', event => {
  // Some Node releases emit a skipped event for unrelated filtered siblings.
  if (event.nesting === 0 && event.skip !== undefined && !names.includes(event.name)) return;
  if (event.skip !== undefined || event.todo !== undefined) {
    invalid = true;
    reason = /playwright|chrome|chromium/i.test(String(event.skip)) ? 'browser-required' : 'skipped';
  }
  if (event.nesting === 0 && (event.details?.type !== 'test' || !wanted.delete(event.name))) invalid = true;
});
process.exitCode = 1;
events.on('end', () => {
  if (!invalid && !wanted.size) {
    process.stdout.write(JSON.stringify(names) + '\n');
    process.exitCode = 0;
  } else {
    process.stdout.write(JSON.stringify({reason}) + '\n');
  }
});
events.resume();
