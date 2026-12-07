"""Isolated checks for native-package verification helpers; no Nix builds."""

import importlib.util
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


HELPER = Path(__file__).resolve().parents[1] / "nix/llvm23/verify-git.py"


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
