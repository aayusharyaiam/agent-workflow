#!/usr/bin/env python3
"""Install bundled skills and rules without overwriting existing files."""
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
BUNDLE = SOURCE / 'portable'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import portable_common as common  # noqa: E402

HARNESS_ROOTS = {
    'claude': ('.claude/skills',),
    'codex': ('.codex/skills',),
    'opencode': ('.config/opencode/skills', '.config/opencode/skill-bundles'),
    'gemini': ('.gemini/config/skills',),
}
ALL_HARNESSES = ('agents', 'claude', 'codex', 'opencode', 'gemini')
SAFE_NAME = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')


def load_manifest(bundle: Path) -> dict:
    path = bundle / 'manifest.json'
    if not path.is_file():
        raise SystemExit('Portable bundle is missing. Run python3 scripts/export-portable.py first.')
    try:
        manifest = json.loads(path.read_text())
    except json.JSONDecodeError as error:
        raise SystemExit(f'Portable manifest is invalid JSON: {error}') from error
    if manifest.get('schema') != 1 or not isinstance(manifest.get('skills'), list) or not isinstance(manifest.get('rules'), list):
        raise SystemExit('Portable manifest has an unsupported schema.')
    return manifest


def safe_bundle_path(bundle: Path, relative: str) -> Path:
    path = (bundle / relative).resolve()
    if not path.is_relative_to(bundle.resolve()):
        raise SystemExit(f'Bundle path escapes the bundle: {relative}')
    return path


def skill_matches(target: Path, expected: str) -> bool:
    """True when target (dir or symlink to dir) already has the bundled content."""
    if target.is_symlink():
        resolved = target.resolve()
        return resolved.is_dir() and common.tree_sha256(resolved) == expected
    if target.is_dir():
        return common.tree_sha256(target) == expected
    return False


def install_canonical(source: Path, target: Path, expected: str, dry_run: bool) -> str:
    if target.is_symlink() or target.exists():
        return 'already_present' if skill_matches(target, expected) else 'conflict'
    if dry_run:
        return 'would_install'
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=f'.{target.name}.', dir=target.parent))
    try:
        staged = temp / target.name
        common.copy_skill_files(source, staged)
        if common.tree_sha256(staged) != expected:
            raise OSError('copied bundle content failed its integrity check')
        os.replace(staged, target)
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    return 'installed'


def ensure_link(canonical: Path, target: Path, expected: str, dry_run: bool) -> str:
    if target.is_symlink():
        if target.resolve() == canonical.resolve():
            return 'already_present'
        return 'already_present' if skill_matches(target, expected) else 'conflict'
    if target.exists():
        return 'already_present' if skill_matches(target, expected) else 'conflict'
    if dry_run:
        return 'would_install'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.symlink_to(canonical, target_is_directory=True)
    return 'installed'


def observed_in_harness(home: Path, observed: list[str], harness: str) -> bool:
    prefixes = tuple(prefix + '/' for prefix in HARNESS_ROOTS[harness])
    return any(
        isinstance(path, str)
        and path.startswith(prefixes)
        and ((home / path).exists() or (home / path).is_symlink())
        for path in observed
    )


def install_skills(bundle: Path, home: Path, manifest: dict, selected: list[str], harnesses: list[str], dry_run: bool) -> dict:
    entries = {item['name']: item for item in manifest['skills']}
    report = {
        'selected': len(selected),
        'installed': [],
        'already_present': [],
        'would_install': [],
        'conflicts': [],
        'errors': [],
        'links_installed': 0,
    }
    link_harnesses = [name for name in harnesses if name in HARNESS_ROOTS]
    for name in selected:
        item = entries[name]
        if not SAFE_NAME.match(name):
            report['errors'].append({'name': name, 'error': 'unsafe skill name in manifest'})
            continue
        source = safe_bundle_path(bundle, f'skills/{name}')
        if not source.is_dir():
            report['errors'].append({'name': name, 'error': 'bundle directory missing'})
            continue
        expected = item.get('sha256', '')
        if common.tree_sha256(source) != expected:
            report['errors'].append({'name': name, 'error': 'bundle integrity mismatch'})
            continue
        canonical = home / '.agents/skills' / name
        try:
            canonical_status = install_canonical(source, canonical, expected, dry_run)
        except OSError as error:
            report['errors'].append({'name': name, 'error': str(error)})
            continue
        statuses = [canonical_status]
        conflicts: list[str] = []
        if canonical_status == 'conflict':
            # Never link other harnesses to a conflicting pre-existing canonical
            # directory: it belongs to the user and may differ from the bundle.
            report['conflicts'].append({'name': name, 'path': canonical.relative_to(home).as_posix()})
            continue
        observed = item.get('observed_paths', [])
        had_error = False
        for harness in link_harnesses:
            if observed_in_harness(home, observed, harness):
                statuses.append('already_present')
                continue
            target = home / HARNESS_ROOTS[harness][0] / name
            try:
                status = ensure_link(canonical, target, expected, dry_run)
            except OSError as error:
                report['errors'].append({'name': name, 'error': f'{target.relative_to(home).as_posix()}: {error}'})
                had_error = True
                continue
            statuses.append(status)
            if status == 'installed':
                report['links_installed'] += 1
            elif status == 'conflict':
                conflicts.append(target.relative_to(home).as_posix())
        if conflicts:
            report['conflicts'].extend({'name': name, 'path': path} for path in conflicts)
        if had_error:
            continue
        if conflicts:
            continue
        if 'installed' in statuses:
            report['installed'].append(name)
        elif 'would_install' in statuses:
            report['would_install'].append(name)
        else:
            report['already_present'].append(name)
    return report


