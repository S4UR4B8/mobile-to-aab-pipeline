"""Run python3 -m unittest discover -s tests. Uses no real Android artifacts."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

TOOLS = Path(__file__).resolve().parents[1] / "tools"


class Archives(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.apk = self.root / "app.apk"
        with ZipFile(self.apk, "w") as archive:
            archive.writestr("AndroidManifest.xml", "test")
            archive.writestr("lib/arm64-v8a/libdemo.so", "a" * 100)

    def check(self, tool, *args, status=0):
        result = subprocess.run([sys.executable, TOOLS / (tool + ".py"), *args],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout

    def test_release_requires_bundle(self):
        self.check("check_artifacts", self.root)
        self.check("check_artifacts", self.root, "--require-release", status=1)
        with ZipFile(self.root / "app.aab", "w") as bundle:
            bundle.writestr("BundleConfig.pb", "test")
            bundle.writestr("base/manifest/AndroidManifest.xml", "test")
        self.check("check_artifacts", self.root, "--require-release")

    def test_corrupt_archive(self):
        self.apk.write_bytes(b"invalid")
        self.check("check_artifacts", self.root, status=1)

    def test_abi(self):
        self.check("native_abis", self.apk, "--require", "arm64-v8a")
        self.check("native_abis", self.apk, "--require", "x86", status=1)

    def test_budget_boundary(self):
        size = self.apk.stat().st_size
        self.check("apk_size", self.apk, "--max-bytes", str(size))
        self.check("apk_size", self.apk, "--max-bytes", str(size - 1), status=1)

    def test_removed_file(self):
        after = self.root / "after.apk"
        with ZipFile(after, "w") as archive:
            archive.writestr("AndroidManifest.xml", "test")
        output = self.check("compare_builds", self.apk, after)
        self.assertIn("-100 removed", output)
