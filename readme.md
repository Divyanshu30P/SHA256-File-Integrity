# SHA-256 File Integrity Checker

A beginner-friendly Python file integrity monitor. It creates a baseline of SHA-256 hashes for files in a folder and compares later snapshots to identify added, modified, and deleted files.

## Week 2 features

- Recursively scans the target folder, including subfolders.
- Saves file paths and SHA-256 hashes in `baseline.json`.
- Uses relative paths, so the project can be moved.
- Provides separate `baseline` and `check` commands.
- Reports added, modified, and deleted files separately.
- Includes automated tests using `pytest` and temporary directories.

## Project structure

```text
SHA256-File-Integrity/
├── hash_checker.py
├── baseline.json
├── README.md
├── requirements.txt
├── test_folder/
│   ├── file1.txt
│   ├── file2.txt
│   └── subfolder/
│       └── nested_file.txt
└── tests/
    └── test_hash_checker.py
```

## Requirements

- Python 3.8 or newer
- pytest (for running tests)

Install the test dependency:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run commands from the project directory.

### 1. Create or refresh the baseline

```bash
python hash_checker.py baseline
```

This scans `test_folder` recursively and saves the snapshot to `baseline.json`.

### 2. Check for changes

```bash
python hash_checker.py check
```

The report has separate sections for:

- **Added:** files that are present now but were not in the baseline.
- **Modified:** files whose SHA-256 hash differs from the baseline.
- **Deleted:** files that were in the baseline but are no longer present.

The `check` command does not automatically update the baseline. This lets you compare future checks against the same saved snapshot. Run `baseline` again when you intentionally want to accept the current folder as the new baseline.

### Optional: choose another folder or baseline file

```bash
python hash_checker.py baseline --folder path/to/folder --baseline-file path/to/baseline.json
python hash_checker.py check --folder path/to/folder --baseline-file path/to/baseline.json
```

## Testing

Run all automated tests:

```bash
python -m pytest -v
```

The tests use pytest's `tmp_path` fixture, so they create temporary test folders and do not alter your real `test_folder` or `baseline.json`.

## Manual test

1. Run `python hash_checker.py baseline`.
2. Run `python hash_checker.py check` without changing anything. All three sections should show `None`.
3. Add a new text file inside `test_folder`.
4. Edit the contents of an existing file.
5. Delete another file.
6. Run `python hash_checker.py check` again. The three changes should appear in their respective sections.

Use your own test files in `test_folder` for this exercise.

## Legal and ethical note

Use this tool only on files and folders you own or have explicit permission to monitor. This project is for educational purposes and is not intended for unauthorized access or monitoring.
