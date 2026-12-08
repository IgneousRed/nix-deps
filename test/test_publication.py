"""Publication uses staged bytes, not ignored worktree material."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECKER = Path(__file__).resolve().parents[1] / 'tool/check-publication'


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        self.write('LICENSE', 'MIT')
        self.write('AGENTS.md', 'Portable instructions')
        self.write('.gitignore', '.private/\n.local/\n.work/\n')
        self.write('.gitattributes', '.private export-ignore\n.local export-ignore\n.work export-ignore\n')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        subprocess.run(['git', '-C', str(self.root), 'add', '-f', name], check=True)

    def run_check(self):
        return subprocess.run([sys.executable, '-B', str(CHECKER), str(self.root)],
                              capture_output=True, text=True)

    def test_public_instructions_and_ignored_material(self):
        (self.root / '.private').mkdir()
        (self.root / '.private/data').write_text('not a publication input')
        self.assertEqual(self.run_check().returncode, 0)
        self.write('AGENTS.md', 'New instructions')
        self.assertEqual(self.run_check().returncode, 0)

    def test_reserved_and_legacy_paths(self):
        for name in ('.private/x', '.local/x', '.work/x', '.vendor/x', '.tmp/x', '.deps/x',
                     '.env', 'nested/.env.production', 'notes/x'):
            with self.subTest(name=name):
                self.write(name, 'data')
                self.assertEqual(self.run_check().returncode, 1)
                subprocess.run(['git', '-C', str(self.root), 'rm', '--cached', '-q', name], check=True)

    def test_secret_in_index_not_worktree_and_no_secret_echo(self):
        secret = 'gh' + 'p_' + 'a' * 36
        self.write('config', secret)
        (self.root / 'config').write_text('clean worktree does not sanitize index')
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(secret, result.stderr)

    def test_required_exclusions_and_local_identity(self):
        self.write('.gitattributes', '')
        self.assertEqual(self.run_check().returncode, 1)
        self.write('.gitattributes', '.private export-ignore\n.local export-ignore\n.work export-ignore\n')
        subprocess.run(['git', '-C', str(self.root), 'config', 'user.email', 'local@example.invalid'], check=True)
        self.assertEqual(self.run_check().returncode, 1)

    def test_revision_checks_committed_tree_not_index(self):
        env = os.environ | {'GIT_AUTHOR_NAME': 'Fixture', 'GIT_COMMITTER_NAME': 'Fixture',
                            'GIT_AUTHOR_EMAIL': 'fixture@example.invalid',
                            'GIT_COMMITTER_EMAIL': 'fixture@example.invalid'}
        subprocess.run(['git', '-C', str(self.root), 'commit', '-qm', 'fixture'], env=env, check=True)
        self.write('.private/x', 'not committed')
        result = subprocess.run([sys.executable, '-B', str(CHECKER), str(self.root),
                                 '--revision', 'HEAD'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.run_check().returncode, 1)

    def test_escaping_symlink(self):
        (self.root / 'outside').symlink_to('/etc/passwd')
        subprocess.run(['git', '-C', str(self.root), 'add', 'outside'], check=True)
        self.assertEqual(self.run_check().returncode, 1)
