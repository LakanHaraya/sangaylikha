"""
sangaylikha/ignore.py
Ignore rule handling for sangaylikha.
"""

from __future__ import annotations

import fnmatch
import os

# ============================================================
# DEFAULT_IGNORE — Safe defaults
#
# Layunin: karaniwang development artifacts na hindi kailangang
# ipakita sa tree documentation. Pinagsasama sa:
#   - .gitignore files (root + nested, kung mayroon)
#   - -w/--balewala custom patterns
#
# --huwag-gitignore ay HINDI nag-aalis nito. Ang flag na iyon
# ay para sa .gitignore loading lang. Ito ay documented sa
# README (v0.6.0 clarification).
#
# BAKIT may `.pio`? — PlatformIO (LNDH) build artifacts. Kung wala
# ito, lalabas ang `.pio/build/*.o` sa bawat tree — sobrang ingay
# para sa documentation purposes.
#
# BAKIT may `.vscode`? — IDE config. Hindi bahagi ng project
# structure na karaniwang idinodokumento. Kung gusto mong isama
# (hal. para sa team setup docs), gamitin ang `-i .vscode`
# (force-include, v0.6.0).
# ============================================================
DEFAULT_IGNORE: set[str] = {
    # Version control
    ".git",
    ".svn",
    ".hg",
    # Python
    "__pycache__",
    "*.pyc",
    "*.pyo",
    "*.egg-info",
    ".venv",
    "venv",
    "env",
    # Node
    "node_modules",
    # IDEs
    ".idea",
    ".vscode",
    # OS
    ".DS_Store",
    "Thumbs.db",
    # PlatformIO — mahalaga para sa LNDH
    ".pio",
    # Build outputs
    "build",
    "dist",
}


