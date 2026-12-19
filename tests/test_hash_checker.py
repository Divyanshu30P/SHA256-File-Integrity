import json

import pytest

from hash_checker import (
    build_snapshot,
    compare_snapshots,
    create_baseline,
    load_baseline,
    save_baseline,
)


def test_build_snapshot_hashes_files(tmp_path):
    folder = tmp_path / "sample"
    folder.mkdir()
    (folder / "hello.txt").write_text("hello", encoding="utf-8")

    snapshot = build_snapshot(folder)

    assert list(snapshot) == ["hello.txt"]
    assert len(snapshot["hello.txt"]) == 64


def test_build_snapshot_includes_subfolders(tmp_path):
    folder = tmp_path / "sample"
    nested = folder / "one" / "two"
    nested.mkdir(parents=True)
    (nested / "note.txt").write_text("nested", encoding="utf-8")

    snapshot = build_snapshot(folder)

    assert "one/two/note.txt" in snapshot


def test_unchanged_snapshot_has_no_changes():
    snapshot = {"a.txt": "abc", "nested/b.txt": "def"}

    changes = compare_snapshots(snapshot, snapshot.copy())

    assert changes == {"added": [], "modified": [], "deleted": []}


def test_added_file_is_detected():
    old = {"a.txt": "abc"}
    current = {"a.txt": "abc", "new.txt": "xyz"}

    changes = compare_snapshots(old, current)

    assert changes["added"] == ["new.txt"]


def test_modified_file_is_detected():
    old = {"a.txt": "old-hash"}
    current = {"a.txt": "new-hash"}

    changes = compare_snapshots(old, current)

    assert changes["modified"] == ["a.txt"]


def test_deleted_file_is_detected():
    old = {"a.txt": "abc", "gone.txt": "xyz"}
    current = {"a.txt": "abc"}

    changes = compare_snapshots(old, current)

    assert changes["deleted"] == ["gone.txt"]


def test_save_and_load_baseline(tmp_path):
    baseline_file = tmp_path / "data" / "baseline.json"
    snapshot = {"folder/file.txt": "a" * 64}

    save_baseline(snapshot, baseline_file)

    assert load_baseline(baseline_file) == snapshot
    assert json.loads(baseline_file.read_text(encoding="utf-8")) == snapshot


def test_create_baseline_records_nested_files(tmp_path):
    folder = tmp_path / "sample"
    (folder / "child").mkdir(parents=True)
    (folder / "child" / "file.txt").write_text("content", encoding="utf-8")
    baseline_file = tmp_path / "baseline.json"

    snapshot = create_baseline(folder, baseline_file)

    assert "child/file.txt" in snapshot
    assert load_baseline(baseline_file) == snapshot


def test_missing_baseline_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_baseline(tmp_path / "missing.json")


def test_missing_folder_raises_error(tmp_path):
    with pytest.raises(NotADirectoryError):
        build_snapshot(tmp_path / "does-not-exist")
