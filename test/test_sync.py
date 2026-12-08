"""Exercise the maintainer CLI against two real, local Git histories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SyncTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='launcher sync ')
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.owner = self.base / 'owner'
        self.consumer = self.base / 'consumer'
        self.output = self.base / 'review tree'
        self.env = os.environ | {'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull}
        self.env.pop('GIT_INDEX_FILE', None)
        for repo in (self.owner, self.consumer):
            repo.mkdir()
            self.git(repo, 'init', '-q', '-b', 'main')
            self.git(repo, 'config', 'user.name', 'Fixture')
            self.git(repo, 'config', 'user.email', 'fixture@example.invalid')
            (repo / 'tool').mkdir()
            for name in ('dev', 'environment-exec.py'):
                shutil.copy2(ROOT / 'tool' / name, repo / 'tool' / name)
        shutil.copy2(ROOT / 'tool/sync', self.owner / 'tool/sync')
        (self.owner / 'VERSION').write_text('0.1.0\n')
        self.first = self.commit(self.owner)
        self.commit(self.consumer)

    def git(self, repo, *cmd):
        return subprocess.check_output(['git', '-C', str(repo), *cmd], env=self.env, text=True).strip()

    def commit(self, repo):
        self.git(repo, 'add', '.')
        self.git(repo, 'commit', '-qm', 'fixture')
        return self.git(repo, 'rev-parse', 'HEAD')

    def cli(self, *args):
        return subprocess.run([self.owner / 'tool/sync', *args], env=self.env,
                              text=True, capture_output=True, timeout=20)

    def update(self, revision, dest):
        return self.cli('update', self.consumer, '--revision', revision, '--output', dest)

    def test_adopt_and_upgrade_without_changing_active_checkout(self):
        r = self.update(self.first, self.output)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.consumer / 'nix-project-dev.lock.json').exists())
        self.assertEqual(self.cli('check', self.output).returncode, 0)
        self.git(self.output, 'add', 'nix-project-dev.lock.json')
        self.git(self.output, 'commit', '-qm', 'adopt')
        self.git(self.consumer, 'merge', '--ff-only', self.git(self.output, 'rev-parse', 'HEAD'))
        for name in ('dev', 'environment-exec.py'):
            with (self.owner / 'tool' / name).open('a') as f:
                f.write('# reviewed update\n')
        new = self.commit(self.owner)
        (self.owner / 'tool/dev').write_text('uncommitted source must never be used')
        next_output = self.base / 'upgrade'
        r = self.update(new, next_output)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.cli('check', next_output).returncode, 0)
        self.assertEqual(self.cli('check', self.consumer).returncode, 0)
        lock = json.loads((next_output / 'nix-project-dev.lock.json').read_text())
        self.assertEqual(lock['revision'], new)
        self.assertNotEqual((next_output / 'tool/dev').read_bytes(),
                            (self.consumer / 'tool/dev').read_bytes())

    def test_migrate_authenticated_legacy_pair(self):
        # A source release before the folder migration has scripts/ paths.
        self.git(self.owner, 'mv', 'tool', 'scripts')
        old = self.commit(self.owner)
        self.git(self.consumer, 'mv', 'tool', 'scripts')
        self.commit(self.consumer)
        self.git(self.owner, 'mv', 'scripts', 'tool')
        current = self.commit(self.owner)
        # First record the old pair with the new sync CLI's legacy support.
        self.assertEqual(self.update(old, self.output).returncode, 0)
        self.commit(self.output)
        self.git(self.consumer, 'merge', '--ff-only', self.git(self.output, 'rev-parse', 'HEAD'))
        upgraded = self.base / 'migrated'
        result = self.update(current, upgraded)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.cli('check', upgraded).returncode, 0)
        self.assertFalse((upgraded / 'scripts/dev').exists())
        self.assertTrue((upgraded / 'tool/dev').is_file())
        self.assertTrue((self.consumer / 'scripts/dev').is_file())

    def test_refuse_dirty_unrecognized_or_nonexecutable_files(self):
        path = self.consumer / 'tool/dev'
        path.write_text('my edit')
        self.assertNotEqual(self.update(self.first, self.output).returncode, 0)
        self.commit(self.consumer)
        self.assertNotEqual(self.update(self.first, self.output).returncode, 0)
        shutil.copy2(self.owner / 'tool/dev', path)
        path.chmod(0o644)
        self.commit(self.consumer)
        self.assertNotEqual(self.update(self.first, self.output).returncode, 0)
        self.assertFalse(self.output.exists())

    def test_adopt_legacy_python_helper_mode_only_in_draft(self):
        helper = self.consumer / 'tool/environment-exec.py'
        helper.chmod(0o644)
        self.commit(self.consumer)
        r = self.update(self.first, self.output)
        self.assertEqual(r.returncode, 0, r.stderr)
        copied = self.output / 'tool/environment-exec.py'
        self.assertEqual(copied.read_bytes(), helper.read_bytes())
        self.assertFalse(os.access(helper, os.X_OK))
        self.assertTrue(os.access(copied, os.X_OK))
        copied.chmod(0o644)
        self.assertNotEqual(self.cli('check', self.output).returncode, 0)

    def test_lock_tampering_and_existing_destination(self):
        self.assertEqual(self.update(self.first, self.output).returncode, 0)
        self.assertNotEqual(self.update(self.first, self.output).returncode, 0)
        lock = self.output / 'nix-project-dev.lock.json'
        data = json.loads(lock.read_text())
        data['version'] = 'invented'
        lock.write_text(json.dumps(data))
        self.assertNotEqual(self.cli('check', self.output).returncode, 0)

    def test_failed_checkout_hook_cleans_up_worktree_registration(self):
        before = self.git(self.consumer, 'worktree', 'list', '--porcelain')
        hook = self.consumer / '.git/hooks/post-checkout'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        r = self.update(self.first, self.output)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.git(self.consumer, 'status', '--porcelain'), '')
        self.assertEqual(self.git(self.consumer, 'worktree', 'list', '--porcelain'), before)
        self.assertEqual(list(self.base.glob('.nix-project-dev-*')), [])

    def test_interrupt_before_publication(self):
        # Block only our fixture's post-checkout hook so the interruption is deterministic.
        import signal
        import time
        ready = self.base / 'hook-ready'
        hook = self.consumer / '.git/hooks/post-checkout'
        hook.write_text('#!/bin/sh\n: > "$FIXTURE_READY"\nexec sleep 30\n')
        hook.chmod(0o755)
        proc = subprocess.Popen([self.owner / 'tool/sync', 'update', self.consumer,
                                 '--revision', self.first, '--output', self.output],
                                env=self.env | {'FIXTURE_READY': str(ready)}, start_new_session=True)
        try:
            deadline = time.monotonic() + 10
            while not ready.exists() and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertTrue(ready.exists())
        finally:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
        self.assertFalse(self.output.exists())
        self.assertEqual(self.git(self.consumer, 'status', '--porcelain'), '')
