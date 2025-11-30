import os
from pathlib import Path

EXCLUDE_DIRS = {'.git', '__pycache__', '.venv', 'node_modules'}
MAX_DEPTH = 10  # Prevent excessive recursion


def tree_map(root_path, output_file=None, max_depth=MAX_DEPTH):
    """
    Generate a tree map of the directory structure starting from root_path.
    Optionally write to output_file.
    """
    lines = []
    root_path = Path(os.path.expanduser(root_path)).resolve()

    def walk(path, prefix='', depth=0):
        if depth > max_depth:
            lines.append(f"{prefix}... (max depth reached)")
            return
        entries = []
        try:
            entries = sorted(os.listdir(path))
        except Exception as e:
            lines.append(f"{prefix}[Error reading: {e}]")
            return
        for i, entry in enumerate(entries):
            full_path = Path(path) / entry
            connector = '└── ' if i == len(entries) - 1 else '├── '
            if full_path.is_dir():
                if entry in EXCLUDE_DIRS:
                    continue
                lines.append(f"{prefix}{connector}{entry}/")
                walk(full_path, prefix + ('    ' if i == len(entries) - 1 else '│   '), depth + 1)
            else:
                lines.append(f"{prefix}{connector}{entry}")

    lines.append(f"{root_path.name}/")
    walk(root_path)
    tree_str = '\n'.join(lines)
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('# Workspace Tree Map\n\n')
            f.write('```\n')
            f.write(tree_str)
            f.write('\n```\n')
            f.write('\n---\n')
            f.write('**Legend:**\n- Folders are shown with `/`\n- Files are listed under their respective folders\n- Indentation represents folder hierarchy\n')
    return tree_str


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate a tree map of a directory structure. Works on Windows, Linux, and macOS.")
    parser.add_argument('root', nargs='?', default='.', help='Root directory to map')
    parser.add_argument('-o', '--output', help='Output file (e.g., map.md)')
    parser.add_argument('--max-depth', type=int, default=MAX_DEPTH, help='Maximum recursion depth')
    args = parser.parse_args()
    tree_map(args.root, args.output, args.max_depth)
