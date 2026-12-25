'use strict';
// Runs the Python tests for the opt-in session hooks, so `node --test plugins/mega-pack/tests/*.test.js` includes them.

const { test } = require('node:test');
const assert = require('node:assert');
const { spawnSync } = require('node:child_process');
const path = require('node:path');

const DIR = path.join(__dirname, '..', 'hooks', 'session');

test('the session hook tests pass (switch off prints nothing, input is bounded, Stop only warns for real Git state)', () => {
  const result = spawnSync('python3', ['-m', 'unittest', 'discover', '-s', DIR, '-p', 'test_*.py'], { encoding: 'utf8' });
  assert.strictEqual(result.status, 0, result.stdout + result.stderr);
});
