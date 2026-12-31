#!/usr/bin/env python3
"""Provider-neutral project bootstrap and staged README-review guard. Standard library only."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1]
POLICY = SOURCE / 'POLICY.md'
MARKER = '# ai-workflow: README review guard'


class WorkflowError(Exception):
    pass


def git(root: Path, *args: str, data: str | None = None, check: bool = True) -> str:
    result = subprocess.run(['git', '-C', str(root), *args], input=data, text=True, capture_output=True)
    if check and result.returncode:
        raise WorkflowError(result.stderr.strip() or 'Git command failed.')
    return result.stdout.strip('\n')


def settings() -> dict:
    path = Path(os.environ.get('AI_WORKFLOW_CONFIG', Path.home() / '.config/ai-workflow/config.json'))
    defaults = {
        'workspace': str(Path.home() / 'Working-ly'),
        'cheap_model': 'gpt-6-luna',
        'cheap_command': ['codex', 'exec', '--model', 'gpt-6-luna', '--sandbox', 'read-only', '--ephemeral', '--skip-git-repo-check', '--output-last-message', '{output}', '-'],
        'runner_timeout_seconds': 180,
    }
    if path.exists():
        defaults.update(json.loads(path.read_text()))
    return defaults


def repo(path: str | Path) -> Path:
    path = Path(path).resolve()
    root = git(path, 'rev-parse', '--show-toplevel')
    if not root or Path(root).resolve() != path:
        raise WorkflowError('Pass the root of a standalone Git checkout, not a parent repository or subfolder.')
    return path


def meta(root: Path) -> Path:
    path = Path(git(root, 'rev-parse', '--absolute-git-dir')) / 'agent-workflow'
    path.mkdir(exist_ok=True)
    return path


def tree(root: Path) -> str:
    return git(root, 'write-tree')


def head(root: Path) -> str:
    return git(root, 'rev-parse', '--verify', 'HEAD', check=False)


def sensitive(path: str) -> bool:
    name = Path(path).name.lower()
    return (name.startswith('.env') and not name.endswith(('.example', '.sample', '.template'))) or name in {'credentials.json', 'auth.json', 'swiggy-tokens.json', 'id_rsa', 'id_ed25519'} or name.endswith(('.pem', '.key', '.p12'))


def context(root: Path) -> tuple[str, str]:
    current = head(root)
    baseline = git(root, 'log', '-1', '--format=%H', '--', 'README.md', check=False) if current else ''
    base = baseline or git(root, 'mktree', data='')
    paths = git(root, 'diff', '--cached', '--name-only', '-z', base).split('\0')
    paths = [p for p in paths if p]
    # Deletions are allowed: removing a committed credential file is the fix, not the leak.
    staged = [p for p in git(root, 'diff', '--cached', '--name-only', '--diff-filter=d', '-z').split('\0') if p]
    if any(sensitive(p) for p in staged):
        raise WorkflowError('A credential-like file is staged. Remove it from the commit before documentation review.')
    if (root / 'README.md').exists() and not git(root, 'ls-files', '--', 'README.md'):
        raise WorkflowError('Stage the existing README before documentation review; untracked README content will not be overwritten.')
    if subprocess.run(['git', '-C', str(root), 'diff', '--quiet', '--', 'README.md']).returncode:
        raise WorkflowError('README has unstaged edits; stage or preserve them before requesting a proposal.')
    safe = [p for p in paths if not sensitive(p) and p != 'README.md']
    diff = git(root, 'diff', '--cached', '--no-ext-diff', '--no-textconv', base, '--', *safe) if safe else '(No non-README content changes.)'
    history = git(root, 'log', '--format=%h %s', f'{baseline}..HEAD' if baseline else 'HEAD', check=False) if current else '(Initial commit.)'
    readme = git(root, 'show', ':README.md', check=False)
    snapshot = tree(root)
    prompt = f'''You are the economical documentation worker for this project. Keep this role scoped to README review. Do not code, commit, push, invoke another docs worker, or run ai-workflow recursively. Output ONLY the complete replacement README.md in Markdown, starting with a heading. Do not wrap the whole document in a code fence. Update only facts supported by the supplied current README, full staged delta since the last README update, and any repository files you read. Preserve useful content. Do not invent test results; tests were not provided unless explicitly documented. If no README change is warranted, return the existing README unchanged.
Repository: {root.name}
Current HEAD: {current or '(unborn)'}
Last actual README commit: {baseline or '(none)'}
Expected staged tree: {snapshot}
Committed changes since that README update:
{history}
Current staged README:
{readme}
Full incremental staged diff since the last README update:
{diff}
'''
    if len(prompt.encode()) > 250_000:
        raise WorkflowError('Documentation context exceeds 250 KB. Use a native cheap worker to review it in focused chunks; nothing was silently truncated.')
    return prompt, snapshot


def apply_review(root: Path, proposal: Path, model: str, expected_tree: str) -> dict:
    if tree(root) != expected_tree:
        raise WorkflowError('Staging changed during README review. Review the current tree again.')
    if subprocess.run(['git', '-C', str(root), 'diff', '--quiet', '--', 'README.md']).returncode:
        raise WorkflowError('README has new unstaged edits; refusing to overwrite them.')
    text = proposal.read_text()
    if not text.lstrip().startswith('#') or text.lstrip().startswith('```'):
        raise WorkflowError('Proposal must be a complete Markdown README starting with a heading, without an outer code fence.')
    (root / 'README.md').write_text(text.rstrip() + '\n')
    git(root, 'add', '--', 'README.md')
    state = {'head': head(root), 'tree': tree(root), 'model': model, 'baseline': git(root, 'log', '-1', '--format=%H', '--', 'README.md', check=False) if head(root) else '', 'readme_sha256': hashlib.sha256((root / 'README.md').read_bytes()).hexdigest()}
    (meta(root) / 'review.json').write_text(json.dumps(state, indent=2) + '\n')
    return state


def guard(root: Path) -> None:
    path = meta(root) / 'review.json'
    if not path.exists():
        raise WorkflowError('README review is missing. Run ai-workflow docs or use the configured cheap subagent with context/apply-review before committing.')
    state = json.loads(path.read_text())
    if state.get('head') != head(root) or state.get('tree') != tree(root):
        raise WorkflowError('README review is stale for this HEAD/staged tree. Repeat the cheap-worker review.')
    if not git(root, 'show', ':README.md', check=False).strip():
        raise WorkflowError('The commit must include a non-empty README.')
    print(f"README review verified ({state['model']}).")


def docs(root: Path) -> dict:
    config = settings()
    prompt, snapshot = context(root)
    command = config.get('cheap_command')
    if not isinstance(command, list) or not command or not all(isinstance(x, str) for x in command):
        raise WorkflowError('Configure cheap_command as a JSON argument array; shell strings are not executed.')
    with tempfile.TemporaryDirectory(prefix='docs-', dir=meta(root)) as folder:
        output = Path(folder) / 'README.md'
        args = [x.replace('{output}', str(output)) for x in command]
        try:
            result = subprocess.run(args, cwd=root, input=prompt, text=True, capture_output=True, timeout=int(config['runner_timeout_seconds']))
        except (OSError, subprocess.TimeoutExpired) as error:
            raise WorkflowError(f'Cheap worker could not run ({type(error).__name__}); no expensive fallback was used.') from error
        if result.returncode:
            # Provider logs may contain credentials or large traces; keep them out of shared memory.
            raise WorkflowError(f'Cheap worker exited {result.returncode}; review provider authentication/connectivity. No commit was made.')
        if not output.exists():
            output.write_text(result.stdout)
        return apply_review(root, output, str(config['cheap_model']), snapshot)


def attach(root: Path) -> dict:
    instructions = root / 'AGENTS.md'
    block = f'\n<!-- shared-ai-workflow -->\nRead and follow the shared user workflow in `{POLICY}` before project work. It governs project location, cheap setup/README workers, Graphify/Headroom and commit/push behaviour. Preserve the project-specific instructions below.\n<!-- /shared-ai-workflow -->\n'
    if instructions.is_symlink() and instructions.resolve() == POLICY.resolve():
        instructions.unlink()  # a committed link to this computer breaks builds elsewhere
    old = instructions.read_text() if instructions.exists() else ''
    if not instructions.is_symlink() and '<!-- shared-ai-workflow -->' not in old:
        instructions.write_text(block + '\n' + old)
    for filename in ('CLAUDE.md', 'GEMINI.md'):
        adapter = root / filename
        if not adapter.exists():
            adapter.write_text('@' + str(POLICY) + '\n')
    cursor = root / '.cursor/rules/ai-workflow.mdc'
    if not cursor.exists():
        cursor.parent.mkdir(parents=True, exist_ok=True)
        cursor.write_text('---\ndescription: Shared development workflow\nalwaysApply: true\n---\nRead and follow `' + str(POLICY) + '` before project work.\n')
    copilot = root / '.github/copilot-instructions.md'
    if not copilot.exists():
        copilot.parent.mkdir(parents=True, exist_ok=True)
        copilot.write_text('Read and follow the shared user workflow at `' + str(POLICY) + '` before project work.\n')
    hooks_override = git(root, 'config', '--get', 'core.hooksPath', check=False)
    if hooks_override:
        return {'hook': 'custom-hooks-path-preserved', 'action': 'Use ai-workflow commit, or add ai-workflow guard to the existing hook system.'}
    hooks = Path(git(root, 'rev-parse', '--git-path', 'hooks'))
    if not hooks.is_absolute():
        hooks = root / hooks
    hooks.mkdir(exist_ok=True)
    target = hooks / 'pre-commit'
    if target.exists() and MARKER in target.read_text(errors='replace'):
        return {'hook': 'already-installed'}
    original = hooks / 'pre-commit.before-ai-workflow'
    if target.exists() or target.is_symlink():
        if original.exists():
            raise WorkflowError('Hook backup already exists; refusing to replace either hook.')
        target.rename(original)
    code = f'''#!/bin/sh
{MARKER}
set -eu
if [ -x {shlex.quote(str(original))} ]; then
  {shlex.quote(str(original))} "$@"
fi
exec {shlex.quote(sys.executable)} {shlex.quote(str(Path(__file__).resolve()))} guard --repo {shlex.quote(str(root))}
'''
    target.write_text(code)
    target.chmod(0o755)
    return {'hook': 'installed', 'original_preserved': original.exists()}


def setup_memory(root: Path, refresh: bool = False) -> dict:
    graphify = shutil.which('graphify')
    headroom = shutil.which('headroom')
    status = {'graphify': 'pending source index' if graphify else 'not installed', 'headroom': 'not installed'}
    rc = root / '.graphifyrc'
    if not rc.exists():
        rc.write_text('{"query_budget": 1000, "query_depth": 2}\n')
    sdk_ready = False
    if headroom:
        try:
            interpreter = Path(headroom).read_text().splitlines()[0].removeprefix('#!').strip()
            if Path(interpreter).is_file():
                sdk_ready = subprocess.run([interpreter, '-c', 'import mcp'], capture_output=True, timeout=10).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            pass
        status['headroom'] = 'CLI installed; MCP SDK missing; install headroom-ai[mcp]' if not sdk_ready else 'MCP SDK available; host connection must be verified'
    if sdk_ready:
        mcp = root / '.mcp.json'
        if not mcp.exists():
            mcp.write_text(json.dumps({'mcpServers': {'headroom': {'command': headroom, 'args': ['mcp', 'serve'], 'env': {'HEADROOM_OFFLINE': '1'}}}}, indent=2) + '\n')
        codex = root / '.codex/config.toml'
        if not codex.exists():
            codex.parent.mkdir(exist_ok=True)
            codex.write_text('[mcp_servers.headroom]\ncommand = ' + json.dumps(headroom) + '\nargs = ["mcp", "serve"]\n\n[mcp_servers.headroom.env]\nHEADROOM_OFFLINE = "1"\n')
        status['headroom'] = 'stdio configuration prepared; restart/verify the host connection'
    if refresh and graphify:
        try:
            result = subprocess.run([graphify, 'extract', str(root), '--code-only', '--no-cluster', '--max-workers', '1'], text=True, capture_output=True, timeout=120)
            (meta(root) / 'graphify.log').write_text(result.stdout + result.stderr)
            status['graphify'] = 'indexed' if result.returncode == 0 and (root / 'graphify-out/graph.json').exists() else 'not indexed; inspect local graphify.log (an empty project has no source yet)'
        except (OSError, subprocess.TimeoutExpired):
            status['graphify'] = 'refresh failed or timed out; not verified'
    status['cheap_model'] = settings()['cheap_model']
    (meta(root) / 'tooling.json').write_text(json.dumps(status, indent=2) + '\n')
    return status


def init_project(name: str) -> Path:
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', name) or name in {'.', '..'}:
        raise WorkflowError('Use one project folder name without slashes or traversal components.')
    root = Path(settings()['workspace']).expanduser().resolve() / name
    if root.exists():
        raise WorkflowError('That folder already exists. Inspect and adopt it rather than overwriting it.')
    root.mkdir(parents=True)
    git(root, 'init', '-b', 'main')
    (root / '.gitignore').write_text('node_modules/\n.venv/\n__pycache__/\ngraphify-out/\n.env\n.env.*\n!.env.example\n')
    (root / 'README.md').write_text(f'# {name}\n\nProject scaffold. Implementation and verified run/test commands will be documented as they are added.\n')
    (root / 'MEMORY.md').write_text('# Project memory\n\nScaffold created. The selected coding model owns implementation. No tests or live integrations have been verified.\n')
    attach(root)
    setup_memory(root)
    return root


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    new = commands.add_parser('init'); new.add_argument('name')
    for name in ('adopt', 'memory', 'context', 'docs', 'guard', 'apply-review', 'commit'):
        p = commands.add_parser(name); p.add_argument('--repo', default='.')
        if name == 'adopt': p.add_argument('path', nargs='?')
        if name == 'context': p.add_argument('--output', type=Path)
        if name == 'apply-review':
            p.add_argument('--proposal', type=Path, required=True); p.add_argument('--model', required=True); p.add_argument('--tree', required=True)
        if name == 'commit':
            p.add_argument('-m', '--message', required=True); p.add_argument('--push', action='store_true')
    args = parser.parse_args()
    try:
        if args.action == 'init':
            print(init_project(args.name)); return 0
        root = repo(args.path if args.action == 'adopt' and args.path else args.repo)
        if args.action == 'adopt': print(json.dumps(attach(root)))
        elif args.action == 'memory': print(json.dumps(setup_memory(root, refresh=True)))
        elif args.action == 'context':
            prompt, snapshot = context(root)
            if args.output:
                args.output.write_text(prompt); args.output.chmod(0o600)
                print(json.dumps({'context': str(args.output.resolve()), 'tree': snapshot}))
            else: print(prompt)
        elif args.action == 'docs': print(json.dumps(docs(root)))
        elif args.action == 'apply-review': print(json.dumps(apply_review(root, args.proposal, args.model, args.tree)))
        elif args.action == 'guard': guard(root)
        elif args.action == 'commit':
            docs(root); guard(root)
            subprocess.run(['git', '-C', str(root), 'commit', '-m', args.message], check=True)
            if args.push: subprocess.run(['git', '-C', str(root), 'push'], check=True)
        return 0
    except (WorkflowError, ValueError, subprocess.CalledProcessError) as error:
        print(f'ai-workflow: {error}', file=sys.stderr); return 1


if __name__ == '__main__':
    raise SystemExit(main())