def install_rules(bundle: Path, home: Path, manifest: dict, dry_run: bool) -> dict:
    report = {'installed': [], 'already_present': [], 'conflicts': [], 'errors': []}
    for entry in manifest['rules']:
        source_rel = entry.get('source', '')
        bundle_rel = entry.get('bundle_path', '')
        if not isinstance(source_rel, str) or not source_rel.startswith(('.agents/rules/', '.agents/workflows/')):
            report['errors'].append({'source': str(source_rel), 'error': 'unsupported rule source path'})
            continue
        if not isinstance(bundle_rel, str) or not bundle_rel.startswith('rules/') or '..' in Path(source_rel).parts:
            report['errors'].append({'source': str(source_rel), 'error': 'unsupported bundle or source path'})
            continue
        bundle_file = safe_bundle_path(bundle, bundle_rel)
        if not bundle_file.is_file() or common.file_sha256(bundle_file) != entry.get('sha256'):
            report['errors'].append({'source': source_rel, 'error': 'bundle integrity mismatch'})
            continue
        target = home / source_rel
        if target.is_symlink():
            report['conflicts'].append(source_rel)
            continue
        if target.exists():
            if target.is_file() and target.read_bytes() == bundle_file.read_bytes():
                report['already_present'].append(source_rel)
            else:
                report['conflicts'].append(source_rel)
            continue
        if dry_run:
            report['would_install'] = report.get('would_install', []) + [source_rel]
            continue
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(bundle_file, target)
            report['installed'].append(source_rel)
        except OSError as error:
            report['errors'].append({'source': source_rel, 'error': str(error)})
    return report


def install(home: Path, skills: str = 'all', harnesses: str = 'all', rules: bool = True, dry_run: bool = False, bundle: Path = BUNDLE) -> dict:
    home = home.expanduser().resolve()
    bundle = bundle.expanduser().resolve()
    manifest = load_manifest(bundle)
    names = [item['name'] for item in manifest['skills']]
    if not all(isinstance(name, str) and SAFE_NAME.match(name) for name in names):
        raise SystemExit('Portable manifest contains invalid skill names.')
    if skills.strip() == 'all':
        selected = names
    elif skills.strip() == 'none':
        selected = []
    else:
        selected = [part.strip() for part in skills.split(',') if part.strip()]
        unknown = [name for name in selected if name not in names]
        if unknown:
            raise SystemExit(f'Unknown skill(s): {", ".join(unknown)}. Use --list to inspect bundled skills.')
    if harnesses.strip() == 'all':
        selected_harnesses = list(ALL_HARNESSES)
    else:
        selected_harnesses = [part.strip() for part in harnesses.split(',') if part.strip()]
        unknown = [name for name in selected_harnesses if name not in ALL_HARNESSES]
        if unknown:
            raise SystemExit(f'Unknown harness(es): {", ".join(unknown)}. Choose from {", ".join(ALL_HARNESSES)}.')
    if not dry_run:
        home.mkdir(parents=True, exist_ok=True)
    return {
        'home': str(home),
        'dry_run': dry_run,
        'harnesses': selected_harnesses,
        'bundle': str(bundle),
        'skills': install_skills(bundle, home, manifest, selected, selected_harnesses, dry_run),
        'rules': install_rules(bundle, home, manifest, dry_run) if rules else {'skipped': True},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home(), help='Alternate home for isolated validation')
    parser.add_argument('--bundle', type=Path, default=BUNDLE, help='Portable bundle directory (defaults to portable/)')
    parser.add_argument('--skills', default='all', help="'all', 'none', or comma-separated skill names")
    parser.add_argument('--harnesses', default='all', help="'all' or comma-separated: agents,claude,codex,opencode,gemini")
    parser.add_argument('--skip-rules', action='store_true', help='Do not install bundled .agents rules/workflows')
    parser.add_argument('--list', action='store_true', dest='list_skills', help='List bundled skill names and exit')
    parser.add_argument('--dry-run', action='store_true', help='Report intended changes without writing')
    args = parser.parse_args()
    if args.list_skills:
        manifest = load_manifest(args.bundle.expanduser().resolve())
        print(json.dumps({'skills': [item['name'] for item in manifest['skills']]}, indent=2))
        return
    report = install(
        args.home,
        skills=args.skills,
        harnesses=args.harnesses,
        rules=not args.skip_rules,
        dry_run=args.dry_run,
        bundle=args.bundle,
    )
    print(json.dumps(report, indent=2))
    has_errors = bool(report['skills']['errors'] or (isinstance(report['rules'], dict) and report['rules'].get('errors')))
    if has_errors:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
