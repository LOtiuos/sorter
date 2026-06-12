"""
Folder Organiser Agent
Sorts your Documents and Downloads into neat subfolders.
Usage:
  python organise_folders.py           # actually moves files
  python organise_folders.py --dry-run # preview only, nothing moves
"""

import os
import shutil
import sys
import platform
from pathlib import Path
from datetime import datetime

CATEGORIES = {
    "Images":     {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg",
                   ".webp", ".heic", ".heif", ".tiff", ".tif", ".ico"},
    "Documents":  {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt",
                   ".pptx", ".txt", ".csv", ".odt", ".ods", ".odp",
                   ".rtf", ".md", ".pages", ".numbers", ".key"},
    "Code":       {".py", ".js", ".ts", ".html", ".htm", ".css",
                   ".java", ".c", ".cpp", ".h", ".cs", ".php",
                   ".rb", ".go", ".rs", ".swift", ".kt", ".sh",
                   ".bash", ".zsh", ".json", ".xml", ".yaml", ".yml",
                   ".toml", ".ini", ".cfg", ".env", ".sql"},
    "Videos":     {".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv",
                   ".webm", ".m4v", ".3gp", ".ogv"},
    "Audio":      {".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg",
                   ".wma", ".opus", ".aiff"},
    "Archives":   {".zip", ".rar", ".tar", ".gz", ".7z", ".bz2",
                   ".xz", ".tgz"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".rpm"},
    "Misc":       set(),
}

def get_category(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if category == "Misc":
            continue
        if ext in extensions:
            return category
    return "Misc"

def get_default_folders() -> list:
    home = Path.home()
    # Simple, reliable approach for all platforms
    docs = home / "Documents"
    downloads = home / "Downloads"
    return [p for p in [docs, downloads] if p.exists()]

def organise_folder(folder: Path, dry_run: bool, log_lines: list) -> dict:
    stats = {"moved": 0, "skipped": 0, "errors": 0}
    print(f"\n{'[DRY RUN] ' if dry_run else ''}Scanning: {folder}")
    log_lines.append(f"\n=== {'[DRY RUN] ' if dry_run else ''}Folder: {folder} ===")

    items = [
        p for p in folder.iterdir()
        if p.is_file() and p.name not in (".DS_Store", "Thumbs.db", "desktop.ini")
    ]

    if not items:
        msg = "  No loose files found."
        print(msg); log_lines.append(msg)
        return stats

    for file_path in sorted(items):
        category = get_category(file_path)
        dest_dir = folder / category
        dest_file = dest_dir / file_path.name

        if dest_file.exists() and not dry_run:
            stem = file_path.stem
            suffix = file_path.suffix
            counter = 1
            while dest_file.exists():
                dest_file = dest_dir / f"{stem}_{counter}{suffix}"
                counter += 1

        action = f"  {'WOULD MOVE' if dry_run else 'MOVING'}: {file_path.name}  ->  {category}/"
        if dest_file.name != file_path.name:
            action += f" (renamed to {dest_file.name})"
        print(action)
        log_lines.append(action)

        if not dry_run:
            try:
                dest_dir.mkdir(exist_ok=True)
                shutil.move(str(file_path), str(dest_file))
                stats["moved"] += 1
            except Exception as e:
                err = f"  ERROR moving {file_path.name}: {e}"
                print(err); log_lines.append(err)
                stats["errors"] += 1
        else:
            stats["moved"] += 1

    return stats

def main():
    dry_run = "--dry-run" in sys.argv or "-n" in sys.argv
    folders = get_default_folders()

    if not folders:
        print("Could not find Documents or Downloads folder.")
        print(f"Looked in: {Path.home()}")
        sys.exit(1)

    print("=" * 60)
    print(" FOLDER ORGANISER AGENT")
    if dry_run:
        print(" MODE: DRY RUN - nothing will be moved")
    else:
        print(" MODE: LIVE - files will be moved")
    print("=" * 60)
    print(f"Folders to organise: {', '.join(str(f) for f in folders)}")

    log_lines = [
        "FOLDER ORGANISER LOG",
        f"Run at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Mode: {'DRY RUN' if dry_run else 'LIVE'}",
    ]

    total_moved = total_errors = 0
    for folder in folders:
        stats = organise_folder(folder, dry_run, log_lines)
        total_moved += stats["moved"]
        total_errors += stats["errors"]

    summary = [
        "",
        "=" * 60,
        f"{'[DRY RUN] ' if dry_run else ''}DONE",
        f"  Files {'that would be moved' if dry_run else 'moved'}: {total_moved}",
        f"  Errors: {total_errors}",
        "=" * 60,
    ]
    for line in summary:
        print(line)
        log_lines.append(line)

    desktop = Path.home() / "Desktop"
    desktop.mkdir(exist_ok=True)
    log_path = desktop / "organise_log.txt"
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))
    print(f"\nLog saved to: {log_path}")

if __name__ == "__main__":
    main()
