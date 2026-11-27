"""Inventory source files without importing or executing the target application."""
import argparse
import hashlib
import json
from pathlib import Path

EXCLUDED = {'.git', '.agents', '.claude', '.gemini', '.venv', 'venv', 'node_modules',
            '__pycache__', 'dist', 'build', 'vendor', 'coverage', '.pytest_cache'}
EXTENSIONS = {'.py', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.java', '.kt',
              '.cs', '.go', '.rb', '.php', '.rs', '.swift', '.scala', '.vue', '.svelte'}


def inventory(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Project root must be a directory')
    files = []
    for file in sorted(root.rglob('*')):
        relative = file.relative_to(root)
        if any(part in EXCLUDED for part in relative.parts):
            continue
        if not file.is_file() or file.is_symlink() or file.suffix not in EXTENSIONS:
            continue
        resolved = file.resolve()
        if not resolved.is_relative_to(root):
            continue
        content = file.read_bytes()
        source = content.decode('utf-8-sig')
        files.append({'path': relative.as_posix(), 'lines': len(source.splitlines()),
                      'empty': not source.strip(),
                      'sha256': hashlib.sha256(content).hexdigest()})
    return {'source_files': len(files), 'physical_lines': sum(f['lines'] for f in files),
            'files': files}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    print(json.dumps(inventory(args.root), ensure_ascii=False, indent=2))
