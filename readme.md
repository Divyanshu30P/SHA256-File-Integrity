# SHA-256 File Integrity Checker

A lightweight Python utility that calculates SHA-256 cryptographic hashes for files inside a local directory, stores a JSON baseline, and detects modified, newly added, or deleted files across runs.

## Legal and Ethical Disclaimer

**Important:** Scanning, monitoring, or testing systems, networks, or directories that you do not own or do not have explicit written permission to access is illegal and unethical. This tool is built strictly for educational purposes and is configured to monitor only my own local test directory (`test_folder`).

## How It Works

1. **Binary Chunked Reading:** Files are opened in binary mode (`"rb"`) and read in `4096`-byte chunks so the script works on any file type without exhausting system memory.
2. **Cryptographic Hashing (`SHA-256`):** Each file produces a unique 64-character hexadecimal fingerprint. Due to the **avalanche effect**, changing even a single character in a file generates a completely different hash.
3. **Baseline Comparison:**
   - **First Run:** Computes hashes for all files in `test_folder` and saves them to `baseline.json`.
   - **Subsequent Runs:** Compares current file hashes against `baseline.json` and flags files as `[OK]`, `[MODIFIED]`, `[NEW FILE]`, or `[DELETED]`.
4. **Error Handling:** Gracefully catches missing or unreadable file errors (`OSError`) without crashing the scan.

## Project Structure

```text
SHA256-File-Integrity/
├── integrity_checker.py   # Main Python hashing & comparison script
├── baseline.json          # Auto-generated JSON baseline of file hashes
├── README.md              # Project documentation & ethical disclaimer
└── test_folder/           # Local directory containing sample test files
    ├── file1.txt
    ├── file2.txt
    └── ...