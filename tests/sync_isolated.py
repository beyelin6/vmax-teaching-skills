"""Isolated Windows integration tests for the actual Codex sync script."""
import json, os, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name == 'nt', 'Windows robocopy required')
class SyncTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.repo = self.root / 'repo'
        self.dest = self.root / 'destination'
        self.name = 'vmax-teaching-skills'
        self.src = self.repo / 'skills' / self.name
        self.dst = self.dest / self.name
        self.src.mkdir(parents=True)
        shutil.copyfile(ROOT / 'skills' / self.name / 'SKILL.md', self.src / 'SKILL.md')
        (self.src / 'ref.txt').write_text('v1')
        self.git('init', '-b', 'main')
        self.commit()

    def git(self, *args):
        subprocess.run(['git', '-c', 'user.name=Fixture', '-c', 'user.email=test@localhost', *args],
                       cwd=self.repo, check=True, capture_output=True)

    def commit(self):
        self.git('add', '.')
        self.git('commit', '-m', 'fixture')

    def sync(self, ok=True, flags=()):
        result = subprocess.run(['pwsh', '-NoProfile', '-File', str(ROOT / 'scripts/sync_codex_skills.ps1'),
                                 '-RepoUrl', str(self.repo), '-CodexSkillsDir', str(self.dest),
                                 '-CacheDir', str(self.root / 'cache'), *flags], capture_output=True, timeout=90)
        self.assertEqual(result.returncode == 0, ok, result.stderr[-350:])
        if not ok:
            self.assertIn(b'CONFLICT', result.stderr)
        return result.stdout

    def test_dry_run_and_explicit_backup(self):
        self.dst.mkdir(parents=True)
        (self.dst / 'SKILL.md').write_text('custom')
        self.assertIn(b'skipped_custom', self.sync(flags=['-DryRun']))
        self.assertEqual((self.dst / 'SKILL.md').read_text(), 'custom')
        self.sync(flags=['-Force'])
        backups = list(self.root.glob(self.name+'.saved-*'))
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0]/'SKILL.md').read_text(), 'custom')
        self.assertEqual((self.dst / 'ref.txt').read_text(), 'v1')

    def test_unmanaged_same_name(self):
        self.dst.mkdir(parents=True)
        (self.dst / 'SKILL.md').write_text('custom')
        self.sync(False)
        self.assertEqual((self.dst / 'SKILL.md').read_text(), 'custom')

    def legacy_manifest(self):
        self.sync()
        manifest = self.dest / '.vmax-managed-skills.json'
        data = json.loads(manifest.read_text(encoding='utf-8-sig'))
        for entry in data['skills']:
            entry.pop('tree_sha256')
            entry.pop('skill_sha256')
        manifest.write_text(json.dumps(data), encoding='utf8')
        (self.src / 'ref.txt').write_text('v2')
        self.commit()
        return manifest

    def test_legacy_upgrade_from_verified_commit(self):
        manifest = self.legacy_manifest()
        self.sync()
        self.assertEqual((self.dst/'ref.txt').read_text(), 'v2')
        record = json.loads(manifest.read_text(encoding='utf-8-sig'))['skills'][0]
        self.assertEqual(len(record['tree_sha256']), 64)

    def test_legacy_custom_reference_is_not_replaced(self):
        self.legacy_manifest()
        (self.dst/'ref.txt').write_text('local edit')
        self.sync(False)
        self.assertEqual((self.dst/'ref.txt').read_text(), 'local edit')

    def test_legacy_unknown_commit(self):
        manifest = self.legacy_manifest()
        data = json.loads(manifest.read_text(encoding='utf-8-sig'))
        data.pop('source_commit')
        manifest.write_text(json.dumps(data), encoding='utf8')
        self.sync(False)
        self.assertEqual((self.dst/'ref.txt').read_text(), 'v1')

    def test_duplicate_source_declaration(self):
        shutil.copytree(self.src, self.src.parent / 'wrong-folder')
        self.commit()
        self.sync(False)
        self.assertFalse(self.dst.exists())

    def test_update_then_preserve_local_edit(self):
        self.sync()
        (self.src / 'ref.txt').write_text('v2')
        self.commit()
        self.sync()
        self.assertEqual((self.dst / 'ref.txt').read_text(), 'v2')
        (self.dst / 'ref.txt').write_text('custom')
        self.sync(False)
        self.assertEqual((self.dst / 'ref.txt').read_text(), 'custom')

    def test_existing_backup(self):
        self.sync()
        backup = self.dst.with_suffix('.previous')
        backup.mkdir()
        (backup / 'mine.txt').write_text('mine')
        self.sync(False)
        self.assertTrue((backup / 'mine.txt').is_file())

    def test_full_inventory_and_unrelated_skill(self):
        shutil.copytree(ROOT / 'skills', self.repo / 'skills', dirs_exist_ok=True)
        self.commit()
        custom = self.dest / 'personal' / 'SKILL.md'
        custom.parent.mkdir(parents=True)
        custom.write_text('mine')
        self.sync()
        manifest = json.loads((self.dest / '.vmax-managed-skills.json').read_text(encoding='utf-8-sig'))
        names = {p.parent.name for p in (ROOT/'skills').glob('*/SKILL.md')}
        self.assertEqual({item['name'] for item in manifest['skills']}, names)
        self.assertEqual(len(names), manifest['skill_count'])
        self.assertEqual(custom.read_text(), 'mine')
        self.assertNotIn('vmax-teaching-skills-chatgpt-work', names)
        self.assertEqual((self.dst/'SKILL.md').read_text(encoding='utf8'),
                         (self.src/'SKILL.md').read_text(encoding='utf8'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
