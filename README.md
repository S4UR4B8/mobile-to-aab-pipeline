# Capacitor Android Cloud CI (Mobile-to-AAB Pipeline)

Build signed Play Store `.aab` bundles and `.apk` files from any React + Capacitor project directly in GitHub Actions—no laptop or local Android Studio required.

## Features
- **On-Demand Builds:** Triggers on `workflow_dispatch` or commits containing `[build-apk]` to save CI minutes.
- **Zero-PC Workflow:** Designed for developers shipping from mobile/Termux.
- **Play Store Ready:** Compiles both `assembleDebug` (`.apk` for quick testing) and signed `bundleRelease` (`.aab` for Google Play Console).

## Setup
1. Copy `.github/workflows/android-build.yml` into your Capacitor project.
2. Add these GitHub Repository Secrets:
   - `ANDROID_KEYSTORE_BASE64` (Base64-encoded `.jks` keystore)
   - `KEYSTORE_PASSWORD`
   - `KEY_ALIAS`
   - `KEY_PASSWORD`
3. Push a commit with `[build-apk]` in the message or run manually from the **Actions** tab.

## Local Android checks

Copy the tools directory alongside your project or use absolute paths to the scripts.
Run from the project root with Node 20 and Python 3.10+ on Linux. No extra packages
are needed. The workflow does not run these commands automatically.

### Before spending CI minutes

```sh
node tools/runner.mjs
node tools/preflight.mjs .
python3 tools/gradle_java.py
```

The runner check compares local versions to the template. A mismatch does not prove
a build will fail. The wrapper check only covers the [Gradle runtime minimum for
Java 21](https://docs.gradle.org/current/userguide/compatibility.html#java_runtime).
Preflight expects the standard android directory and a checked-in wrapper.

After building the web app, run `node tools/cap_config.mjs` for JSON configurations.
For TypeScript and JavaScript configs, skip this check. After Capacitor sync, run
`python3 tools/check_sync.py dist` with your actual web output directory.
Extra plugin files are allowed unless you pass `--strict`.

### Debug a failed build

Run `python3 tools/diagnose.py < build.log` locally. The classifier prints line
numbers and hints for common failures. Review the original log privately.
For signed builds, run `python3 tools/signing_env.py --release` inside a trusted
step with the four signing variables mapped into its environment. This checks
presence only. Never commit keys, logs or secret values.

### Inspect downloaded artifacts

Extract the CI download into a clean directory. Leave APK and AAB files intact.

```sh
python3 tools/check_artifacts.py outputs
python3 tools/apk_size.py outputs/app-debug.apk --top 5
python3 tools/compare_builds.py previous.apk outputs/app-debug.apk
python3 tools/native_abis.py outputs/app-release.aab
python3 tools/release_check.py outputs --max-bytes 100000000
python3 tools/checksums.py outputs/*.apk outputs/*.aab > SHA256SUMS
sha256sum -c SHA256SUMS
```

Replace filenames and the example per-file size budget as needed. The first command
allows debug-only builds. The release check requires both formats. Add
`--require arm64-v8a` only when every archive must include that ABI for every
native library. These checks inspect ZIP metadata. Verify signing separately and
test installation on a device before publishing.

### Regression tests

```sh
node --test tests/test_project.mjs
python3 -m unittest discover -s tests
```

The suites create temporary projects and synthetic archives. No Android SDK,
signing secrets or live app data are required.
