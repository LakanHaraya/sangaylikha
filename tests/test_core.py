"""
tests/test_core.py
Smoke tests para sa sangaylikha.
"""

from sangaylikha.core import generate_tree, save_markdown
from sangaylikha.ignore import DEFAULT_IGNORE, should_ignore


def test_should_ignore_exact():
    assert should_ignore("node_modules", {"node_modules"})
    assert not should_ignore("src", {"node_modules"})


def test_should_ignore_glob():
    assert should_ignore("a.pyc", {"*.pyc"})
    assert not should_ignore("a.py", {"*.pyc"})


def test_default_ignore_contains_pio():
    assert ".pio" in DEFAULT_IGNORE
    assert ".git" in DEFAULT_IGNORE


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


def test_load_gitignore_scopes_skips_comments_and_blank(tmp_path):
    from sangaylikha.ignore import load_gitignore_scopes

    gi = tmp_path / ".gitignore"
    gi.write_text("# comment\n\nnode_modules\n*.log\n", encoding="utf-8")
    scopes = load_gitignore_scopes(str(tmp_path))
    assert len(scopes) == 1
    scope, patterns = scopes[0]
    assert scope == ""
    assert "node_modules" in patterns
    assert "*.log" in patterns
    assert "# comment" not in patterns


def test_i18n_switch_language():
    from sangaylikha import i18n, locales  # noqa: F401

    i18n.set_language("en")
    assert "Created" in i18n._("success.created", path="x")
    i18n.set_language("fil")
    assert "Nalikha" in i18n._("success.created", path="x")


def test_detect_language_default_is_fil(monkeypatch):
    """Walang LNDH_LANG → Filipino (Filipino-first default)."""
    from sangaylikha import i18n, locales  # noqa: F401

    monkeypatch.delenv("LNDH_LANG", raising=False)
    assert i18n.detect_language() == "fil"


def test_detect_language_lndh_lang_override(monkeypatch):
    """LNDH_LANG=en → English (explicit override)."""
    from sangaylikha import i18n, locales  # noqa: F401

    monkeypatch.setenv("LNDH_LANG", "en")
    assert i18n.detect_language() == "en"


def test_detect_language_ignores_system_lang(monkeypatch):
    """System locale vars ay hindi nakakaapekto — LNDH_LANG lang ang override."""
    from sangaylikha import i18n, locales  # noqa: F401

    monkeypatch.delenv("LNDH_LANG", raising=False)
    monkeypatch.setenv("LANG", "en_US.UTF-8")
    monkeypatch.setenv("LC_ALL", "en_US.UTF-8")
    monkeypatch.setenv("LC_MESSAGES", "en_US")
    monkeypatch.setenv("LANGUAGE", "en")
    assert i18n.detect_language() == "fil"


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


def test_load_gitignore_scopes_root_only(tmp_path):
    """Root .gitignore only — isang scope lang."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / ".gitignore").write_text("build\n")
    scopes = load_gitignore_scopes(str(tmp_path))
    assert len(scopes) == 1
    assert scopes[0][0] == ""


def test_load_gitignore_scopes_nested(tmp_path):
    """Root + nested — dalawang scopes."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / ".gitignore").write_text("build\n")
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")

    scopes = load_gitignore_scopes(str(tmp_path))
    scope_dict = dict(scopes)
    assert "build" in scope_dict[""]
    assert "private" in scope_dict["lib"]


