#!/usr/bin/env python3
"""Export installed agent skills and rules into a portable, reviewable bundle."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = SOURCE / 'portable'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import portable_common as common  # noqa: E402

# Precedence: canonical shared store first, then harness-specific roots, then
# plugin/synced snapshots. Lower number wins when names conflict.
OBSERVE_ROOTS = (
    ('.agents/skills', 'agents', 10, False),
    ('.claude/skills', 'claude', 20, False),
    ('.config/opencode/skills', 'opencode', 30, False),
    ('.gemini/config/skills', 'gemini', 35, False),
    ('.config/opencode/skill-bundles', 'opencode-bundle', 40, False),
    ('.codex/skills', 'codex', 50, False),
    ('.claude/skills/synced', 'claude-synced', 60, True),
)

CATEGORY = {
    'agents': 'agents',
    'claude': 'claude',
    'opencode': 'opencode',
    'opencode-bundle': 'opencode',
    'gemini': 'gemini',
    'codex': 'codex',
    'claude-synced': 'claude',
}


def frontmatter_name(skill_md: Path) -> str:
    try:
        lines = skill_md.read_text(encoding='utf-8', errors='ignore').splitlines()
    except OSError:
        return ''
    if not lines or lines[0].strip() != '---':
        return ''
    for line in lines[1:]:
        if line.strip() == '---':
            break
        match = re.match(r'^name:\s*(.+?)\s*$', line)
        if match:
            return match.group(1).strip().strip('"\'')
    return ''


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def relative_to_home(path: Path, home: Path) -> str:
    try:
        return path.relative_to(home).as_posix()
    except ValueError:
        return str(path)


def discover(home: Path, broken: list[str]) -> dict:
    by_real: dict[str, dict] = {}
    for rel_root, label, precedence, nested in OBSERVE_ROOTS:
        root = home / rel_root
        if not root.is_dir():
            continue
        candidates: list[Path] = []
        if nested:
            for sub in sorted(root.iterdir()):
                if sub.name.startswith('.') or not sub.is_dir() or sub.is_symlink():
                    continue
                for child in sorted(sub.iterdir()):
                    if child.name.startswith('.') or not (child.is_dir() or child.is_symlink()):
                        continue
                    candidates.append(child)
        else:
            for child in sorted(root.iterdir()):
                if child.name.startswith('.') or not (child.is_dir() or child.is_symlink()):
                    continue
                candidates.append(child)
        for candidate in candidates:
            if candidate.name == 'coding-team':
                continue
            rel_candidate = candidate.relative_to(home).as_posix()
            if not (candidate / 'SKILL.md').is_file():
                if candidate.is_symlink() and not candidate.exists():
                    broken.append(rel_candidate)
                continue
            real = candidate.resolve()
            if not real.is_dir() or real == (SOURCE / 'skills/coding-team').resolve():
                continue
            if not real.is_relative_to(home):
                broken.append(f'{rel_candidate} (resolves outside home; not bundled)')
                continue
            name = common.normalize_name(frontmatter_name(real / 'SKILL.md') or candidate.name, candidate.name)
            observation = {
                'path': rel_candidate,
                'precedence': precedence,
                'root': label,
                'name': name,
                'dir_name': candidate.name,
                'harness': CATEGORY[label],
            }
            entry = by_real.setdefault(str(real), {
                'real': real,
                'real_rel': relative_to_home(real, home),
                'observations': [],
            })
            entry['observations'].append(observation)
    for entry in by_real.values():
        entry['files'], entry['skipped'] = common.iter_skill_files(entry['real'])
        entry['digest'] = common.tree_sha256(entry['real'])
        entry['bytes'] = sum(path.stat().st_size for path in entry['files'])
    return by_real


def build_groups(by_real: dict) -> list[dict]:
    by_digest: dict[str, list[dict]] = {}
    for entry in by_real.values():
        by_digest.setdefault(entry['digest'], []).append(entry)
    groups: list[dict] = []
    for digest, entries in by_digest.items():
        observations = sorted(
            (obs for entry in entries for obs in entry['observations']),
            key=lambda obs: (obs['precedence'], obs['path']),
        )
        primary_obs = observations[0]
        primary_entry = next(
            entry for entry in entries
            if any(obs is primary_obs for obs in entry['observations'])
        )
        name = primary_obs['name']
        dir_names = sorted({obs['dir_name'] for obs in observations})
        observed_paths = sorted({obs['path'] for obs in observations})
        harnesses = sorted({obs['harness'] for obs in observations})
        skipped = sorted({
            f'{entry["real_rel"]}: {reason} {path}'
            for entry in entries for reason, path in entry['skipped']
        })
        groups.append({
            'name': name,
            'digest': digest,
            'primary_obs': primary_obs,
            'primary_entry': primary_entry,
            'entries': entries,
            'observations': observations,
            'observed_paths': observed_paths,
            'aliases': [item for item in dir_names if item != name and common.SAFE_NAME.match(item)],
            'harnesses': harnesses,
            'skipped': skipped,
            'files': len(primary_entry['files']),
            'bytes': primary_entry['bytes'],
        })
    groups.sort(key=lambda group: (group['primary_obs']['precedence'], group['primary_obs']['path'], group['name']))
    return groups


def origin_for(group: dict, home: Path, lock_skills: dict, synced_meta: dict) -> dict:
    name = group['name']
    if name in lock_skills and isinstance(lock_skills[name], dict):
        source = lock_skills[name]
        origin = {'kind': 'skill-lock'}
        for key in ('source', 'sourceType', 'sourceUrl', 'commit', 'skillPath', 'skillFolderHash'):
            if key in source:
                origin[key] = source[key]
        return origin
    real_rels = sorted({entry['real_rel'] for entry in group['entries']})
    synced = [rel for rel in real_rels if rel.startswith('.claude/skills/synced/')]
    plugin = [
        rel for rel in real_rels
        if '/plugins/' in f'/{rel}/' or rel.startswith(('.gemini/config/plugins/', '.claude/plugins/', '.codex/plugins/'))
    ]
    bundle = [rel for rel in real_rels if rel.startswith('.config/opencode/skill-bundles/')]
    # Prefer original provenance over canonical copies installed under
    # ~/.agents/skills, so re-exporting after an install keeps useful origins.
    if synced:
        return {
            'kind': 'claude-synced',
            'path': synced[0],
            'upstream': synced_meta.get(name, {}).get('source', ''),
        }
    if plugin:
        return {'kind': 'plugin', 'path': plugin[0]}
    if bundle:
        return {'kind': 'opencode-bundle', 'path': bundle[0]}
    return {'kind': 'local', 'path': group['primary_entry']['real_rel']}


def export(home: Path, output: Path) -> dict:
    home = home.expanduser().resolve()
    output = output.expanduser().resolve()
    if not home.is_dir():
        raise SystemExit(f'Home directory not found: {home}')
    if output == home or output == Path(output.anchor):
        raise SystemExit('Refusing to export into the home directory or filesystem root.')
    for rel_root, *_ in OBSERVE_ROOTS:
        root = (home / rel_root).resolve()
        if output == root or root in output.parents:
            raise SystemExit(f'Refusing to export inside an observed skill root: {root}')
    lock = load_json(home / '.agents/.skill-lock.json')
    lock_skills = lock.get('skills', {}) if isinstance(lock.get('skills'), dict) else {}
    synced_meta = {}
    for sync_root in sorted((home / '.claude/skills/synced').glob('*/manifest.json')):
        meta = load_json(sync_root)
        for item in meta.get('skills', []) if isinstance(meta.get('skills'), list) else []:
            if isinstance(item, dict) and isinstance(item.get('name'), str):
                synced_meta[item['name']] = item

    broken: list[str] = []
    by_real = discover(home, broken)
    groups = build_groups(by_real)
    chosen: dict[str, dict] = {}
    skipped_variants: list[dict] = []
    for group in groups:
        name = group['name']
        if name in chosen:
            skipped_variants.append({
                'name': name,
                'reason': 'same skill name with different content; lower-precedence variant not bundled',
                'paths': group['observed_paths'],
                'sha256': group['digest'],
            })
            continue
        chosen[name] = group

    output.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix='.portable-export-', dir=output.parent))
    manifest_skills: list[dict] = []
    manifest_rules: list[dict] = []
    total_files = 0
    total_bytes = 0
    try:
        (temp / 'skills').mkdir()
        for name in sorted(chosen):
            group = chosen[name]
            destination = temp / 'skills' / name
            files, size = common.copy_skill_files(group['primary_entry']['real'], destination)
            if files != group['files'] or common.tree_sha256(destination) != group['digest']:
                raise SystemExit(f'Export integrity check failed for skill: {name}')
            license_files = sorted(
                path.relative_to(group['primary_entry']['real']).as_posix()
                for path in group['primary_entry']['files']
                if 'license' in path.name.lower() or 'copying' in path.name.lower() or 'notice' in path.name.lower()
            )
            manifest_skills.append({
                'name': name,
                'source': group['primary_obs']['path'],
                'resolved_source': group['primary_entry']['real_rel'],
                'observed_paths': group['observed_paths'],
                'harnesses': group['harnesses'],
                'aliases': group['aliases'],
                'origin': origin_for(group, home, lock_skills, synced_meta),
                'license_files': license_files,
                'files': files,
                'bytes': size,
                'sha256': group['digest'],
                **({'skipped_files': group['skipped']} if group['skipped'] else {}),
            })
            total_files += files
            total_bytes += size
        (temp / 'rules').mkdir()
        skipped_rules: list[dict] = []
        for sub in ('rules', 'workflows'):
            root = home / '.agents' / sub
            if not root.is_dir():
                continue
            for path in sorted(root.rglob('*')):
                if not path.is_file() or path.is_symlink():
                    continue
                rel = path.relative_to(root)
                if any(part in common.SKIP_DIRS for part in rel.parts) or path.name in common.SKIP_NAMES:
                    continue
                if common.sensitive(path) or common.secret_content_match(path):
                    skipped_rules.append({
                        'source': f'.agents/{sub}/{rel.as_posix()}',
                        'reason': 'sensitive filename' if common.sensitive(path) else f"secret content: {common.secret_content_match(path)}",
                    })
                    continue
                target = temp / 'rules/agents' / sub / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
                manifest_rules.append({
                    'source': f'.agents/{sub}/{rel.as_posix()}',
                    'bundle_path': f'rules/agents/{sub}/{rel.as_posix()}',
                    'sha256': common.file_sha256(path),
                })
                total_files += 1
                total_bytes += path.stat().st_size
        manifest = {
            'schema': 1,
            'generated_by': 'scripts/export-portable.py',
            'skill_roots': [f'{rel_root} ({label})' for rel_root, label, *_ in OBSERVE_ROOTS],
            'skills': manifest_skills,
            'rules': manifest_rules,
            'skipped_rule_files': skipped_rules,
            'skipped_name_conflicts': sorted(skipped_variants, key=lambda item: (item['name'], item['sha256'])),
            'skipped_broken_or_external': sorted(broken),
        }
        (temp / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
        output.mkdir(parents=True, exist_ok=True)
        for name in ('skills', 'rules'):
            target = output / name
            if target.is_symlink() or target.is_file():
                target.unlink()
            elif target.is_dir():
                shutil.rmtree(target)
            os.replace(temp / name, target)
        os.replace(temp / 'manifest.json', output / 'manifest.json')
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    return {
        'output': str(output),
        'skills': len(manifest_skills),
        'rules': len(manifest_rules),
        'files': total_files,
        'bytes': total_bytes,
        'skipped_name_conflicts': len(skipped_variants),
        'skipped_broken_or_external': sorted(broken),
        'skipped_files': sum(len(item.get('skipped_files', [])) for item in manifest_skills),
        'skipped_rule_files': len(skipped_rules),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home(), help='Alternate home for isolated validation')
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT, help='Bundle output directory')
    args = parser.parse_args()
    print(json.dumps(export(args.home, args.output), indent=2))


if __name__ == '__main__':
    main()
