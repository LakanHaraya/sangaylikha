"""
tests/test_ignore.py
Tests para sa ignore rules, force-include, at nested .gitignore.
"""

from sangaylikha.core import generate_tree
from sangaylikha.ignore import DEFAULT_IGNORE, parse_ignore_file, should_ignore


def test_should_ignore_exact():
    assert should_ignore("node_modules", {"node_modules"})
    assert not should_ignore("src", {"node_modules"})


def test_should_ignore_glob():
    assert should_ignore("a.pyc", {"*.pyc"})
    assert not should_ignore("a.py", {"*.pyc"})


def test_default_ignore_contains_pio():
    assert ".pio" in DEFAULT_IGNORE
    assert ".git" in DEFAULT_IGNORE


def test_parse_ignore_file_skips_comments_and_blank(tmp_path):
    """parse_ignore_file — comments at blank lines ay ignored."""
    gi = tmp_path / ".gitignore"
    gi.write_text("# comment\n\nnode_modules\n*.log\n", encoding="utf-8")
    patterns = parse_ignore_file(str(gi))
    assert "node_modules" in patterns
    assert "*.log" in patterns
    assert "# comment" not in patterns


# ---------- v0.6.0: path-based ignore ----------


def test_should_ignore_path_basic():
    """-w "src/file.txt" — path-based match (v0.6.0)."""
    assert should_ignore("file.txt", {"src/file.txt"}, "src/file.txt")
    assert not should_ignore("file.txt", {"src/file.txt"}, "other/file.txt")


def test_should_ignore_path_glob():
    """-w "src/*.log" — single-level glob (* does not cross /)."""
    assert should_ignore("app.log", {"src/*.log"}, "src/app.log")
    assert not should_ignore("app.log", {"src/*.log"}, "src/sub/app.log")


def test_should_ignore_root_only():
    """-w "/file.txt" — root-only match (leading slash)."""
    assert should_ignore("file.txt", {"/file.txt"}, "file.txt")
    assert not should_ignore("file.txt", {"/file.txt"}, "sub/file.txt")


def test_should_ignore_basename_still_works():
    """Backward compat: -w "file.txt" — basename match (anywhere)."""
    assert should_ignore("file.txt", {"file.txt"}, "any/depth/file.txt")
    assert should_ignore("file.txt", {"file.txt"}, "file.txt")


def test_should_ignore_backslash_normalized():
    """Windows pattern: -w "src\\file.txt" = -w "src/file.txt"."""
    assert should_ignore("file.txt", {"src\\file.txt"}, "src/file.txt")


# ---------- v0.6.0: --isama force-include ----------


def test_force_include_overrides_default(tmp_path):
    """--isama .vscode — show kahit nasa DEFAULT_IGNORE."""
    (tmp_path / ".vscode").mkdir()
    (tmp_path / ".vscode" / "settings.json").write_text("")
    (tmp_path / "README.md").write_text("")

    tree = generate_tree(
        str(tmp_path),
        DEFAULT_IGNORE,
        include_patterns={".vscode"},
    )
    text = "\n".join(tree)
    assert ".vscode" in text
    assert "settings.json" in text


def test_force_include_overrides_gitignore(tmp_path):
    """--isama build — show kahit nasa .gitignore."""
    (tmp_path / "build").mkdir()
    (tmp_path / "build" / "output.txt").write_text("")

    patterns = DEFAULT_IGNORE | {"build"}
    tree = generate_tree(
        str(tmp_path),
        patterns,
        include_patterns={"build"},
    )
    text = "\n".join(tree)
    assert "build" in text
    assert "output.txt" in text


def test_force_include_overrides_w(tmp_path):
    """--isama foo.txt -w foo.txt — --isama wins."""
    (tmp_path / "foo.txt").write_text("")

    tree = generate_tree(
        str(tmp_path),
        {"foo.txt"},
        include_patterns={"foo.txt"},
    )
    assert "foo.txt" in "\n".join(tree)


