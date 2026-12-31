import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/ai-workflow.py'
spec = importlib.util.spec_from_file_location('workflow', SCRIPT)
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.workspace = self.base / 'Working-ly'
        self.config = self.base / 'config.json'
        self.runner = self.base / 'fake_docs.py'
        self.runner.write_text("import sys\nfrom pathlib import Path\nprompt=sys.stdin.read()\nassert 'Full incremental staged diff' in prompt\nPath(sys.argv[1]).write_text('# Demo\\n\\nReviewed staged implementation.\\n')\n")
        self.config.write_text(json.dumps({'workspace': str(self.workspace), 'cheap_model': 'fixture-cheap-model', 'cheap_command': [sys.executable, str(self.runner), '{output}']}))
        self.env = {**os.environ, 'AI_WORKFLOW_CONFIG': str(self.config), 'GIT_AUTHOR_NAME': 'Workflow Test', 'GIT_AUTHOR_EMAIL': 'test@example.invalid', 'GIT_COMMITTER_NAME': 'Workflow Test', 'GIT_COMMITTER_EMAIL': 'test@example.invalid'}
        self.cli('init', 'demo')
        self.root = self.workspace / 'demo'
        self.git('add', 'README.md', 'MEMORY.md', 'AGENTS.md', '.gitignore', '.graphifyrc')

    def tearDown(self):
        self.temp.cleanup()

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=getattr(self, 'root', self.base), env=self.env, text=True, capture_output=True)
        if ok: self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def git(self, *args, ok=True):
        result = subprocess.run(['git', '-C', str(self.root), *args], env=self.env, text=True, capture_output=True)
        if ok: self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def review(self):
        self.cli('docs')

    def test_init_location_and_no_overwrite_or_traversal(self):
        self.assertTrue((self.root / '.git').is_dir())
        self.assertNotEqual(self.cli('init', 'demo', ok=False).returncode, 0)
        self.assertNotEqual(self.cli('init', '../escape', ok=False).returncode, 0)
        self.assertFalse((self.base / 'escape').exists())

    def test_guard_blocks_unreviewed_and_allows_reviewed_commit(self):
        self.assertNotEqual(self.git('commit', '-m', 'blocked', ok=False).returncode, 0)
        self.review()
        self.git('commit', '-m', 'reviewed')
        self.assertEqual(self.git('log', '-1', '--format=%s').stdout.strip(), 'reviewed')
        self.assertEqual(self.git('remote').stdout, '')

    def test_staging_change_invalidates_review(self):
        self.review()
        (self.root / 'app.txt').write_text('new code')
        self.git('add', 'app.txt')
        self.assertNotEqual(self.cli('guard', ok=False).returncode, 0)

    def test_context_includes_history_since_last_actual_readme_update(self):
        self.review(); self.git('commit', '-m', 'first')
        (self.root / 'app.txt').write_text('first code')
        self.git('add', 'app.txt')
        self.review(); self.git('commit', '-m', 'code without README content change')
        (self.root / 'app.txt').write_text('second code')
        self.git('add', 'app.txt')
        text = self.cli('context').stdout
        self.assertIn('code without README content change', text)
        self.assertIn('+second code', text)
        self.assertIn('Last actual README commit:', text)

    def test_unstaged_readme_and_sensitive_file_are_not_sent(self):
        (self.root / 'README.md').write_text('# User draft\n')
        self.assertNotEqual(self.cli('docs', ok=False).returncode, 0)
        self.assertEqual((self.root / 'README.md').read_text(), '# User draft\n')
        self.git('add', 'README.md')
        (self.root / '.env.secret').write_text('DUMMY_TEST_SECRET=not-real')
        self.git('add', '-f', '.env.secret')
        result = self.cli('context', ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('DUMMY_TEST_SECRET', result.stdout + result.stderr)

    def test_removing_a_committed_credential_file_is_allowed_but_not_sent(self):
        (self.root / '.env.secret').write_text('DUMMY_TEST_SECRET=not-real')
        self.git('add', '-f', '.env.secret')
        self.git('commit', '--no-verify', '-m', 'leaked by mistake')
        self.git('rm', '--cached', '.env.secret')
        self.assertNotIn('DUMMY_TEST_SECRET', self.cli('context').stdout)
        self.review()
        self.git('commit', '-m', 'stop tracking it')
        self.assertEqual(self.git('ls-files', '.env.secret').stdout, '')

    def test_apply_review_refuses_changed_tree(self):
        proposal = self.base / 'proposed.md'; proposal.write_text('# Proposal\n')
        result = self.cli('context', '--output', str(self.base / 'context.txt'))
        snapshot = json.loads(result.stdout)['tree']
        (self.root / 'app.txt').write_text('changed')
        self.git('add', 'app.txt')
        self.assertNotEqual(self.cli('apply-review', '--proposal', str(proposal), '--model', 'cheap-test', '--tree', snapshot, ok=False).returncode, 0)

    def test_existing_hooks_are_chained_and_custom_paths_preserved(self):
        hook = self.root / '.git/hooks/pre-commit'
        hook.unlink()
        hook.write_text('#!/bin/sh\nprintf ran > .git/original-hook-ran\n')
        hook.chmod(0o755)
        self.cli('adopt', str(self.root)); self.review()
        self.git('commit', '-m', 'chain')
        self.assertTrue((self.root / '.git/original-hook-ran').exists())
        self.git('config', 'core.hooksPath', '.custom-hooks')
        status = json.loads(self.cli('adopt', str(self.root)).stdout)
        self.assertEqual(status['hook'], 'custom-hooks-path-preserved')
        self.assertEqual(self.git('config', '--get', 'core.hooksPath').stdout.strip(), '.custom-hooks')

    def test_adopt_does_not_write_through_an_instruction_symlink(self):
        target = self.base / 'shared-policy.md'; target.write_text('# Shared policy\n')
        instructions = self.root / 'AGENTS.md'; instructions.unlink(); instructions.symlink_to(target)
        self.cli('adopt', str(self.root))
        self.assertEqual(target.read_text(), '# Shared policy\n')
        self.assertTrue(instructions.is_symlink())

    def test_commit_helper_uses_cheap_runner_and_leaves_remote_untouched(self):
        remote = self.base / 'remote.git'
        subprocess.run(['git', 'init', '--bare', str(remote)], check=True, capture_output=True)
        self.git('remote', 'add', 'origin', str(remote))
        self.cli('commit', '-m', 'local-only')
        result = subprocess.run(['git', '--git-dir', str(remote), 'show-ref'], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        state = json.loads((self.root / '.git/agent-workflow/review.json').read_text())
        self.assertEqual(state['model'], 'fixture-cheap-model')

    def test_project_pointers_are_real_files_not_links_to_this_computer(self):
        home = self.base / 'home'
        fresh, linked = home / 'Working-ly/fresh', home / 'Working-ly/linked'
        for project in (fresh, linked):
            project.mkdir(parents=True)
            subprocess.run(['git', 'init', '-q', str(project)], check=True)
        (linked / 'AGENTS.md').symlink_to(workflow.POLICY)
        installer = SCRIPT.with_name('install-instructions.py')
        for _ in range(2):  # running it again must not change anything
            result = subprocess.run([sys.executable, str(installer)], env={**self.env, 'HOME': str(home)}, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for project in (fresh, linked):
                pointer = project / 'AGENTS.md'
                self.assertFalse(pointer.is_symlink())
                self.assertEqual(pointer.read_text().count('<!-- common-ai-workflow -->'), 1)
        self.assertTrue((home / 'AGENTS.md').is_symlink())

    def test_adopt_replaces_a_link_to_the_policy(self):
        (self.root / 'AGENTS.md').unlink()
        (self.root / 'AGENTS.md').symlink_to(workflow.POLICY)
        self.cli('adopt', str(self.root))
        self.assertFalse((self.root / 'AGENTS.md').is_symlink())
        self.assertIn('shared-ai-workflow', (self.root / 'AGENTS.md').read_text())


if __name__ == '__main__':
    unittest.main()
