import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

function project(t) {
  const root = mkdtempSync(join(tmpdir(), 'android project-'));
  t.after(() => rmSync(root, {recursive:true, force:true}));
  return root;
}

function check(script, path, expected) {
  const file = fileURLToPath(new URL('../tools/' + script + '.mjs', import.meta.url));
  const run = spawnSync(process.execPath, [file, path], {encoding:'utf8', timeout:10000});
  assert.equal(run.status, expected, run.stderr);
  return run.stderr;
}

test('preflight reports missing build script and wrapper together', t => {
  const root = project(t);
  writeFileSync(join(root, 'package.json'), '{}');
  const errors = check('preflight', root, 1);
  assert.match(errors, /scripts.build/);
  assert.match(errors, /gradlew/);
});

test('webDir resolves from config directory and needs a nonempty entry', t => {
  const root = project(t);
  const file = join(root, 'capacitor.config.json');
  writeFileSync(file, JSON.stringify({appId:'org.example.demo', appName:'Demo', webDir:'dist'}));
  mkdirSync(join(root, 'dist'));
  const index = join(root, 'dist', 'index.html');
  writeFileSync(index, '');
  check('cap_config', file, 1);
  writeFileSync(index, '<!doctype html>');
  check('cap_config', file, 0);
});

test('malformed configuration does not echo raw input', t => {
  const file = join(project(t), 'capacitor.config.json');
  writeFileSync(file, 'private-marker');
  assert.doesNotMatch(check('cap_config', file, 1), /private-marker/);
});
