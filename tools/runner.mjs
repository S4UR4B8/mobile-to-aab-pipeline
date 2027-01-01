/** Check the local tools against this repository's Node 20 and Java 21 CI template.
 * Run node tools/runner.mjs from any directory. No environment values are printed.
 */
import { spawnSync } from 'node:child_process';
const npm = process.platform === 'win32' ? 'npm.cmd' : 'npm';
const commands = [
  ['Node', process.execPath, '--version', /^v(\d+)/, 20],
  ['npm', npm, '--version', /^(\d+)/, null],
  ['Java', 'java', '-version', /version "(\d+)/, 21],
  ['Java compiler', 'javac', '-version', /javac (\d+)/, 21],
];
for (const [label, program, argument, pattern, target] of commands) {
  const run = spawnSync(program, [argument], {
    encoding: 'utf8', timeout: 8000, shell: program === 'npm.cmd',
  });
  const major = run.status === 0 && pattern.exec(run.stdout + run.stderr)?.[1];
  if (!major) {
    console.error(label + ' unavailable or version unreadable');
    process.exitCode = 1;
  } else {
    console.log(label + ' major ' + major);
    if (target && Number(major) !== target) {
      console.error('CI template uses ' + label + ' ' + target);
      process.exitCode = 1;
    }
  }
}
