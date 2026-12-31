"""
tests/test_tree.py
Tests para sa tree generation at markdown output.
"""

from sangaylikha.core import generate_tree, save_markdown
from sangaylikha.ignore import DEFAULT_IGNORE


def test_generate_tree_simple(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.cpp").write_text("")
    (tmp_path / "README.md").write_text("")

    tree = generate_tree(str(tmp_path), DEFAULT_IGNORE)
    text = "\n".join(tree)
    assert "README.md" in text
    assert "src/" in text or "src" in text
    assert "main.cpp" in text


def test_generate_tree_ignores_matches(tmp_path):
    (tmp_path / "keep.txt").write_text("")
    (tmp_path / "drop.pyc").write_text("")
    (tmp_path / "node_modules").mkdir()

    tree = generate_tree(str(tmp_path), DEFAULT_IGNORE)
    text = "\n".join(tree)
    assert "keep.txt" in text
    assert "drop.pyc" not in text
    assert "node_modules" not in text


def test_include_name_forces_visibility(tmp_path):
    (tmp_path / "TREE.md").write_text("")
    patterns = DEFAULT_IGNORE | {"*.md"}
    tree = generate_tree(str(tmp_path), patterns, include_name="TREE.md")
    assert "TREE.md" in "\n".join(tree)


def test_save_markdown_creates_file(tmp_path):
    out = tmp_path / "out" / "TREE.md"
    save_markdown(["root/", "└── file.txt"], str(out), "Test")
    content = out.read_text(encoding="utf-8")
    assert "# Test" in content
    assert "```text" in content
    assert "file.txt" in content