def test_force_include_path(tmp_path):
    """--isama "src/lib" — path-based include."""
    (tmp_path / "src" / "lib").mkdir(parents=True)
    (tmp_path / "src" / "lib" / "KTR.h").write_text("")
    (tmp_path / "src" / "other").mkdir()
    (tmp_path / "src" / "other" / "X.h").write_text("")

    tree = generate_tree(
        str(tmp_path),
        {"lib"},
        include_patterns={"src/lib"},
    )
    text = "\n".join(tree)
    assert "KTR.h" in text
    assert "X.h" in text


def test_force_include_basename(tmp_path):
    """--isama "*.md" — force-include all .md files."""
    (tmp_path / "a.md").write_text("")
    (tmp_path / "b.md").write_text("")
    (tmp_path / "c.txt").write_text("")

    tree = generate_tree(
        str(tmp_path),
        {"*.md"},
        include_patterns={"*.md"},
    )
    text = "\n".join(tree)
    assert "a.md" in text
    assert "b.md" in text
    assert "c.txt" in text


# ---------- v0.7.0: nested .gitignore ----------


def test_nested_gitignore_basic(tmp_path):
    """lib/.gitignore na may 'private' — lib/private/ ignored."""
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "secret.txt").write_text("")
    (tmp_path / "lib" / "public").mkdir()
    (tmp_path / "lib" / "public" / "info.txt").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_gitignore=True)
    text = "\n".join(tree)
    assert "secret.txt" not in text
    assert "info.txt" in text


def test_nested_gitignore_scoped_only(tmp_path):
    """Pattern sa lib/.gitignore ay hindi tumutugma sa other/private."""
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "lib_secret.txt").write_text("")
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "private").mkdir()
    (tmp_path / "other" / "private" / "other_visible.txt").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_gitignore=True)
    text = "\n".join(tree)
    assert "lib_secret.txt" not in text
    assert "other_visible.txt" in text


def test_nested_gitignore_multiple_levels(tmp_path):
    """Multiple levels — lib + lib/ktr both apply."""
    (tmp_path / "lib" / "ktr").mkdir(parents=True)
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "ktr" / ".gitignore").write_text("cache\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "a.txt").write_text("")
    (tmp_path / "lib" / "ktr" / "cache").mkdir()
    (tmp_path / "lib" / "ktr" / "cache" / "b.txt").write_text("")
    (tmp_path / "lib" / "ktr" / "visible.txt").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_gitignore=True)
    text = "\n".join(tree)
    assert "a.txt" not in text
    assert "b.txt" not in text
    assert "visible.txt" in text


def test_nested_gitignore_path_pattern(tmp_path):
    """Path-based pattern sa nested .gitignore — relative sa scope."""
    (tmp_path / "lib" / "src").mkdir(parents=True)
    (tmp_path / "lib" / ".gitignore").write_text("src/secret.txt\n")
    (tmp_path / "lib" / "src" / "secret.txt").write_text("")
    (tmp_path / "lib" / "src" / "public.txt").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_gitignore=True)
    text = "\n".join(tree)
    assert "secret.txt" not in text
    assert "public.txt" in text


def test_nested_gitignore_force_include_overrides(tmp_path):
    """-i/--isama force-include overrides nested .gitignore."""
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "secret.txt").write_text("")

    tree = generate_tree(
        str(tmp_path),
        set(),
        include_patterns={"private"},
        use_gitignore=True,
    )
    text = "\n".join(tree)
    assert "secret.txt" in text


def test_nested_gitignore_huwag_gitignore(tmp_path):
    """--huwag-gitignore disables nested .gitignore (use_gitignore=False)."""
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "secret.txt").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_gitignore=False)
    text = "\n".join(tree)
    assert "secret.txt" in text


# ---------- v0.7.1: combined walk behavior preservation ----------


def test_root_gitignore_only(tmp_path):
    """Root .gitignore lang — patterns apply globally (basename)."""
    (tmp_path / ".gitignore").write_text("build\n")
    (tmp_path / "build").mkdir()
    (tmp_path / "build" / "x.txt").write_text("")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_gitignore=True)
    text = "\n".join(tree)
    assert "build" not in text
    assert "x.txt" not in text
    assert "main.py" in text