def _parse_gitignore(gitignore_path: str) -> set[str]:
    """Parse a single .gitignore file. Returns set of patterns.

    Comments (#) at blank lines ay ignored. Trailing slash ay tinatanggal
    (directory marker, hindi kailangan sa pattern matching).

    utf-8-sig — handles BOM automatically (some editors add BOM sa
    UTF-8 files, lalo na sa Windows).
    """
    patterns: set[str] = set()
    try:
        with open(gitignore_path, encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                patterns.add(line.rstrip("/"))
    except OSError:
        return set()
    return patterns


# ============================================================
# load_gitignore_scopes — Recursive .gitignore loading (v0.7.0)
#
# BAKIT bago ang function (dating load_gitignore)?
#   Ang v0.6.0 ay root-only — isang .gitignore lang ang binabasa.
#   Sa v0.7.0, sinusuportahan na ang nested .gitignore (subdirectory
#   level) — bawat .gitignore ay scoped sa kanyang directory.
#
# RETURN FORMAT: list of (scope, patterns) tuples
#   - Root .gitignore: ("", {"build", "*.log"})
#   - lib/.gitignore: ("lib", {"private"})
#   - lib/ktr/.gitignore: ("lib/ktr", {"cache"})
#
# SCOPING RULE:
#   Ang "private" sa lib/.gitignore ay tumutugma lang sa lib/private/.
#   Hindi ito tumutugma sa other/private/ (outside scope) o private/
#   (root level — outside scope).
#
# PERFORMANCE:
#   os.walk traverses lahat ng subdirectories. Para sa project na may
#   .venv/ (~100 subdirs), ~100 extra filesystem stat calls (~10-50ms).
#   Acceptable — ang tree walk ay pareho rin ang traversal cost.
#
# BAKIT onerror callback?
#   Graceful handling ng permission errors — hindi mag-crash ang tool
#   kung may inaccessible directory (hal. restricted permissions).
# ============================================================
def load_gitignore_scopes(root: str) -> list[tuple[str, set[str]]]:
    """Recursively load all .gitignore files, with scoped patterns.

    Returns list of (relative_dir, patterns) tuples. Empty list kung
    walang .gitignore files na nahanap.

    Ang bawat scope ay relative sa `root` — "" para sa root, "lib" para
    sa lib/, "lib/ktr" para sa lib/ktr/.

    Ang patterns sa bawat scope ay tumutugma LANG sa loob ng scope
    directory. Ito ay Git-like semantics.
    """
    scopes: list[tuple[str, set[str]]] = []

    def on_error(_err: OSError) -> None:
        # Skip inaccessible directories gracefully
        pass

    for dirpath, _dirnames, filenames in os.walk(root, onerror=on_error):
        if ".gitignore" not in filenames:
            continue
        rel_dir = os.path.relpath(dirpath, root)
        scope = "" if rel_dir == "." else rel_dir.replace("\\", "/")
        patterns = _parse_gitignore(os.path.join(dirpath, ".gitignore"))
        if patterns:
            scopes.append((scope, patterns))

    return scopes


# ============================================================
# _match_path — Single-segment path matching (Git-like)
#
# BAKIT may sariling function (hindi fnmatch direktang)?
#   Ang `fnmatch.fnmatch("src/sub/app.log", "src/*.log")` ay True
#   dahil ang `*` ay tumutugma sa `/` din sa fnmatch. Pero sa Git
#   ignore semantics, HINDI tumutugma ang `src/*.log` sa
#   `src/sub/app.log` — single level lang.
#
# SOLUSYON: hatiin sa `/` segments, i-match ang bawat segment
# gamit ang fnmatch. Kung magkaiba ang bilang ng segments, False.
#
# HALIMBAWA:
#   _match_path("src/app.log", "src/*.log")       → True
#   _match_path("src/sub/app.log", "src/*.log")   → False
#   _match_path("src/lib", "src/lib")             → True
#   _match_path("src/lib", "src/lib/extra")       → False
#
# Hindi ito sumusuporta ng `**` (any depth). Ang `fnmatch` ay
# walang `**` support. Ang custom implementation ay ~150 linya.
# Ipinagpaliban sa v0.8.0 kung may tunay na pangangailangan.
# ============================================================
def _match_path(rel_path: str, pattern: str) -> bool:
    """Single-segment path match (Git-like: * does not cross /)."""
    path_parts = rel_path.split("/")
    pattern_parts = pattern.split("/")
    if len(path_parts) != len(pattern_parts):
        return False
    return all(fnmatch.fnmatch(p, pat) for p, pat in zip(path_parts, pattern_parts, strict=True))


# ============================================================
# _matches_any — Unified pattern matcher
#
# Ito ang core ng pattern matching — ginagamit ng should_ignore()
# at should_include(). Ang semantics ay Git-like:
#
#   - No slash: basename match (anywhere in tree)
#       Halimbawa: "*.log", "file.txt", "build"
#
#   - With slash: root-relative path match (single-level)
#       Halimbawa: "src/file.txt", "src/*.log"
#
#   - Leading slash: root-only match (exact)
#       Halimbawa: "/file.txt" (root file.txt lang, hindi subdir)
#
# BACKSLASH NORMALIZATION (v0.6.0):
#   Sa Windows, ang path ay `src\file.txt`. Ang pattern
#   `src\file.txt` ay pareho ng `src/file.txt`. I-normalize ang
#   lahat sa `/` bago mag-match — ito ay para gumagana ang
#   parehong pattern sa lahat ng platforms.
# ============================================================
def _matches_any(name: str, rel_path: str, patterns: set[str]) -> bool:
    """Git-like pattern matching. See _matches_any docs."""
    for pattern in patterns:
        # I-normalize ang backslash (Windows path separator → forward slash)
        normalized = pattern.replace("\\", "/")
        if "/" in normalized:
            if normalized.startswith("/"):
                # Root-only match (exact)
                if rel_path == normalized[1:]:
                    return True
            elif _match_path(rel_path, normalized):
                return True
        else:
            # Basename match (anywhere in tree)
            if fnmatch.fnmatch(name, normalized):
                return True
    return False


def should_ignore(
    name: str,
    patterns: set[str],
    rel_path: str = "",
    gitignore_scopes: list[tuple[str, set[str]]] | None = None,
) -> bool:
    """True kung tumutugma ang name o rel_path sa alinmang ignore pattern.

    Priority (v0.7.0):
    1. `patterns` — DEFAULT_IGNORE + -w (root-relative or basename)
    2. `gitignore_scopes` — nested .gitignore, per-directory scoped

    Git-like semantics (v0.6.0):
    - No slash: basename match
    - With slash: root-relative path match
    - Leading slash: root-only match
    - Backslash normalized to forward slash

    Nested .gitignore (v0.7.0):
    - Ang bawat scope ay chine-check kung ang `rel_path` ay nasa
      loob ng scope. Kung oo, ang `rel_path` ay trimmed (relative
      sa scope) at ang patterns ay tumutugma laban sa scoped path.
    - Ito ay tumutugma sa Git semantics — ang "private" sa
      lib/.gitignore ay lib/private/ lang, hindi other/private/.

    Backward compat: kung walang `gitignore_scopes`, ang behavior
    ay unchanged (basename + path match via `patterns` lang).
    """
    if _matches_any(name, rel_path, patterns):
        return True

    if gitignore_scopes:
        for scope, scope_patterns in gitignore_scopes:
            if scope == "":
                # Root .gitignore — walang scoping, root-relative
                if _matches_any(name, rel_path, scope_patterns):
                    return True
            elif rel_path.startswith(scope + "/"):
                # Nested .gitignore — scoped sa directory
                scoped_path = rel_path[len(scope) + 1 :]
                if _matches_any(name, scoped_path, scope_patterns):
                    return True

    return False


def should_include(name: str, patterns: set[str], rel_path: str = "") -> bool:
    """True kung tumutugma ang name o rel_path sa alinmang include pattern.

    Ginagamit para sa `-i/--isama` (force-include) — overrides
    lahat ng ignore patterns (DEFAULT_IGNORE, .gitignore, -w, at
    nested .gitignore mula v0.7.0).

    Semantics: pareho ng should_ignore() — Git-like pattern matching.

    Ito ay per-entry filter, hindi path traversal. Kung ang
    parent directory ay ignored, hindi narating ang child —
    kaya hindi ito ma-force-include ng `-i`. Workaround:
    i-include din ang parent (hal. `-i .vscode -i .vscode/settings.json`).
    Ito ay documented limitation; wala pang negation (`!pattern`)
    support (deferred sa v0.8.0).
    """
    return _matches_any(name, rel_path, patterns)
