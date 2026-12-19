"""SHA-256 file integrity monitor with saved baselines and folder comparison."""
import argparse
import hashlib
import json
from pathlib import Path
from typing import Dict, Optional


PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_TARGET_FOLDER = PROJECT_DIR / "test_folder"
DEFAULT_BASELINE_FILE = PROJECT_DIR / "baseline.json"
CHUNK_SIZE = 4096


def hash_file(path: Path) -> Optional[str]:
    """Return the SHA-256 hex digest of a file, or None if it cannot be read."""
    hasher = hashlib.sha256()
    try:
        with path.open("rb") as file:
            while chunk := file.read(CHUNK_SIZE):
                hasher.update(chunk)
        return hasher.hexdigest()
    except OSError as error:
        print(f"[ERROR] Could not read {path}: {error}")
        return None


def build_snapshot(folder: Path) -> Dict[str, str]:
    """Build a mapping of relative POSIX file paths to SHA-256 hashes."""
    folder = Path(folder).resolve()
    if not folder.exists() or not folder.is_dir():
        raise NotADirectoryError(f"Target folder does not exist or is not a directory: {folder}")

    snapshot: Dict[str, str] = {}
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            file_hash = hash_file(path)
            if file_hash is not None:
                relative_path = path.relative_to(folder).as_posix()
                snapshot[relative_path] = file_hash
    return snapshot


def save_baseline(snapshot: Dict[str, str], baseline_file: Path) -> None:
    """Save a snapshot as readable JSON."""
    baseline_file = Path(baseline_file)
    baseline_file.parent.mkdir(parents=True, exist_ok=True)
    with baseline_file.open("w", encoding="utf-8") as file:
        json.dump(snapshot, file, indent=4, sort_keys=True)
        file.write("\n")


def load_baseline(baseline_file: Path) -> Dict[str, str]:
    """Load and validate a baseline JSON file."""
    baseline_file = Path(baseline_file)
    if not baseline_file.exists():
        raise FileNotFoundError(
            f"Baseline not found: {baseline_file}. Run the 'baseline' command first."
        )

    with baseline_file.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or not all(
        isinstance(path, str) and isinstance(digest, str)
        for path, digest in data.items()
    ):
        raise ValueError("Baseline must be a JSON object containing file paths and hash strings.")
    return data


def compare_snapshots(
    old_snapshot: Dict[str, str], current_snapshot: Dict[str, str]
) -> Dict[str, list]:
    """Return added, modified, and deleted relative paths."""
    old_paths = set(old_snapshot)
    current_paths = set(current_snapshot)

    added = sorted(current_paths - old_paths)
    deleted = sorted(old_paths - current_paths)
    modified = sorted(
        path for path in old_paths & current_paths
        if old_snapshot[path] != current_snapshot[path]
    )
    return {"added": added, "modified": modified, "deleted": deleted}


def create_baseline(folder: Path, baseline_file: Path) -> Dict[str, str]:
    snapshot = build_snapshot(folder)
    save_baseline(snapshot, baseline_file)
    print(f"Baseline saved to: {baseline_file}")
    print(f"Files recorded: {len(snapshot)}")
    return snapshot


def check_folder(folder: Path, baseline_file: Path) -> Dict[str, list]:
    old_snapshot = load_baseline(baseline_file)
    current_snapshot = build_snapshot(folder)
    changes = compare_snapshots(old_snapshot, current_snapshot)

    print("\n--- File Integrity Check ---")
    for section in ("added", "modified", "deleted"):
        print(f"\n{section.upper()} ({len(changes[section])})")
        if changes[section]:
            for path in changes[section]:
                print(f"  - {path}")
        else:
            print("  None")

    if not any(changes.values()):
        print("\nNo changes detected. Folder matches the saved baseline.")
    else:
        print("\nChanges detected. The saved baseline has not been modified.")
    return changes


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create and compare SHA-256 file integrity snapshots."
    )
    parser.add_argument(
        "command", choices=("baseline", "check"),
        help="'baseline' saves the current snapshot; 'check' compares against it."
    )
    parser.add_argument(
        "--folder", type=Path, default=DEFAULT_TARGET_FOLDER,
        help="Folder to monitor (default: test_folder beside this script)."
    )
    parser.add_argument(
        "--baseline-file", type=Path, default=DEFAULT_BASELINE_FILE,
        help="JSON baseline path (default: baseline.json beside this script)."
    )
    args = parser.parse_args()

    try:
        if args.command == "baseline":
            create_baseline(args.folder, args.baseline_file)
        else:
            check_folder(args.folder, args.baseline_file)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
