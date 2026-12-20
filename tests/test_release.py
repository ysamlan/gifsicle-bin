"""Run against the wheel built from the source distribution."""

import json
import os
import re
import subprocess
import sys
import unittest
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestRelease(unittest.TestCase):
    def test_package_versions(self):
        # Older interpreters can run wheel smoke tests, but CI must check releases.
        if sys.version_info < (3, 11) and not os.environ.get("GITHUB_ACTIONS"):
            self.skipTest("Release checks use tomllib")

        import tomllib

        import gifsicle_bin

        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        npm = json.loads((ROOT / "wasm/package.json").read_text(encoding="utf-8"))
        expected = project["project"]["version"]
        self.assertEqual(npm["version"], expected)
        self.assertEqual(version("gifsicle-bin"), expected)
        self.assertEqual(gifsicle_bin.__version__, expected)

        ref = os.environ.get("GITHUB_REF", "")
        if ref.startswith("refs/tags/"):
            self.assertEqual(ref, f"refs/tags/v{expected}")

    def test_native_version(self):
        configure = (ROOT / "vendor/gifsicle/configure.ac").read_text(encoding="utf-8")
        match = re.search(r"AC_INIT\(\[gifsicle\],\[([\d.]+)\]", configure)
        self.assertIsNotNone(match, "Missing upstream version in configure.ac")
        upstream = match.group(1)
        self.assertRegex(version("gifsicle-bin"), rf"^{re.escape(upstream)}\.\d+$")
        output = subprocess.check_output(
            [sys.executable, "-m", "gifsicle_bin", "--version"], text=True
        )
        self.assertEqual(output.splitlines()[0], f"LCDF Gifsicle {upstream}")
