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

    def run_check(self, env=None):
        return subprocess.run([sys.executable, '-B', str(CHECKER), str(self.root)],
                              capture_output=True, text=True, env=env)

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

    def test_worktree_identity_override(self):
        git = ['git', '-C', str(self.root), 'config']
        subprocess.run([*git, 'extensions.worktreeConfig', 'true'], check=True)
        subprocess.run([*git, '--worktree', 'user.email', 'worktree@example.invalid'], check=True)
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn('user.email', result.stderr)
        self.assertNotIn('worktree@example.invalid', result.stderr)

    def test_machine_ignore_and_attribute_defaults_are_not_publication_rules(self):
        config = self.root / 'machine/git'
        config.mkdir(parents=True)
        (config / 'ignore').write_text('AGENTS.md\n')
        (config / 'attributes').write_text('AGENTS.md export-ignore\n')
        result = self.run_check(env=os.environ | {'XDG_CONFIG_HOME': str(config.parent)})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_effective_rules_use_staged_bytes_and_git_precedence(self):
        ignore = (self.root / '.gitignore').read_text()
        attrs = (self.root / '.gitattributes').read_text()
        self.write('.gitignore', ignore + '*.md\n!AGENTS.md\n')
        self.write('.gitattributes', attrs + '*.md export-ignore\nAGENTS.md text -export-ignore\n')
        (self.root / '.gitignore').write_text('AGENTS.md\n')
        (self.root / '.gitattributes').write_text('*.md export-ignore\n')
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        for filename, original, override in (
                ('.gitignore', ignore, '*.md\n'),
                ('.gitignore', ignore, '!.private/\n'),
                ('.gitattributes', attrs, '*.md export-ignore\n'),
                ('.gitattributes', attrs, '.local -export-ignore\n')):
            with self.subTest(override=override):
                self.write(filename, original + override)
                (self.root / filename).write_text(original)
                self.assertEqual(self.run_check().returncode, 1)
                self.write(filename, original)

    def test_batch_handles_binary_newlines_and_repeated_objects(self):
        data = '\0\n' * 100000
        self.write('binary\nname', data)
        self.write('empty', '')
        secret = 'gh' + 'p_' + 'a' * 36
        self.write('one', data + secret)
        self.write('two', data + secret)
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.count('possible secret'), 2)
        self.assertNotIn(secret, result.stderr)

    def test_missing_blob_fails_closed(self):
        subprocess.run(['git', '-C', str(self.root), 'update-index', '--add', '--cacheinfo',
                        '100644,' + 'a' * 40 + ',missing'], check=True)
        result = self.run_check()
        self.assertEqual(result.returncode, 2)
        self.assertIn('missing or invalid Git blob', result.stderr)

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

    def test_symlink_chain_uses_index_even_after_worktree_changes(self):
        (self.root / 'short').symlink_to('.')
        (self.root / 'internal').symlink_to('short/LICENSE')
        git = ['git', '-C', str(self.root), 'add']
        subprocess.run([*git, 'short', 'internal'], check=True)
        self.assertEqual(self.run_check().returncode, 0)
        (self.root / 'escape').symlink_to('short/../outside')
        (self.root / 'cycle').symlink_to('cycle')
        subprocess.run([*git, 'escape', 'cycle'], check=True)
        (self.root / 'short').unlink()
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn('escape: symlink', result.stderr)
        self.assertIn('cycle: symlink', result.stderr)
        self.assertNotIn('internal: symlink', result.stderr)
