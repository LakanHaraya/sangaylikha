# Talaan ng mga Pagbabago

Lahat ng mahahalagang pagbabago sa proyektong ito ay itatala sa file na ito.

Ang format ay batay sa [Keep a Changelog](https://keepachangelog.com/),
at ang proyektong ito ay sumusunod sa [Semantic Versioning](https://semver.org/).

---

## [Hindi pa nailalabas]

### Pinaplano
- Wildcard patterns sa `.gitignore` (`**/node_modules`)
- Negation patterns (`!important.log`)
- `--lalim <N>` na flag
- JSON at TXT output format
- `--dirs-lang` at `--files-lang` na flag

### Isinasaalang-alang
- Project config (`.sangaylikha.toml` o katumbas)
- Dry-run at overwrite prompt (`--pasilip`, `-y`/`--opo`)
- Symlink target cleanup (alisin ang `\\?\` prefix)
- Mermaid output format
- Cisco IOS-style help
- PyPI publishing
- Lisensya: GPLv3 consideration

---

## [0.8.0] — 2027-01-01

### ⚠️ Bumabasag na Pagbabago

- **Internal API changes** (walang CLI breaking):
  * `parse_gitignore_file()` renamed sa `parse_ignore_file()` (generic)
  * `should_ignore()` parameter: `gitignore_scopes` → `ignore_scopes`
  * `generate_tree()` — bagong `use_treeignore: bool = False` parameter

### Nadagdag

- **`.treeignore` support:**
  * Hiwalay na ignore file para sa tree-specific rules
  * Root at nested (per-directory scoped) — same semantics ng `.gitignore`
  * Additive sa `.gitignore` — pareho silang nag-a-apply (kung existing)
- **Bagong flags:**
  * `--huwag-treeignore` / `--no-treeignore` — disable `.treeignore` loading
  * `--huwag-gitignore` — disables `.gitignore` only (`.treeignore` still loads)
- **Bagong tests (10):**
  * `tests/test_ignore.py`: 7 bagong tests para sa `.treeignore` scenarios
  * `tests/test_cli.py`: 3 bagong tests para sa flag parsing
- **Docs restructure:**
  * `docs/sintaksis.md` → `docs/paggamit.md` (rename)
  * `docs/balewala.md` → `docs/pagbubukod.md` (rename)
  * Bagong `docs/pagsisimula.md` — getting started guide
  * `README.md` — lean landing page (~45 lines)
  * `docs/README.md` — updated index (7 docs, may Pagsisimula)
- **Documentation para sa `.treeignore`:**
  * `docs/pagbubukod.md` — bagong major section: `.treeignore`
  * `docs/paggamit.md` — `--huwag-treeignore` sa options table
  * `docs/tatahakin.md` — `--ipakita-default-ignore` idea sa Isinasaalang-alang

### Nabago

- **Priority (additive model, dokumentado):**
  1. `-i/--isama` (force-include — nananaig sa lahat)
  2. `-w/--balewala` (custom exclude)
  3. `.treeignore` (tree-specific, root + nested)
  4. `.gitignore` (general, root + nested)
  5. `DEFAULT_IGNORE` (built-in defaults)
- `--huwag-gitignore` semantics: disables `.gitignore` only (literal);
  `.treeignore` ay may sariling flag (`--huwag-treeignore`)
- `docs/paggamit.md` — `--huwag-gitignore` description: "root `.gitignore`" → "`.gitignore` (root + nested)"
  (outdated since v0.7.0)
- `docs/pagpapaunlad.md` — Project structure: updated docs/ at tests/ files

### Inayos

- `docs/paggamit.md` — outdated `--huwag-gitignore` description (root → root + nested)
- `docs/pagpapaunlad.md` — Project structure: docs/ (may `pagsisimula.md`, `paggamit.md`, `pagbubukod.md`) at tests/ (may `test_i18n.py`, `test_ignore.py`, `test_tree.py`)

### Migration mula v0.7.2

- **Walang breaking changes para sa CLI users**
- Backward compat: lahat ng existing commands ay gumagana pa rin
- Bagong available: `.treeignore` file, `--huwag-treeignore` flag
- Internal API (para sa library users):
  * `from sangaylikha.ignore import parse_gitignore_file` → `parse_ignore_file`
  * `should_ignore(..., gitignore_scopes=...)` → `ignore_scopes=...`
  * `generate_tree(..., use_gitignore=...)` — may bagong `use_treeignore=...` param
- Docs:
  * `docs/sintaksis.md` → `docs/paggamit.md`
  * `docs/balewala.md` → `docs/pagbubukod.md`

---

## [0.7.2] — 2027-01-01

### Nabago

- **Test structure refactor** — hinati ang `tests/test_core.py`
  (30 tests) sa 3 files ayon sa concern:
  * `tests/test_ignore.py` — 22 tests (ignore rules, force-include,
    nested `.gitignore`, path-based ignore)
  * `tests/test_tree.py` — 4 tests (`generate_tree`, `save_markdown`,
    `include_name`)
  * `tests/test_i18n.py` — 4 tests (language detection, `LNDH_LANG`,
    system locale vars)

### Inayos

- Test file organization — mas malinaw ang bawat file by concern
- Preparation para sa v0.8.0 (`.treeignore` tests → `test_ignore.py`)

### Migration mula v0.7.1

- Walang breaking changes
- Walang behavior changes — pure test refactor
- Test count unchanged: **68 passed, 2 skipped**

--- 

## [0.7.1] — 2026-12-31

### ⚠️ Bumabasag na Pagbabago

- **Internal API changes** (walang CLI breaking):
  * `load_gitignore_scopes()` removed — pinalitan ng on-demand loading
    sa `generate_tree()` (combined walk)
  * `generate_tree()` signature: `gitignore_scopes` parameter tinanggal,
    pinalitan ng `use_gitignore: bool = False`
  * `_parse_gitignore` renamed sa `parse_gitignore_file` (public helper)

### Nabago

- **Combined walk** — pinagsama ang two-phase walk
  (`load_gitignore_scopes` + `generate_tree`) sa single-pass traversal:
  * ~50% mas mabilis ang walk time (single traversal kaysa dalawa)
  * 100% behavior preserved — walang visible difference sa output
  * Scope stack (`list[tuple[str, set[str]]]`) — pushed bago mag-filter,
    popped pagkatapos ng recursion
  * On-demand `.gitignore` loading — sa bawat directory na may
    `.gitignore`, parse + push agad sa stack

### Inayos

- Bagong tests (2):
  * `test_root_gitignore_only` — verify root-only case
  * `test_venv_force_include_still_shows_empty_dir` — verify v0.7.0 behavior
- Updated tests (6): `test_nested_gitignore_*` —
  `gitignore_scopes=scopes` → `use_gitignore=True`
- Renamed test: `test_load_gitignore_scopes_skips_comments_and_blank` →
  `test_parse_gitignore_file_skips_comments_and_blank`
- Removed tests (4): `test_load_gitignore_scopes_*` — covered na ng
  integration tests

### Migration mula v0.7.0

- **Walang breaking changes para sa CLI users**
- Internal API:
  * `generate_tree(..., gitignore_scopes=scopes)` → `generate_tree(..., use_gitignore=True)`
  * `from sangaylikha.ignore import load_gitignore_scopes` — tinanggal
  * `from sangaylikha.ignore import _parse_gitignore` → `parse_gitignore_file`
- Backward compat: lahat ng existing CLI commands ay gumagana pa rin
- Performance: ~50% faster walk time

---

## [0.7.0] — 2026-12-27

### ⚠️ Bumabasag na Pagbabago

- **`load_gitignore()` removed** — internal function (walang external users).
  Pinalitan ng `load_gitignore_scopes()` para sa recursive loading.
  * Kung may external code na `from sangaylikha.ignore import load_gitignore`,
    i-update sa `load_gitignore_scopes`
  * Ang public API (`should_ignore()`) ay backward compatible — walang
    breaking change para sa CLI users

### Nadagdag

- **Nested `.gitignore` support:**
  * Recursive loading — binabasa ang lahat ng `.gitignore` sa tree
  * Per-directory scoping — ang pattern sa `lib/.gitignore` ay
    tumutugma lang sa `lib/` subtree (hindi `other/private/` o
    root `private/`)
  * Path-based patterns — relative sa `.gitignore` location
  * Bagong function: `load_gitignore_scopes()` — recursive loading
  * Bagong helper: `_parse_gitignore()` — parse single file (private)
  * Updated `should_ignore()` — optional `gitignore_scopes` parameter
  * Updated `generate_tree()` — optional `gitignore_scopes` parameter
  * `--huwag-gitignore` disables lahat (root + nested)
- **Bagong tests (~10):**
  * `test_load_gitignore_scopes_skips_comments_and_blank` (renamed)
  * `test_load_gitignore_scopes_root_only`
  * `test_load_gitignore_scopes_nested`
  * `test_load_gitignore_scopes_multiple_levels`
  * `test_load_gitignore_scopes_empty`
  * `test_nested_gitignore_basic`
  * `test_nested_gitignore_scoped_only`
  * `test_nested_gitignore_multiple_levels`
  * `test_nested_gitignore_path_pattern`
  * `test_nested_gitignore_force_include_overrides`
  * `test_nested_gitignore_huwag_gitignore`
- **Documentation:**
  * `docs/balewala.md` — bagong major section: "Nested `.gitignore` —
    `.gitignore` sa subdirectories"
  * `docs/balewala.md` — priority updated (root + nested scoped)
  * `docs/balewala.md` — Limitasyon updated (nested removed)
  * `docs/tatahakin.md` — nested removed sa Pinaplano

### Nabago

- Priority (unchanged conceptually, documented):
  1. `-i/--isama` (force-include)
  2. `-w/--balewala` (custom exclude — root-relative)
  3. `.gitignore` (root at nested — additive)
  4. `DEFAULT_IGNORE`
- `should_ignore()` — optional `gitignore_scopes` parameter
  (backward compat: default `None`)
- `generate_tree()` — optional `gitignore_scopes` parameter
- `cli.py` — `load_gitignore` → `load_gitignore_scopes`

### Edge Case (Documented)

- **`.venv/.gitignore`** — ang Python venv ay madalas may `*` pattern
  (ignore lahat). Kung `-i .venv` (force-include directory), ang
  `.venv/.gitignore` ay mag-i-ignore pa rin sa contents.
  * Ito ay **tamang Git semantics**
  * Workaround: `-i .venv -i ".venv/*"` o `-i .venv --huwag-gitignore`

### Migration mula v0.6.3

- Walang breaking changes para sa CLI users
- Internal: `load_gitignore()` → `load_gitignore_scopes()` (kung may
  external code na gumagamit ng internal function)
- Backward compat: lahat ng existing commands ay gumagana pa rin
- Bagong available: nested `.gitignore` support

---

## [0.6.3] — 2026-12-27

### Nadagdag

- **`"*"` documentation** — ang `-i "*"` ay documented na para sa "include lahat"
  * `docs/balewala.md` — bagong subsection sa Force-include
  * `docs/sintaksis.md` — bagong halimbawa
- **Option help enrich:**
  * `Halimbawa:` section per option (1–3 examples)
  * `Kaugnay:` section per option (conditional — kung may related)
  * Bagong helpers: `_OPTION_EXAMPLES`, `_OPTION_RELATED` dicts sa `help.py`
  * Bagong strings: `help.option.examples_header`, `help.option.related_header`
  * Bagong tests (3): `test_option_help_has_examples`, `test_option_help_has_related`, `test_option_help_no_related_when_empty`

### Nabago

- **`.vscode/launch.json`** — fixed outdated refs
  * `dirstructgen` → `sangaylikha`
  * `--help` → `--tulong`
  * `-o` → `-r` (dating `-o` na tinanggal sa v0.5.0)
  * Bagong third config: `Run sangaylikha (isama lahat)` para sa `-i "*"`
- **`.vscode/settings.json`** — inalis ang Windows-specific `python.defaultInterpreterPath` (VSCode auto-detect cross-platform)
- **`.gitignore`** — whitelist pattern para sa `.vscode/`, `*.egg`
- **CI cleanup:**
  * `actions/checkout@v5` → `@v7`
  * `actions/setup-python@v6` → `@v7`
  * `cache: 'pip'` — ~30–60s faster per job
  * `workflow_dispatch` — manual trigger para sa debugging
  * `pip install -e .` + `pip install pytest ruff` → `pip install -e ".[dev]"` (single source of truth)

### Inayos

- `.vscode/launch.json` — outdated `dirstructgen` references
- `.gitignore` — `.vscode/*.local` → whitelist pattern (standard public repo practice)

### Migration mula v0.6.2

- Walang breaking changes
- Backward compat: lahat ng existing commands ay gumagana pa rin
- Bagong available: option help examples + related
- CI updates: actions v7 (walang effect sa users)

---

## [0.6.2] — 2026-12-27

### ⚠️ Bumabasag na Pagbabago

- **Flag renames:**
  - `--isama-resulta` → `--pati-resulta` (Filipino flag)
  - `--include-output` → `--with-output` (English alias)
  - Ang mga lumang forms ay tinanggal — gamitin ang bago

### Nadagdag

- **English alias:** `--include` para sa `--isama`
- **`docs/` folder:** README split sa landing page + 6 topic docs
  - `docs/README.md` — index
  - `docs/sintaksis.md` — CLI usage, options, exit codes
  - `docs/balewala.md` — ignore rules, priority, patterns
  - `docs/wika.md` — language detection, override
  - `docs/resulta.md` — output format, symbolic links
  - `docs/pagpapaunlad.md` — development, tests, CI, pag-aambag
  - `docs/tatahakin.md` — roadmap
- Bagong tests sa `tests/test_cli.py`:
  - `test_pati_resulta`
  - `test_with_output`
  - `test_old_isama_resulta_removed`
  - `test_old_include_output_removed`
  - `test_include_alias`

### Nabago

- `README.md`: naging landing page (~60 lines) — trim sa essentials
- Detalye sa `docs/` folder (dating nasa README)
- `help.py`: updated sa bagong flag names

### Inayos

- Prefix ambiguity: `--is*` (dating `--isama` + `--isama-resulta`) — ngayon `--isama` at `--pati-resulta` (unique)
- Prefix ambiguity: `--in*` (dating `--include` + `--include-output`) — ngayon `--include` at `--with-output` (unique)

### Migration mula v0.6.1

- `--isama-resulta` → `--pati-resulta`
- `--include-output` → `--with-output`
- Bagong available: `--include` (English alias para sa `--isama`)

---

## [0.6.1] — 2026-12-27

### Nabago

- **Minimal GNU/POSIX-style help output:**
  - Walang decorative banners (`====`)
  - `Paggamit:` line sa itaas (GNU convention)
  - 2-space indent (dating 4)
  - ALL CAPS section headers (`MGA OPSIYON`, `MGA HALIMBAWA`, etc.)
- **Version output:** 1 line (`sangaylikha 0.6.1`) — GNU convention
- **Quick help:** Nabawasan — tinanggal ang subtitle, SINTAKSIS block, at Notasyon
- **Full help:** Minimal layout — tinanggal ang banner at SINTAKSIS block
- **Option help:** `Paggamit:` line na may short/long forms
- **Context help:** `Kasalukuyang kaayusan:` header, aligned colons,
  kasama na ang `--isama` at `--wika`
- **"flag" → "sagisag"** sa Filipino strings

### Inayos

- Error messages: consistent `Error:` prefix (kasama ang
  `error.unknown_option` — dating walang prefix)
- Context help: updated upang isama ang `--isama` at `--wika` na
  bagong flags mula v0.6.0

### Nadagdag

- Bagong string: `help.usage_label`
- Bagong helpers: `_usage_line()`, `_extract_usage()` sa `help.py`
- Bagong `tests/test_help.py` (3 tests)

### Tinanggal

- Unused functions: `_header()`, `_syntax_block()` sa `help.py`
- Unused strings: `help.quick.title`, `help.quick.subtitle`,
  `help.full.title`, `ctx.title`, `help.syntax.header`,
  `help.syntax.notation`, `version.label`, `version.python`,
  `version.license`, `label.path`, `label.output`, `label.ignore`,
  `label.title`, `label.gitignore`, `label.include_output`

---

## [0.6.0] — 2026-12-26

### Nadagdag

- **Path-based `-w` (Git-like semantics):**
  - No slash: basename match (anywhere in tree)
  - With slash: root-relative path match (single-level)
  - Leading slash: root-only match (exact)
  - Backslash normalization: `\` → `/` (Windows-friendly)
- **`-i/--isama` force-include patterns:** overrides `DEFAULT_IGNORE`,
  `.gitignore`, and `-w`. Priority: `--isama` > `-w` > `.gitignore` > `DEFAULT_IGNORE`.
- Bagong function: `should_include()` sa `ignore.py`
- Bagong helpers: `_match_path()`, `_matches_any()` sa `ignore.py`
- Bagong tests:
  - `test_should_ignore_path_basic` (test_core)
  - `test_should_ignore_path_glob` (test_core)
  - `test_should_ignore_root_only` (test_core)
  - `test_should_ignore_basename_still_works` (test_core)
  - `test_should_ignore_backslash_normalized` (test_core)
  - `test_force_include_overrides_default` (test_core)
  - `test_force_include_overrides_gitignore` (test_core)
  - `test_force_include_overrides_w` (test_core)
  - `test_force_include_path` (test_core)
  - `test_force_include_basename` (test_core)
  - `test_old_o_removed` (test_cli)
  - `test_old_i_was_ignore_now_isama` (test_cli)
  - `test_short_isama` (test_cli)
  - `test_isama_multiple` (test_cli)
  - `test_isama_and_w_together` (test_cli)
- Bagong README sections: path-based ignore examples, force-include
  section, priority order clarification

### Inayos

- **Finding 3 mula sa LundayHangin dogfooding (2026-12-25):**
  `-w "assets\img\file.png"` ay hindi gumagana dati dahil basename-only
  ang matching. Ngayon: path-based — gumagana ang pattern na may `/`
  o `\` separator.
- README: `--huwag-gitignore` clarification (hindi nag-aalis sa `DEFAULT_IGNORE`)
- README: Limitasyon section updated (single-level path matching,
  per-entry `--isama` limitation)
- Split: `test_old_o_i_removed` → `test_old_o_removed` +
  `test_old_i_was_ignore_now_isama`

### Nabago

- `should_ignore()` ay tumatanggap na ng `rel_path` parameter
  (backward compat: default `""`)
- `generate_tree()` ay may bagong `include_patterns` parameter
- Priority order: `--isama` > `-w` > `.gitignore` > `DEFAULT_IGNORE`

### Migration mula v0.5.0

- Walang breaking changes
- Backward compat: `-w "file.txt"` (basename-only patterns) ay gumagana pa rin
- Bagong available: path-based `-w`, `-i/--isama`

---

## [0.5.0] — 2026-12-23

### ⚠️ Bumabasag na Pagbabago

- **Flag renames (Filipino forms):**
  - `-b, --labas` → `-r, --resulta`
  - `--isama-output` → `--isama-resulta`
  - Ang mga lumang Filipino forms ay tinanggal — gamitin ang bago
- **GitHub repo rename:** `LakanHaraya/dirstructgen` → `LakanHaraya/sangaylikha`
  * Ang mga lumang URL (clone, web, API) ay isina-auto-redirect sa bagong URL
  * Pinapayuhan: `git remote set-url origin https://github.com/LakanHaraya/sangaylikha.git`

### Nabago

- Flag `-b, --labas` → `-r, --resulta`
- Flag `--isama-output` → `--isama-resulta`
- Flag `--verbose` → `--masalita` (Filipino form); `--verbose` ay nananatiling English alias
- Badge URLs: updated sa bagong repo name
- README internal links: updated sa bagong repo name
- Clone URL: `dirstructgen.git` → `sangaylikha.git`
- `pyproject.toml`: nadagdag ang `[project.urls]` section
- Help output: may `SINTAKSIS:` section na (GNU-style: `[MGA OPSIYON]...`, `{? | ...}`)
- Help output: may value placeholders sa flags (`<DIR>`, `<FILE>`, `<PAT>...`, `<TEXT>`, `<auto|fil|en>`, `[PAKSA]`)

### Inayos

- README CI matrix: "6 na jobs" → "7 na jobs"
- README Project structure: `dirstructgen/` → `sangaylikha/`

### Nadagdag

- Bagong `## Sintaksis` section sa README
- Bagong `help.syntax.*`, `syntax.*` locale strings
- Bagong tests: `test_short_resulta`, `test_isama_resulta`, `test_masalita`, `test_old_labas_removed`, `test_old_isama_output_removed`

### Tinanggal

- `## English Compatibility` section sa README
  (English aliases ay gumagana pa rin sa code, pero undocumented na)

### Migration mula v0.4.0

- `sangaylikha -b out.md` → `sangaylikha -r out.md`
- `sangaylikha --labas out.md` → `sangaylikha --resulta out.md`
- `sangaylikha --isama-output` → `sangaylikha --isama-resulta`
- `sangaylikha --verbose` → `sangaylikha --masalita` (o gamitin ang `--verbose` — English alias, gumagana pa)
- `git remote set-url origin https://github.com/LakanHaraya/sangaylikha.git`

---

## [0.4.0] — 2026-12-22

### ⚠️ Bumabasag na Pagbabago

- **Package rename:** `dirstructgen` → `sangaylikha`. Ang `from dirstructgen import X` ay hindi na gumagana. Gamitin ang `from sangaylikha import X`.
- **`--bersyon` → `--bersiyon`:** Filipino spelling fix. Ang `--bersyon` ay hindi na gumagana.
- **`requires-python: >=3.11`:** Tinanggal ang Python 3.9 at 3.10 dahil EOL na.

### Nabago

- Package name: `dirstructgen` → `sangaylikha`
- `[project.scripts]`: `sangaylikha` at `dirstructgen` → parehong `sangaylikha.cli:main`
- `requires-python`: `>=3.9` → `>=3.11`
- Ruff `target-version`: `py39` → `py311`
- CI matrix: 7 jobs (Ubuntu 3.11–3.15, Windows 3.12, macOS 3.12)

### Inayos

- `--bersyon` → `--bersiyon` (Filipino spelling)

### Tinanggal
- Python 3.9 at 3.10 sa CI (EOL na)

### Migration mula v0.3.0

- `from dirstructgen import X` → `from sangaylikha import X`
- `sangaylikha --bersyon` → `sangaylikha --bersiyon`
- Python 3.9 o 3.10: i-upgrade sa 3.11+

---

## [0.3.0] — 2026-12-21

### ⚠️ Bumabasag na Pagbabago

- **Filipino-first pivot.** Filipino na ang default na wika. Para sa
  English: `-k en` o `LNDH_LANG=en`.
- **Bagong primary command: `sangaylikha`.** Ang `dirstructgen` ay
  nananatiling English alias; ang `tangkay` ay tinanggal.
- **Bagong short flags (Filipino-first).** Ito ang mga pagbabago:
  - `-l` = `--landas` (dating `-p`)
  - `-b` = `--labas` (dating `-o`)
  - `-w` = `--balewala` (dating `-i`)
  - `-p` = `--pamagat` (dating `-t`)
  - `-t` = `--tulong` (dating `-h`; ang `-h` ay nananatiling compatible)
  - `-k` = `--wika` (bago)
- **Tinanggal ang English short flags** `-o` at `-i`. Gamitin ang
  `--output` / `--ignore` long form.
- **System locale vars ay hindi na ginagamit** (`LANG`, `LC_ALL`,
  `LC_MESSAGES`, `LANGUAGE`). Ang `LNDH_LANG` lamang ang override.

### Nadagdag

- Bagong short flag `-k` para sa `--wika`.
- Bagong short flag `-l` para sa `--landas`.
- Bagong short flag `-b` para sa `--labas`.
- Bagong short flag `-w` para sa `--balewala`.
- Bagong short flag `-p` para sa `--pamagat`.
- Bagong short flag `-t` para sa `--tulong`.
- `[project.optional-dependencies]` dev group: `pip install -e ".[dev]"`.
- Python 3.15 at macOS sa CI matrix (6 na jobs).
- Bagong `tests/test_cli.py` na may 18 na tests.
- 3 bagong tests sa `tests/test_core.py` para sa i18n detection.

### Inayos

- Ruff format sa 13 files (docstring indentation).

### Tinanggal

- `tangkay` command (Filipino alias sa v0.2.1).
- English short flags `-o` at `-i`.
- `LANG`, `LC_ALL`, `LC_MESSAGES`, `LANGUAGE` sa auto-detection.

### Migration mula v0.2.1

- `dirstructgen -p src/` → `sangaylikha -l src/` (o `dirstructgen --path src/`)
- `dirstructgen -o out.md` → `sangaylikha -b out.md` (o `dirstructgen --output out.md`)
- `dirstructgen -i build` → `sangaylikha -w build` (o `dirstructgen --ignore build`)
- `dirstructgen -t "Title"` → `sangaylikha -p "Title"` (o `dirstructgen --title "Title"`)
- `tangkay` → `sangaylikha`
- Default output: Filipino (para English: `-k en` o `LNDH_LANG=en`)

---

## [0.2.1] — 2026-12-13

### Inayos
- **Symlink infinite loop** — ang `generate_tree()` ay hindi na sumusunod sa mga symlink; ipinapakita na lang ang `-> target` marker. Dati, ang circular symlink (hal. `A/back_ref -> A`) ay nagdudulot ng hang o `RecursionError`.
- **UP015** — tinanggal ang redundant na mode argument sa `open()` (`ignore.py`).

### Nadagdag
- GitHub Actions CI — lint, format, at tests sa Ubuntu (Python 3.9, 3.11, 3.12) at Windows (3.11).
- CI badge sa README.
- 3 bagong symlink test (`tests/test_symlink.py`) — may auto-skip sa mga platform na walang symlink privileges.

---

## [0.2.0] — 2026-12-12

### Nadagdag
- Flat package layout (`dirstructgen/`, walang `src/`) — tugma sa LNDH engineering philosophy
- CLI na may **English + Filipino flag aliases**:
  - `--path` / `--landas`
  - `--output` / `--labas`
  - `--ignore` / `--balewala`
  - `--title` / `--pamagat`
  - `--no-gitignore` / `--huwag-gitignore`
  - `--include-output` / `--isama-output`
  - `--lang` / `--wika`
  - `--version` / `--bersyon`
  - `--help` / `--tulong`
- Dict-based i18n (English at Filipino) — zero dependencies, walang gettext
- Auto-detection ng wika gamit ang env vars: `LNDH_LANG` → `LANGUAGE` → `LC_ALL` → `LC_MESSAGES` → `LANG` → `en`
- Entry points: `dirstructgen` at `tangkay` (parehong command)
- `pyproject.toml` para sa `pip install -e .`
- 9 na smoke test gamit ang `pytest`
- VSCode configs (`.vscode/settings.json`, `.vscode/launch.json`)
- MIT license
- `CHANGELOG.md` (ang file na ito)

### Inayos
- **Tinanggal ang context-help noise** — dati, bawat invocation ay nagpi-print ng 15-linyang help box; ngayon, `--verbose` lang
- **Napuno na ang `DEFAULT_IGNORE`** — dating walang laman, ngayon may 15+ entries kasama ang `.pio` (mahalaga para sa LNDH/PlatformIO), `.git`, `__pycache__`, `node_modules`, `.venv`, atbp.
- **Suporta sa `fnmatch` glob** — dating exact-match lang ang `should_ignore()`, kaya hindi gumagana ang `*.pyc`; ngayon, gumagana na
- **Inayos ang success message** — dating "Nalikha ang direktoryo" (mali, file ang nilikha); ngayon "Nalikha: \<path>"
- **Inayos ang `--include-output` timing** — dating gumagawa ng empty file para lang lumitaw sa tree; ngayon, direktang ipinapasa sa `generate_tree()` bilang `include_name`
- **Nadagdag ang path validation** — may malinaw na error kung wala ang path o hindi direktoryo
- **Inayos ang `--help <option>`** — gumagana na para sa lahat ng option, kasama ang Filipino aliases

### Tinanggal
- `dirstructgen.cmd` (Windows-only wrapper) — pinalitan ng `pip install -e .` na nagbibigay ng `dirstructgen` command sa lahat ng platforms
- Dead code: `print_detailed_help()`, `output_exclude` comments, `touch_output_file()` (ipinalit sa logic sa `save_markdown()`)
- Duplicate argv parsing sa `dirstructgen_help.py` — isang source of truth na lang (`argparse`)

### Nabago
- Estruktura ng file: 5 flat scripts → 11 na file sa isang package
- `print_context_help` ay `--verbose`-only na (dating bawat run)
- Default title ay sumusunod sa `--lang` (English: "Directory Structure", Filipino: "Estruktura ng Direktoryo")

---

## [0.1.0] — 2025-07-06

### Nadagdag
- Inisyal na bersiyon
- Simpleng tree generation (recursive)
- Markdown output
- `.gitignore` loading (root-only)
- Custom ignore patterns via `-i`
- Custom title via `-t`
- `--no-gitignore` flag
- `--include-output` flag
- Help system (`?`, `--help`, `--help <option>`)
- Version display (`-v`)
- Windows batch wrapper (`dirstructgen.cmd`)

---

## Paano Mag-ambag sa Talaang Ito

Sa bawat pull request, idagdag ang iyong pagbabago sa seksiyong
`[Hindi pa nailalabas]` sa ilalim ng tamang kategorya:

- **Nadagdag** — bagong katangian
- **Inayos** — pag-aayos ng bug
- **Nabago** — pagbabago sa umiiral na behavior
- **Tinanggal** — tinanggal na katangian
- **Lulumain** — (deprecated) malapit nang tanggalin
- **Seguridad** — pag-aayos ng vulnerability

Kapag naglabas ng bagong bersiyon, palitan ang `[Hindi pa nailalabas]`
ng `[X.Y.Z] — YYYY-MM-DD` at gumawa ng bagong `[Hindi pa nailalabas]`
sa itaas.