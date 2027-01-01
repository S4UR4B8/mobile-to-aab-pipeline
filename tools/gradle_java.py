"""Check the wrapper against the template's JDK 21 runtime, without running Gradle."""
import argparse
from pathlib import Path
import re

# https://docs.gradle.org/current/userguide/compatibility.html#java_runtime
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("wrapper", nargs="?", type=Path,
                    default=Path("android/gradle/wrapper/gradle-wrapper.properties"))
args = parser.parse_args()
try:
    urls = re.findall(r"^\s*distributionUrl\s*=\s*(\S+)", args.wrapper.read_text(), re.M)
except OSError as error:
    parser.error(str(error))
match = re.search(r"/gradle-(\d+)\.(\d+)(?:\.\d+)?-(?:all|bin)\.zip$", urls[0]) if len(urls) == 1 else None
if not match:
    parser.error("Expected one standard stable Gradle distribution URL")
major, minor = map(int, match.groups())
if (major, minor) < (8, 5):
    raise SystemExit("Running Gradle on Java 21 requires Gradle 8.5 or later.")
print("Meets Java 21 minimum. Check Android plugin compatibility separately.")