def test_load_gitignore_scopes_multiple_levels(tmp_path):
    """Three levels — root + lib + lib/ktr."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / ".gitignore").write_text("build\n")
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "ktr").mkdir()
    (tmp_path / "lib" / "ktr" / ".gitignore").write_text("cache\n")

    scopes = load_gitignore_scopes(str(tmp_path))
    scope_dict = dict(scopes)
    assert scope_dict[""] == {"build"}
    assert scope_dict["lib"] == {"private"}
    assert scope_dict["lib/ktr"] == {"cache"}


def test_load_gitignore_scopes_empty(tmp_path):
    """Walang .gitignore files — empty list."""
    from sangaylikha.ignore import load_gitignore_scopes

    scopes = load_gitignore_scopes(str(tmp_path))
    assert scopes == []


def test_nested_gitignore_basic(tmp_path):
    """lib/.gitignore na may 'private' — lib/private/ ignored."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "secret.txt").write_text("")
    (tmp_path / "lib" / "public").mkdir()
    (tmp_path / "lib" / "public" / "info.txt").write_text("")

    scopes = load_gitignore_scopes(str(tmp_path))
    tree = generate_tree(str(tmp_path), set(), gitignore_scopes=scopes)
    text = "\n".join(tree)
    assert "secret.txt" not in text
    assert "info.txt" in text


def test_nested_gitignore_scoped_only(tmp_path):
    """Pattern sa lib/.gitignore ay hindi tumutugma sa other/private."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "lib_secret.txt").write_text("")
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "private").mkdir()
    (tmp_path / "other" / "private" / "other_visible.txt").write_text("")

    scopes = load_gitignore_scopes(str(tmp_path))
    tree = generate_tree(str(tmp_path), set(), gitignore_scopes=scopes)
    text = "\n".join(tree)
    assert "lib_secret.txt" not in text
    assert "other_visible.txt" in text


def test_nested_gitignore_multiple_levels(tmp_path):
    """Multiple levels — lib + lib/ktr both apply."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / "lib" / "ktr").mkdir(parents=True)
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "ktr" / ".gitignore").write_text("cache\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "a.txt").write_text("")
    (tmp_path / "lib" / "ktr" / "cache").mkdir()
    (tmp_path / "lib" / "ktr" / "cache" / "b.txt").write_text("")
    (tmp_path / "lib" / "ktr" / "visible.txt").write_text("")

    scopes = load_gitignore_scopes(str(tmp_path))
    tree = generate_tree(str(tmp_path), set(), gitignore_scopes=scopes)
    text = "\n".join(tree)
    assert "a.txt" not in text
    assert "b.txt" not in text
    assert "visible.txt" in text


def test_nested_gitignore_path_pattern(tmp_path):
    """Path-based pattern sa nested .gitignore — relative sa scope."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / "lib" / "src").mkdir(parents=True)
    (tmp_path / "lib" / ".gitignore").write_text("src/secret.txt\n")
    (tmp_path / "lib" / "src" / "secret.txt").write_text("")
    (tmp_path / "lib" / "src" / "public.txt").write_text("")

    scopes = load_gitignore_scopes(str(tmp_path))
    tree = generate_tree(str(tmp_path), set(), gitignore_scopes=scopes)
    text = "\n".join(tree)
    assert "secret.txt" not in text
    assert "public.txt" in text


def test_nested_gitignore_force_include_overrides(tmp_path):
    """-i/--isama force-include overrides nested .gitignore."""
    from sangaylikha.ignore import load_gitignore_scopes

    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "secret.txt").write_text("")

    scopes = load_gitignore_scopes(str(tmp_path))
    tree = generate_tree(
        str(tmp_path),
        set(),
        include_patterns={"private"},
        gitignore_scopes=scopes,
    )
    text = "\n".join(tree)
    assert "secret.txt" in text


def test_nested_gitignore_huwag_gitignore(tmp_path):
    """--huwag-gitignore disables nested .gitignore (no scopes)."""
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / ".gitignore").write_text("private\n")
    (tmp_path / "lib" / "private").mkdir()
    (tmp_path / "lib" / "private" / "secret.txt").write_text("")

    # Simulate --huwag-gitignore: walang scopes
    tree = generate_tree(str(tmp_path), set(), gitignore_scopes=None)
    text = "\n".join(tree)
    assert "secret.txt" in text
