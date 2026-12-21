#!/usr/bin/env python3
"""Explicitly synchronize the reviewed bundle, backing up different local editions."""
import argparse
from pathlib import Path
import datetime
import importlib.util
import json
import shutil
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import portable_common as common
spec = importlib.util.spec_from_file_location('installer', Path(__file__).with_name('install-portable.py'))
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
def sync(home, apply=False):
    manifest = installer.load_manifest(installer.BUNDLE)
    backup = home / '.config/ai-workflow/backups' / datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    changed = []
    # Verify the entire bundle before changing any installed path.
    for item in manifest['skills']:
        if common.tree_sha256(installer.BUNDLE / 'skills' / item['name']) != item['sha256']:
            raise SystemExit('Bundle integrity mismatch: ' + item['name'])
    for item in manifest['skills']:
        name = item['name']; canonical = home / '.agents/skills' / name
        targets = [canonical] + [home / root / name for roots in installer.HARNESS_ROOTS.values() for root in roots]
        for relative in item.get('observed_paths', []):
            candidate = home / relative
            if '..' not in Path(relative).parts and not Path(relative).is_absolute() and candidate not in targets and (candidate.exists() or candidate.is_symlink()):
                targets.append(candidate)
        for target in targets:
            if target.is_symlink() or target.exists():
                correct = (not target.is_symlink() and target == canonical and installer.skill_matches(target,item['sha256'])) or (target != canonical and target.is_symlink() and target.resolve() == canonical.resolve())
                if correct: continue
                changed.append(str(target.relative_to(home)))
                if apply:
                    dest = backup / target.relative_to(home);dest.parent.mkdir(parents=True,exist_ok=True)
                    shutil.move(str(target),str(dest))
    report = installer.install(home, dry_run=not apply)
    if apply:
        for item in manifest['skills']:
            canonical = home / '.agents/skills' / item['name']
            for relative in item.get('observed_paths', []):
                if '..' in Path(relative).parts or Path(relative).is_absolute(): continue
                target = home / relative
                if str(target.relative_to(home)) in changed and target != canonical and not target.exists() and not target.is_symlink():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.symlink_to(canonical, target_is_directory=True)
    return {'apply':apply,'backed_up_or_planned':changed,'backup':str(backup) if changed else None,'installation':report}
if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--home',type=Path,default=Path.home());parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    print(json.dumps(sync(args.home.expanduser().resolve(),args.apply),indent=2))
