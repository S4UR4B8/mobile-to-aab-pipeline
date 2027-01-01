/** Check a JSON Capacitor config and its web output after npm run build.
 * Usage: node tools/cap_config.mjs [capacitor.config.json]
 * JS and TS configuration files are deliberately never executed.
 */
import { readFileSync, statSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const file = resolve(process.argv[2] ?? 'capacitor.config.json');
try {
  const config = JSON.parse(readFileSync(file, 'utf8'));
  const errors = [];
  if (!/^[A-Za-z]\w*(\.[A-Za-z]\w*)+$/.test(config?.appId ?? ''))
    errors.push('Set a dotted Android application ID, for example org.example.app.');
  if (typeof config?.appName !== 'string' || !config.appName.trim())
    errors.push('Provide a nonempty appName.');
  if (typeof config?.webDir !== 'string' || !config.webDir.trim()) {
    errors.push('Set webDir to the build output directory.');
  } else {
    const index = statSync(resolve(dirname(file), config.webDir, 'index.html'), {throwIfNoEntry:false});
    if (!index?.isFile() || !index.size) errors.push('Build a nonempty index.html under webDir.');
  }
  if (config?.server?.url) console.warn('Review server.url before shipping a local bundle.');
  if (errors.length) throw Error(errors.join('\n'));
  console.log('JSON config and web entry point OK.');
} catch (error) {
  console.error(error instanceof SyntaxError ? 'Expected a valid JSON configuration.' : error.message);
  process.exitCode = 1;
}