def test_venv_force_include_still_shows_empty_dir(tmp_path):
    """Preserves v0.7.0 behavior: -i .venv + .venv/.gitignore '*' → empty .venv."""
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / ".gitignore").write_text("*\n")
    (tmp_path / ".venv" / "pyvenv.cfg").write_text("")
    (tmp_path / "README.md").write_text("")

    tree = generate_tree(
        str(tmp_path),
        DEFAULT_IGNORE,
        include_patterns={".venv"},
        use_gitignore=True,
    )
    text = "\n".join(tree)
    assert ".venv" in text
    assert "pyvenv.cfg" not in text
    assert "README.md" in text


# ---------- v0.8.0: .treeignore ----------


def test_treeignore_basic(tmp_path):
    """Root .treeignore — patterns applied."""
    (tmp_path / ".treeignore").write_text("build\n*.log\n")
    (tmp_path / "build").mkdir()
    (tmp_path / "build" / "x.txt").write_text("")
    (tmp_path / "app.log").write_text("")
    (tmp_path / "README.md").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_treeignore=True)
    text = "\n".join(tree)
    assert "build" not in text
    assert "app.log" not in text
    assert "README.md" in text


def test_treeignore_nested(tmp_path):
    """Nested .treeignore — scoped sa directory."""
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".treeignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "x.txt").write_text("")
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "private").mkdir()
    (tmp_path / "other" / "private" / "y.txt").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_treeignore=True)
    text = "\n".join(tree)
    assert "x.txt" not in text
    assert "y.txt" in text


def test_treeignore_alongside_gitignore(tmp_path):
    """Both .gitignore and .treeignore loaded (additive)."""
    (tmp_path / ".gitignore").write_text("build\n")
    (tmp_path / ".treeignore").write_text("docs\n")
    (tmp_path / "build").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "README.md").write_text("")

    tree = generate_tree(
        str(tmp_path),
        set(),
        use_gitignore=True,
        use_treeignore=True,
    )
    text = "\n".join(tree)
    assert "build" not in text
    assert "docs" not in text
    assert "README.md" in text


def test_treeignore_disabled_by_flag(tmp_path):
    """use_treeignore=False — .treeignore not loaded."""
    (tmp_path / ".treeignore").write_text("docs\n")
    (tmp_path / "docs").mkdir()
    (tmp_path / "README.md").write_text("")

    tree = generate_tree(str(tmp_path), set(), use_treeignore=False)
    text = "\n".join(tree)
    assert "docs" in text
    assert "README.md" in text


def test_treeignore_force_include_overrides(tmp_path):
    """-i overrides .treeignore."""
    (tmp_path / ".treeignore").write_text("docs\n")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "guide.md").write_text("")

    tree = generate_tree(
        str(tmp_path),
        set(),
        include_patterns={"docs"},
        use_treeignore=True,
    )
    text = "\n".join(tree)
    assert "guide.md" in text


def test_huwag_gitignore_still_loads_treeignore(tmp_path):
    """--huwag-gitignore disables .gitignore only; .treeignore still loads."""
    (tmp_path / ".gitignore").write_text("build\n")
    (tmp_path / ".treeignore").write_text("docs\n")
    (tmp_path / "build").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "README.md").write_text("")

    tree = generate_tree(
        str(tmp_path),
        set(),
        use_gitignore=False,
        use_treeignore=True,
    )
    text = "\n".join(tree)
    assert "build" in text  # gitignore disabled
    assert "docs" not in text  # treeignore still active
    assert "README.md" in text


def test_treeignore_and_gitignore_same_dir(tmp_path):
    """Both files sa parehong directory — pareho additive."""
    (tmp_path / ".gitignore").write_text("tmp\n")
    (tmp_path / ".treeignore").write_text("cache\n")
    (tmp_path / "tmp").mkdir()
    (tmp_path / "cache").mkdir()
    (tmp_path / "public").mkdir()

    tree = generate_tree(
        str(tmp_path),
        set(),
        use_gitignore=True,
        use_treeignore=True,
    )
    text = "\n".join(tree)
    assert "tmp" not in text
    assert "cache" not in text
    assert "public" in text
