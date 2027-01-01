"""Pipe a local build log into this offline classifier. Raw log lines are never printed."""
import sys

HINTS = {
    "sdk location not found": "Check ANDROID_HOME or sdk.dir in local.properties.",
    "unsupported class file major version": "Compare the Java runtime with the Gradle wrapper.",
    "manifest merger failed": "Inspect the manifest merger report for conflicting attributes.",
    "duplicate class ": "Check the dependency tree for duplicate Android libraries.",
    "keystore was tampered with": "Verify the signing store and password in the CI secret settings.",
    "java heap space": "Inspect memory usage and Gradle worker concurrency.",
    "no space left on device": "Check runner disk space and remove stale build outputs.",
    "could not resolve all files": "Check dependency repositories and network access.",
    "missing script: \"build\"": "Check scripts.build in package.json.",
}


def diagnose(lines):
    seen = set()
    for number, line in enumerate(lines, 1):
        lower = line.lower()
        for marker, hint in HINTS.items():
            if marker not in seen and marker in lower:
                seen.add(marker)
                yield f"Line {number}: {hint}"


if __name__ == "__main__":
    hints = list(diagnose(sys.stdin))
    print("\n".join(hints) or "No known pattern. Inspect the first failure locally.")
