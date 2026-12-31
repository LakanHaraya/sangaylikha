"""
sangaylikha/core.py
Core tree generation and markdown output.
"""

from __future__ import annotations

import os

from sangaylikha.ignore import (
    parse_ignore_file,
    should_ignore,
    should_include,
)


def generate_tree(
    start_path: str,
    ignore_patterns: set[str],
    include_name: str | None = None,
    include_patterns: set[str] | None = None,
    use_gitignore: bool = False,
    use_treeignore: bool = False,
) -> list[str]:
    """Bumuo ng tree lines para sa `start_path`.

    Priority (v0.7.1):
    1. include_name (output file — force include by basename)
    2. include_patterns (-i/--isama — force include by pattern)
    3. ignore_patterns (DEFAULT_IGNORE + -w)
    4. nested .gitignore (via use_gitignore, per-directory scoped)

    Combined walk (v0.7.1):
    Ito ay single-pass traversal — parehong .gitignore loading at
    tree building ay ginagawa sa parehong walk. Ito ay ~50% mas
    mabilis kaysa sa v0.7.0 two-phase approach.

    Behavior preservation: ang `scope_stack` ay naglalaman ng LAHAT
    ng ancestor scopes para sa kasalukuyang directory (pushed bago
    mag-filter, popped pagkatapos ng recursion). Ito ay katumbas ng
    v0.7.0 na upfront loading — walang visible difference sa output.

    Ang mga symlink ay ipinapakita kasama ang ``-> target`` marker pero
    HINDI sinusundan — para maiwasan ang infinite loop sa circular
    symlinks. Ang top-level na ``start_path`` mismo (kung symlink man)
    ay sinusundan pa rin, dahil iyon ang tahasang hiniling ng user.
    """
    lines: list[str] = []
    include_patterns = include_patterns or set()
    scope_stack: list[tuple[str, set[str]]] = []

    def walk(dir_path: str, prefix: str = "", rel_prefix: str = "") -> None:
        try:
            entries = sorted(os.listdir(dir_path))
        except (PermissionError, FileNotFoundError):
            return

        # Load .gitignore at .treeignore for this directory BEFORE
        # filtering entries. Both are additive — walang override sa
        # pagitan nila (force-include `-i` pa rin ang pinakamataas).
        pushed_scopes = 0
        if use_gitignore and ".gitignore" in entries:
            gi_path = os.path.join(dir_path, ".gitignore")
            gi_patterns = parse_ignore_file(gi_path)
            if gi_patterns:
                scope_stack.append((rel_prefix, gi_patterns))
                pushed_scopes += 1

        if use_treeignore and ".treeignore" in entries:
            ti_path = os.path.join(dir_path, ".treeignore")
            ti_patterns = parse_ignore_file(ti_path)
            if ti_patterns:
                scope_stack.append((rel_prefix, ti_patterns))
                pushed_scopes += 1

        # Filter entries — include_name > include_patterns > ignore
        filtered = []
        for e in entries:
            rel_path = f"{rel_prefix}/{e}" if rel_prefix else e
            if include_name and e == include_name:
                filtered.append(e)
            elif include_patterns and should_include(e, include_patterns, rel_path):
                filtered.append(e)
            elif not should_ignore(e, ignore_patterns, rel_path, scope_stack):
                filtered.append(e)

        for i, entry in enumerate(filtered):
            full = os.path.join(dir_path, entry)
            rel_path = f"{rel_prefix}/{entry}" if rel_prefix else entry
            is_last = i == len(filtered) - 1
            connector = "└── " if is_last else "├── "

            # Symlink: ipakita pero huwag sundan (iwas infinite loop)
            # Ito ay naayos sa v0.2.1 pagkatapos ng dogfooding.
            if os.path.islink(full):
                try:
                    target = os.readlink(full)
                    lines.append(prefix + connector + entry + " -> " + target)
                except OSError:
                    lines.append(prefix + connector + entry + " -> ?")
                continue

            lines.append(prefix + connector + entry)

            if os.path.isdir(full):
                extension = "    " if is_last else "│   "
                walk(full, prefix + extension, rel_path)

        # Pop scopes pushed by this directory before returning
        for _ in range(pushed_scopes):
            scope_stack.pop()

    lines.append(os.path.basename(os.path.abspath(start_path)) + "/")
    walk(start_path)
    return lines


def save_markdown(tree_lines: list[str], output_file: str, title: str) -> None:
    """Isulat ang tree lines sa markdown file (lumilikha ng folder kung needed)."""
    out_dir = os.path.dirname(output_file)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write("```text\n")
        f.write("\n".join(tree_lines))
        f.write("\n```\n")
