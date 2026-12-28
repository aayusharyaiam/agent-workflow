#!/usr/bin/env python3
"""Install shared instructions without replacing existing rules or global Git hooks."""
import json
import os
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[1]
POLICY = SOURCE / 'POLICY.md'
HOME_DIR = Path.home()
START = '<!-- common-ai-workflow -->'
END = '<!-- /common-ai-workflow -->'


def append_managed(path: Path, content: str, link: bool = True) -> str:
    """Add the managed pointer. Use link=False inside repositories: a committed link to a
    file on this computer is broken everywhere else and stops hosted builds."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not link and path.is_symlink() and path.resolve() == POLICY.resolve():
        path.unlink()
    if path.is_symlink():
        if path.resolve() == POLICY.resolve():
            return 'already linked'
        return 'existing symlink preserved; manual integration needed'
    old = path.read_text() if path.exists() else ''
    block = f'{START}\n{content}\n{END}'
    if START in old and END in old:
        before, tail = old.split(START, 1)
        _, after = tail.split(END, 1)
        path.write_text(before + block + after)
    elif old:
        path.write_text(old.rstrip() + '\n\n' + block + '\n')
    elif link:
        path.symlink_to(POLICY)
    else:
        path.write_text(block + '\n')
        return 'installed'
    return 'installed; existing content preserved' if old else 'linked to shared policy'


def main() -> None:
    sys.path.insert(0, str(SOURCE / 'scripts'))
    import importlib.util
    spec = importlib.util.spec_from_file_location('workflow', SOURCE / 'scripts/ai-workflow.py')
    workflow = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(workflow)
    config_dir = HOME_DIR / '.config/ai-workflow'
    config_dir.mkdir(parents=True, exist_ok=True)
    config = config_dir / 'config.json'
    if not config.exists():
        config.write_text(json.dumps(workflow.settings(), indent=2) + '\n')
    binary = HOME_DIR / '.local/bin/ai-workflow'
    binary.parent.mkdir(parents=True, exist_ok=True)
    if not binary.exists() and not binary.is_symlink():
        binary.symlink_to(SOURCE / 'scripts/ai-workflow.py')
    elif binary.resolve() != (SOURCE / 'scripts/ai-workflow.py').resolve():
        raise SystemExit('An unrelated ai-workflow command exists; it was not overwritten.')
    paths = {
        'generic': HOME_DIR / 'AGENTS.md',
        'workspace': HOME_DIR / 'Working-ly/AGENTS.md',
        'codex': HOME_DIR / '.codex/AGENTS.md',
        'claude': HOME_DIR / '.claude/CLAUDE.md',
        'gemini': HOME_DIR / '.gemini/GEMINI.md',
        'opencode': HOME_DIR / '.config/opencode/AGENTS.md',
        'copilot-cli': HOME_DIR / '.copilot/copilot-instructions.md',
    }
    status = {}
    for name, path in paths.items():
        try:
            content = f'@{POLICY}' if name in {'claude', 'gemini'} else f'Read and follow the full shared user policy at `{POLICY}` before doing project work.'
            status[name] = append_managed(path, content)
        except OSError as error:
            status[name] = f'not installed: {error.strerror}; project instructions are the fallback'
    # Codex starts at each Git root, so sibling repos need their own small pointer too.
    # Do not install hooks or alter application files in these existing repositories.
    shown = f'~/{POLICY.relative_to(HOME_DIR)}' if POLICY.is_relative_to(HOME_DIR) else str(POLICY)
    projects = 0
    for root in sorted((HOME_DIR / 'Working-ly').iterdir()):
        if root.resolve() == SOURCE:
            continue
        if root.is_dir() and (root / '.git').exists():
            try:
                append_managed(root / 'AGENTS.md', f'Read and follow the full shared user policy at `{shown}`. Preserve this repository\'s specific instructions.', link=False)
                projects += 1
            except OSError as error:
                status[str(root)] = f'project pointer not installed: {error.strerror}'
    status['existing_project_pointers'] = projects
    status['global_git_hooks_changed'] = False
    (config_dir / 'installation.json').write_text(json.dumps(status, indent=2) + '\n')
    print(json.dumps(status, indent=2))


if __name__ == '__main__':
    main()
