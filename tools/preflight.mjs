/**
 * Run "node tools/preflight.mjs [project-directory]" before triggering CI.
 * Read-only check for the default Capacitor Android layout. No npm install
 * or secrets required. Custom native paths need a separate workflow.
 */
import { readFileSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';

const root = resolve(process.argv[2] ?? '.');
function present(path) {
  try { return statSync(join(root, path)).isFile(); }
  catch { return false; }
}

const problems = [];
try {
  const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));
  if (typeof pkg?.scripts?.build !== 'string' || !pkg.scripts.build.trim())
    problems.push('Define scripts.build in package.json for npm run build.');
  const deps = { ...pkg?.dependencies, ...pkg?.devDependencies };
  for (const name of ['@capacitor/core', '@capacitor/cli', '@capacitor/android']) {
    if (!deps[name]) problems.push('Missing package dependency: ' + name);
  }
} catch {
  problems.push('Cannot read or parse package.json. Check the project root.');
}
for (const alternatives of [
  ['capacitor.config.ts', 'capacitor.config.js', 'capacitor.config.json'],
  ['android/gradlew'],
  ['android/gradle/wrapper/gradle-wrapper.jar'],
  ['android/gradle/wrapper/gradle-wrapper.properties'],
  ['android/app/build.gradle', 'android/app/build.gradle.kts'],
  ['android/app/src/main/AndroidManifest.xml']
]) {
  if (!alternatives.some(present)) problems.push('Missing ' + alternatives.join(' or '));
}
if (problems.length) {
  console.error(problems.join('\n'));
  process.exitCode = 1;
} else {
  console.log('Project layout OK. Signing and compilation still need a build.');
}
