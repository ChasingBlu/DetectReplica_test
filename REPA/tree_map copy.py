import os
import sys
import time
from pathlib import Path
try:
    from tqdm import tqdm
except Exception:
    import sys

    def tqdm(iterable, desc=None, total=None, **kwargs):
        """
        Lightweight fallback for tqdm if it's not installed.
        Prints a simple progress counter to stderr when total is known.
        """
        try:
            total = total or (len(iterable) if hasattr(iterable, "__len__") else None)
        except Exception:
            total = None

        if total:
            for i, item in enumerate(iterable, 1):
                print(f"{(desc + ' ') if desc else ''}{i}/{total}", end='\r', file=sys.stderr)
                yield item
            print("", file=sys.stderr)
        else:
            for item in iterable:
                yield item
import logging

try:
    import tkinter as tk
    from tkinter import filedialog
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False

EXCLUDE_DIRS = {'.git', '__pycache__', '.venv', 'node_modules'}
WORKSPACE_MAPPER = Path.home() / "Workspace_mapper"
MAP_FILE = WORKSPACE_MAPPER / "map.md"
LOG_FILE = WORKSPACE_MAPPER / "log.md"

os.makedirs(WORKSPACE_MAPPER, exist_ok=True)
logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format='%(asctime)s %(message)s')

def log(msg):
    print(msg)
    logging.info(msg)

def prompt_directory():
    log("Prompting for target directory.")
    if sys.platform.startswith('win') and GUI_AVAILABLE:
        root = tk.Tk()
        root.withdraw()
        dir_path = filedialog.askdirectory(title="Select Target Directory")
        if dir_path:
            log(f"Selected directory via GUI: {dir_path}")
            return dir_path
    dir_path = input("Enter target directory (or leave blank for current): ").strip()
    if not dir_path:
        dir_path = os.getcwd()
    log(f"Selected directory via CLI: {dir_path}")
    return dir_path

def prompt_scan_level():
    print("Select scan level:")
    print("[1] root + level one")
    print("[2] root + 1 + 2")
    print("[3] root + 1 + 2 + 3")
    print("[4] root + 1 + 2 + 3 + 4")
    print("[5] root + 1 + 2 + 3 + 4 + 5")
    print("[D] Deep (to last level)")
    print("[F] Forensic (include .ini, hidden, system, cache files)")
    choice = input("Enter choice: ").strip().upper()
    log(f"Scan level selected: {choice}")
    if choice in {'1','2','3','4','5'}:
        return int(choice)
    elif choice == 'D':
        return None  # Deep
    elif choice == 'F':
        return 'forensic'
    else:
        print("Invalid choice, defaulting to Deep.")
        return None

def is_hidden(filepath):
    if sys.platform.startswith('win'):
        import ctypes
        FILE_ATTRIBUTE_HIDDEN = 0x02
        try:
            attrs = ctypes.windll.kernel32.GetFileAttributesW(str(filepath))
            return attrs != -1 and (attrs & FILE_ATTRIBUTE_HIDDEN)
        except Exception:
            return False
    else:
        return filepath.name.startswith('.')

def tree_map(root_path, max_depth=None, forensic=False):
    lines = []
    root_path = Path(root_path).resolve()
    log(f"Starting tree map for {root_path} with max_depth={max_depth}, forensic={forensic}")
    all_entries = []
    for dirpath, dirnames, filenames in os.walk(root_path):
        depth = len(Path(dirpath).relative_to(root_path).parts)
        if max_depth is not None and depth > max_depth:
            continue
        all_entries.append((dirpath, dirnames, filenames))
    for idx, (dirpath, dirnames, filenames) in enumerate(tqdm(all_entries, desc="Scanning directories")):
        prefix = "    " * len(Path(dirpath).relative_to(root_path).parts)
        folder = Path(dirpath).name + "/"
        lines.append(f"{prefix}{folder}")
        for fname in filenames:
            fpath = Path(dirpath) / fname
            if not forensic:
                if fname in EXCLUDE_DIRS or is_hidden(fpath):
                    continue
            if forensic:
                if fname.endswith('.ini') or is_hidden(fpath) or fname.lower() in {'system', 'cache'}:
                    lines.append(f"{prefix}    {fname}")
                else:
                    lines.append(f"{prefix}    {fname}")
            else:
                lines.append(f"{prefix}    {fname}")
    tree_str = '\n'.join(lines)
    log(f"Tree map generated for {root_path}")
    return tree_str

def export_map(tree_str):
    with open(MAP_FILE, 'w', encoding='utf-8') as f:
        f.write('# Workspace Tree Map\n\n')
        f.write('```\n')
        f.write(tree_str)
        f.write('\n```\n')
        f.write('\n---\n')
        f.write('**Legend:**\n- Folders are shown with `/`\n- Files are listed under their respective folders\n- Indentation represents folder hierarchy\n')
    log(f"Map exported to {MAP_FILE}")

def main():
    log("Daemon started.")
    target_dir = prompt_directory()
    scan_level = prompt_scan_level()
    forensic = scan_level == 'forensic'
    max_depth = None if scan_level in [None, 'forensic'] else scan_level
    tree_str = tree_map(target_dir, max_depth=max_depth, forensic=forensic)
    print("Parsing complete.")
    while True:
        print("[E] Export to Workspace_mapper/map.md")
        print("[D] Display map in CLI")
        action = input("Choose action: ").strip().upper()
        log(f"Action selected: {action}")
        if action == 'E':
            export_map(tree_str)
            print(f"Map exported to {MAP_FILE}")
        elif action == 'D':
            print(tree_str)
        else:
            print("Invalid option. Try again.")
            continue
        break
    log("Daemon finished.")

if __name__ == "__main__":
    main()
