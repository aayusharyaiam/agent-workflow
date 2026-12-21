#!/usr/bin/env python3
"""Install portable skill links; preserve unrelated files. No model calls."""
import argparse
import json
from pathlib import Path
import shutil
import datetime

SOURCE = Path(__file__).resolve().parents[1]
def install(home):
    status = {}
    source = SOURCE / 'skills/coding-team'
    for relative in (
        '.agents/skills/coding-team',
        '.codex/skills/coding-team',
        '.claude/skills/coding-team',
        '.config/opencode/skills/coding-team',
        '.gemini/config/skills/coding-team',
    ):
        target = home / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() and target.resolve() == source.resolve():
            status[relative] = 'already installed'
        elif target.exists() or target.is_symlink():
            status[relative] = 'conflict preserved; manual integration required'
        else:
            target.symlink_to(source, target_is_directory=True)
            status[relative] = 'installed'
    print(json.dumps(status, indent=2))
    return status
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--home', type=Path, default=Path.home(), help='Alternate home for isolated validation')
    args = parser.parse_args()
    install(args.home)
