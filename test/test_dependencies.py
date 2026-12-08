"""Read-only dependency checks with stubbed GitHub responses; no network."""
import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

CHECKER = Path(__file__).resolve().parents[1] / 'tool/check-deps'
REVISION = 'a' * 40


class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'flake.lock').write_text(json.dumps({'nodes': {'dependency': {
            'locked': {'type': 'github', 'owner': 'fixture', 'repo': 'dependency',
                       'rev': REVISION, 'narHash': 'sha256-fixture'},
            'original': {'ref': 'stable'},
        }}}))
        self.main = runpy.run_path(str(CHECKER))['main']

    def run_check(self, environment, *, offline=False, error=None):
        output = io.StringIO()
        response = io.BytesIO(json.dumps({'sha': REVISION}).encode())
        arguments = [str(CHECKER), str(self.root)] + (['--offline'] if offline else [])
        with patch.dict(os.environ, environment, clear=True), \
                patch.object(sys, 'argv', arguments), \
                patch('urllib.request.urlopen', return_value=response, side_effect=error) as request, \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            status = self.main()
        return status, request, output.getvalue()

    def test_token_precedence_and_anonymous_fallback(self):
        cases = [({}, None), ({'GH_TOKEN': '', 'GITHUB_TOKEN': ''}, None),
                 ({'GH_TOKEN': 'primary'}, 'primary'),
                 ({'GITHUB_TOKEN': 'secondary'}, 'secondary'),
                 ({'GH_TOKEN': '', 'GITHUB_TOKEN': 'secondary'}, 'secondary'),
                 ({'GH_TOKEN': 'primary', 'GITHUB_TOKEN': 'secondary'}, 'primary')]
        for environment, expected in cases:
            with self.subTest(environment=environment):
                status, request, output = self.run_check(environment)
                self.assertEqual(status, 0)
                sent = request.call_args.args[0]
                self.assertEqual(sent.full_url, 'https://api.github.com/repos/fixture/dependency/commits/stable')
                self.assertEqual(sent.get_header('Authorization'), 'Bearer ' + expected if expected else None)
                for token in environment.values():
                    if token:
                        self.assertNotIn(token, output)

    def test_offline_never_requests_api(self):
        status, request, _ = self.run_check({'GH_TOKEN': 'primary'}, offline=True)
        self.assertEqual(status, 0)
        request.assert_not_called()

    def test_http_failure_does_not_print_credentials(self):
        error = urllib.error.HTTPError('https://api.github.com/fixture', 403, 'Forbidden', {}, None)
        status, _, output = self.run_check({'GH_TOKEN': 'private-fixture-token'}, error=error)
        self.assertEqual(status, 1)
        self.assertIn('403', output)
        self.assertNotIn('private-fixture-token', output)

    def test_invalid_token_is_not_echoed_by_header_validation(self):
        for token in ('fixture\nsecret', 'fixture-\u2603-secret'):
            status, request, output = self.run_check({'GH_TOKEN': token})
            self.assertEqual(status, 1)
            request.assert_not_called()
            self.assertNotIn(token, output)
