import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / 'scripts/export-portable.py'
INSTALL = ROOT / 'scripts/install-portable.py'


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


class PortableBundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.home = self.base / 'home'
        self.bundle = self.base / 'bundle'
        self.new_home = self.base / 'new-home'
        write(self.home / '.agents/skills/skill-a/SKILL.md', '---\nname: skill-a\ndescription: Alpha skill.\n---\n# Alpha\n')
        write(self.home / '.agents/skills/skill-a/LICENSE.txt', 'Example license\n')
        write(self.home / '.agents/skills/skill-a/scripts/run.sh', '#!/bin/sh\necho ok\n')
        (self.home / '.agents/skills/skill-a/scripts/run.sh').chmod(0o755)
        write(self.home / '.agents/skills/skill-a/.env.example', 'EXAMPLE=1\n')
        write(self.home / '.agents/skills/skill-a/.env', 'REAL_SECRET=not-bundled\n')
        write(self.home / '.agents/skills/skill-a/notes/token.txt', 'token ' + 'ghp_' + 'A' * 36 + '\n')
        write(self.home / '.claude/skills/skill-a/SKILL.md', '---\nname: skill-a\ndescription: Alpha skill.\n---\n# Alpha\n')
        write(self.home / '.claude/skills/skill-a/LICENSE.txt', 'Example license\n')
        write(self.home / '.claude/skills/skill-a/scripts/run.sh', '#!/bin/sh\necho ok\n')
        (self.home / '.claude/skills/skill-a/scripts/run.sh').chmod(0o755)
        write(self.home / '.claude/skills/skill-a/.env.example', 'EXAMPLE=1\n')
        write(self.home / '.claude/skills/skill-a/notes/token.txt', 'token ' + 'ghp_' + 'A' * 36 + '\n')
        write(self.home / '.config/opencode/skill-bundles/skill-b/SKILL.md', '---\nname: skill-b\n---\n# Beta\n')
        write(self.home / '.config/opencode/skill-bundles/skill-a-variant/SKILL.md', '---\nname: skill-a\ndescription: Different variant.\n---\n# Other Alpha\n')
        plugin = self.home / '.gemini/config/plugins/superpowers/skills/plugin-skill'
        write(plugin / 'SKILL.md', '---\nname: plugin-skill\n---\n# Plugin\n')
        (self.home / '.agents/skills').mkdir(parents=True, exist_ok=True)
        (self.home / '.agents/skills/plugin-link').symlink_to(plugin, target_is_directory=True)
        canonical = ROOT / 'skills/coding-team'
        (self.home / '.claude/skills').mkdir(parents=True, exist_ok=True)
        (self.home / '.claude/skills/coding-team').symlink_to(canonical, target_is_directory=True)
        write(self.home / '.claude/skills/skill-a-alias/SKILL.md', '---\nname: skill-a\ndescription: Alpha skill.\n---\n# Alpha\n')
        # Make the alias identical to skill-a so it deduplicates, but keep a distinct directory name.
        write(self.home / '.claude/skills/skill-a-alias/LICENSE.txt', 'Example license\n')
        (self.home / '.claude/skills/skill-a-alias/scripts').mkdir()
        write(self.home / '.claude/skills/skill-a-alias/scripts/run.sh', '#!/bin/sh\necho ok\n')
        (self.home / '.claude/skills/skill-a-alias/scripts/run.sh').chmod(0o755)
        write(self.home / '.claude/skills/skill-a-alias/.env.example', 'EXAMPLE=1\n')
        write(self.home / '.claude/skills/skill-a-alias/notes/token.txt', 'token ' + 'ghp_' + 'A' * 36 + '\n')
        write(self.home / '.agents/rules/graphify.md', 'rule\n')
        write(self.home / '.agents/workflows/graphify.md', 'workflow\n')
        write(self.home / '.agents/.skill-lock.json', json.dumps({'skills': {'skill-b': {'source': 'example/skills', 'commit': 'abc'}}}))
        self.assertEqual(self.run_script(EXPORT, '--home', str(self.home), '--output', str(self.bundle)).returncode, 0)

    def tearDown(self):
        self.temp.cleanup()

    def run_script(self, script, *args):
        return subprocess.run([sys.executable, str(script), *args], text=True, capture_output=True)

    def manifest(self):
        return json.loads((self.bundle / 'manifest.json').read_text())

    def test_export_dedupes_excludes_sensitive_and_records_provenance(self):
        manifest = self.manifest()
        names = {item['name'] for item in manifest['skills']}
        self.assertEqual(names, {'skill-a', 'skill-b', 'plugin-skill'})
        skill_a = next(item for item in manifest['skills'] if item['name'] == 'skill-a')
        self.assertIn('.agents/skills/skill-a', skill_a['observed_paths'])
        self.assertIn('.claude/skills/skill-a', skill_a['observed_paths'])
        self.assertIn('skill-a-alias', skill_a['aliases'])
        self.assertFalse((self.bundle / 'skills/skill-a/.env').exists())
        self.assertTrue((self.bundle / 'skills/skill-a/.env.example').exists())
        self.assertIn('scripts/run.sh', str(list((self.bundle / 'skills/skill-a').rglob('*'))))
        self.assertTrue(os.access(self.bundle / 'skills/skill-a/scripts/run.sh', os.X_OK))
        self.assertIn('LICENSE.txt', skill_a['license_files'])
        self.assertTrue(any('sensitive' in item for item in skill_a.get('skipped_files', [])))
        self.assertTrue(any('secret_content:github-token' in item for item in skill_a.get('skipped_files', [])))
        self.assertFalse((self.bundle / 'skills/skill-a/notes/token.txt').exists())
        skill_b = next(item for item in manifest['skills'] if item['name'] == 'skill-b')
        self.assertEqual(skill_b['origin']['source'], 'example/skills')
        plugin = next(item for item in manifest['skills'] if item['name'] == 'plugin-skill')
        self.assertEqual(plugin['origin']['kind'], 'plugin')
        self.assertEqual(plugin['aliases'], ['plugin-link'])
        self.assertFalse((self.bundle / 'skills/coding-team').exists())
        self.assertEqual({item['source'] for item in manifest['rules']}, {'.agents/rules/graphify.md', '.agents/workflows/graphify.md'})
        self.assertEqual(len(manifest['skipped_name_conflicts']), 1)
        conflict = manifest['skipped_name_conflicts'][0]
        self.assertEqual(conflict['name'], 'skill-a')
        self.assertEqual(conflict['paths'], ['.config/opencode/skill-bundles/skill-a-variant'])

    def test_install_fresh_home_creates_links_rules_and_is_idempotent(self):
        result = self.run_script(INSTALL, '--bundle', str(self.bundle), '--home', str(self.new_home))
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(set(report['skills']['installed']), {'skill-a', 'skill-b', 'plugin-skill'})
        self.assertTrue((self.new_home / '.agents/skills/skill-a/SKILL.md').is_file())
        self.assertTrue((self.new_home / '.claude/skills/skill-a').is_symlink())
        self.assertTrue((self.new_home / '.codex/skills/skill-a').is_symlink())
        self.assertTrue((self.new_home / '.config/opencode/skills/skill-a').is_symlink())
        self.assertTrue((self.new_home / '.gemini/config/skills/skill-a').is_symlink())
        self.assertEqual((self.new_home / '.agents/rules/graphify.md').read_text(), 'rule\n')
        self.assertTrue(os.access(self.new_home / '.agents/skills/skill-a/scripts/run.sh', os.X_OK))
        again = self.run_script(INSTALL, '--bundle', str(self.bundle), '--home', str(self.new_home))
        self.assertEqual(again.returncode, 0, again.stderr)
        report = json.loads(again.stdout)
        self.assertEqual(report['skills']['installed'], [])
        self.assertEqual(set(report['skills']['already_present']), {'skill-a', 'skill-b', 'plugin-skill'})
        self.assertEqual(report['rules']['already_present'], ['.agents/rules/graphify.md', '.agents/workflows/graphify.md'])

    def test_install_preserves_conflicts_and_supports_selection(self):
        target = self.new_home / '.claude/skills/skill-b'
        write(target / 'SKILL.md', 'user content\n')
        result = self.run_script(INSTALL, '--bundle', str(self.bundle), '--home', str(self.new_home), '--skills', 'skill-b', '--skip-rules')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['skills']['conflicts'], [{'name': 'skill-b', 'path': '.claude/skills/skill-b'}])
        self.assertEqual((target / 'SKILL.md').read_text(), 'user content\n')
        self.assertTrue((self.new_home / '.agents/skills/skill-b/SKILL.md').is_file())
        self.assertFalse((self.new_home / '.agents/skills/skill-a').exists())
        self.assertFalse((self.new_home / '.agents/rules/graphify.md').exists())
        listed = self.run_script(INSTALL, '--bundle', str(self.bundle), '--list')
        self.assertEqual(listed.returncode, 0)
        self.assertIn('skill-a', json.loads(listed.stdout)['skills'])
        bad = self.run_script(INSTALL, '--bundle', str(self.bundle), '--home', str(self.new_home), '--skills', 'does-not-exist')
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn('Unknown skill', bad.stderr)

    def test_canonical_conflict_is_not_linked_into_other_harnesses(self):
        canonical = self.new_home / '.agents/skills/skill-a'
        write(canonical / 'SKILL.md', '---\nname: skill-a\ndescription: User-owned.\n---\n# Mine\n')
        result = self.run_script(INSTALL, '--bundle', str(self.bundle), '--home', str(self.new_home), '--skills', 'skill-a', '--skip-rules')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['skills']['conflicts'], [{'name': 'skill-a', 'path': '.agents/skills/skill-a'}])
        self.assertEqual(report['skills']['installed'], [])
        self.assertEqual((canonical / 'SKILL.md').read_text(), '---\nname: skill-a\ndescription: User-owned.\n---\n# Mine\n')
        for harness in ('.claude/skills', '.codex/skills', '.config/opencode/skills', '.gemini/config/skills'):
            self.assertFalse((self.new_home / harness / 'skill-a').exists(), harness)
            self.assertFalse((self.new_home / harness / 'skill-a').is_symlink(), harness)

    def test_install_refuses_tampered_bundle(self):
        skill_md = self.bundle / 'skills/skill-a/SKILL.md'
        skill_md.write_text(skill_md.read_text() + 'tampered\n')
        result = self.run_script(INSTALL, '--bundle', str(self.bundle), '--home', str(self.new_home), '--skills', 'skill-a', '--skip-rules')
        self.assertNotEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertTrue(any('integrity' in item['error'] for item in report['skills']['errors']))
        self.assertFalse((self.new_home / '.agents/skills/skill-a').exists())

    def test_dry_run_writes_nothing(self):
        result = self.run_script(INSTALL, '--bundle', str(self.bundle), '--home', str(self.new_home), '--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report['dry_run'])
        self.assertTrue(report['skills']['would_install'])
        self.assertFalse(self.new_home.exists())


if __name__ == '__main__':
    unittest.main()
