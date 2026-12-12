"""Isolated checks for native-package verification helpers; no Nix builds."""

import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch


HELPER = Path(__file__).resolve().parents[1] / "nix/llvm23/verify-git.py"


class BottleTests(unittest.TestCase):
    def test_unpack_and_relocate_use_the_selected_version(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            archive = base / "fixture.tar.gz"
            output = base / "toolchain"
            version = "23.1.7"
            with tarfile.open(archive, "w:gz") as tar:
                data = f"@@HOMEBREW_CELLAR@@/llvm/{version}/lib".encode()
                item = tarfile.TarInfo(f"llvm/{version}/share/config")
                item.size = len(data)
                tar.addfile(item, io.BytesIO(data))
                link = tarfile.TarInfo(f"llvm/{version}/etc/clang")
                link.type = tarfile.SYMTYPE
                link.linkname = "../../../../etc/clang"
                tar.addfile(link)
            unpack = [sys.executable, "-I", HELPER.with_name("unpack-llvm.py")]
            subprocess.run([*unpack, output, version, archive], check=True)
            self.assertFalse((output / "etc/clang").is_symlink())
            subprocess.run([sys.executable, "-I", HELPER.with_name("relocate-llvm.py"),
                            output, version, base / "z3", base / "zstd"], check=True,
                           stdout=subprocess.PIPE)
            self.assertEqual((output / "share/config").read_text(), str(output.resolve() / "lib"))
            mismatch = subprocess.run([*unpack, base / "other", "23.1.6", archive], capture_output=True)
            self.assertNotEqual(mismatch.returncode, 0)


class GitVerificationTests(unittest.TestCase):
    def test_runtime_environment_ignores_user_interpreter_overrides(self):
        spec = importlib.util.spec_from_file_location("verify_git", HELPER)
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        contaminated = {name: "unrelated user runtime" for name in (
            "GIT_CONFIG", "GIT_DIR", "PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV",
            "PERL5LIB", "PERLLIB", "PERL5OPT")}

        class FirstCommand(Exception):
            pass

        def inspect_command(command, **kwargs):
            environment = kwargs["env"]
            for name in contaminated:
                self.assertNotIn(name, environment)
            self.assertEqual(environment["GIT_CONFIG_GLOBAL"], os.devnull)
            self.assertEqual(environment["GIT_CONFIG_NOSYSTEM"], "1")
            self.assertEqual(environment["FIXTURE_UNRELATED"], "retained")
            raise FirstCommand

        with patch.dict(os.environ, contaminated | {"FIXTURE_UNRELATED": "retained"}), \
                patch.object(sys, "argv", [str(HELPER), "--git", "/fixture/git",
                                          "--reference", "/fixture/reference",
                                          "--python", "/fixture/python"]), \
                patch.object(helper.subprocess, "run", side_effect=inspect_command):
            with self.assertRaises(FirstCommand):
                helper.main()


if __name__ == "__main__":
    unittest.main()
