# Pagbubukod — Ignore Rules

Ang gabay sa kung paano tinutukoy ng sangaylikha ang mga file at
folder na babalewalain. Mahalaga ito kung may mga directory na
hindi mo nais ipakita sa tree documentation.

## Priority — Alin ang mas nananaig

Kung may conflict sa pagitan ng sources, ito ang priority (pinakamataas
sa pinakamababa):

1. **`-i/--isama`** — force-include (nananaig sa lahat)
2. **`-w/--balewala`** — custom exclude patterns
3. **`.treeignore`** — tree-specific ignore (root at nested)
4. **`.gitignore`** — general ignore (root at nested)
5. **Built-in defaults** — pinakamababa

Ang `-i` ay palaging nananaig — kung tumugma ang pattern, isasama ang
entry kahit nasa `DEFAULT_IGNORE`, `.treeignore`, `.gitignore`, o `-w` pa.

Ang `-w`, `.treeignore`, `.gitignore`, at `DEFAULT_IGNORE` ay **additive**
— kung tumugma sa alinman, ignored ang entry. Walang override sa
pagitan nila (negation support ay nasa Limitasyon).

## Built-in defaults — Mga awtomatikong babalewalain

Ito ang mga pattern na awtomatikong babalewalain, kahit walang
configuration:

```text
.git                *.egg-info              .vscode
.svn                .venv                   .DS_Store
.hg                 venv                    Thumbs.db
__pycache__         env                     .pio
*.pyc               node_modules            build
*.pyo               .idea                   dist
```

**Tandaan:** Ang `--huwag-gitignore` at `--huwag-treeignore` ay hindi
nag-aalis sa built-in defaults o sa custom patterns. Pinipigilan lang
nito ang pag-load ng kani-kanilang ignore files. Kung gusto mong isama
ang isang pattern na nasa defaults (hal. `.vscode`), gamitin ang
`-i .vscode`.

## Custom patterns (`-w`) — Paano magdagdag ng sariling rules

Dalawang paraan para gamitin ang `-w`:

### Basename match — Pangalan lang

```bash
sangaylikha -w build dist "*.log"
```

Ito ay tumutugma sa **kahit saan** sa tree. Halimbawa, ang `*.log` ay
babalewalain ang lahat ng `.log` files kahit saang depth.

### Path-based match — Specific location

```bash
sangaylikha -w "assets/img/logo.png"
sangaylikha -w "src/lib"
sangaylikha -w "src/*.log"
```

Ito ay **Git-like semantics**:

- **May slash** → root-relative path match
- **Leading slash** (`/file.txt`) → root-only (hindi kasama ang subdirectory)
- **Single-level `*`** → hindi tumutugma sa `/` (hindi kasama ang subdirectory)
- **Backslash** (`\`) → normalized sa `/` (Windows-friendly)

## Nested `.gitignore` — Iba't ibang `.gitignore` sa subdirectories

Binabasa ng sangaylikha ang **lahat ng `.gitignore`** sa tree — hindi
lang ang root `.gitignore`. Ang bawat isa ay **sumasaklaw (scoped)** sa kaniyang
directory.

### Paano gumagana ang pagsasaklaw (scoping)

Ang pattern sa `lib/.gitignore` ay tumutugma lang sa loob ng `lib/`:

```text
scan_root/
├── .gitignore              # root patterns
├── lib/
│   ├── .gitignore          # may "private"
│   ├── private/            # IGNORED (scope: lib)
│   └── public/
└── other/
    └── private/            # HINDI ignored (outside lib/ scope)
```

Ang `private` sa `lib/.gitignore` ay:

- Tumutugma sa `lib/private/`
- Hindi tumutugma sa `other/private/`
- Hindi tumutugma sa root `private/`

### Halimbawa

```text
project/
├── .gitignore              # "*.log"
├── app.log                 # IGNORED (root pattern)
├── lib/
│   ├── .gitignore          # "private/"
│   ├── private/
│   │   └── secret.txt      # IGNORED (lib scope)
│   ├── debug.log           # IGNORED (root "*.log" applies everywhere)
│   └── public/
│       └── info.txt        # VISIBLE
└── other/
    └── private/
        └── visible.txt     # VISIBLE (hindi "private" sa root .gitignore)
```

### Path-based patterns sa nested `.gitignore`

Ang path-based pattern ay relative sa `.gitignore` location:

```text
lib/.gitignore:
  src/secret.txt

lib/src/secret.txt   → IGNORED (relative sa lib/)
```

Ito ay Git-like semantics — tugma sa actual na Git behavior.

### Interaction sa ibang sources

| Source | Nested `.gitignore` |
|---|---|
| `-i/--isama` | Nananaig — force-include kahit na may nested `.gitignore` |
| `-w/--balewala` | Additive — parehong gumagana |
| Root `.gitignore` | Additive — parehong gumagana |
| `DEFAULT_IGNORE` | Additive — parehong gumagana |
| `--huwag-gitignore` | Disables lahat (root + nested) |

### Edge case: `.venv/.gitignore`

Ang Python virtual environment ay madalas may sariling `.gitignore` na may
`*` pattern (ignore lahat ng laman). Kung `-i .venv` (force-include ang
directory), ang `.venv/.gitignore` ay mag-i-ignore pa rin sa contents.

Ito ay **tamang Git semantics** — ang `.venv/.gitignore` ay nagsasabing
"ignore everything in this directory".

Kung gusto mong ipakita ang `.venv/` contents:

```bash
# Force-include ang lahat ng .venv contents
sangaylikha -i .venv ".venv/*"

# o i-disable lahat ng .gitignore
sangaylikha -i .venv --huwag-gitignore
```

## Ang `.treeignore` — Project-specific ignore rules

Ang `.treeignore` ay isang **hiwalay na ignore file** na partikular
para sa sangaylikha. Ito ay katulad ng `.gitignore` ngunit hiwalay ang
file — para sa tree-specific rules.

### Bakit may hiwalay na file?

| Scenario | `.gitignore` | `.treeignore` |
|---|---|---|
| Gusto mong i-exclude ang `build/` mula sa Git **at** tree | ✅ | — |
| Gusto mong i-exclude ang `build/` mula sa tree **pero** iko-commit sa Git | — | ✅ |
| Gusto mong i-exclude ang `docs/internal/` mula sa tree output, pero nasa Git | — | ✅ |
| Gusto mong i-exclude ang `.vscode/` mula sa tree pero may team setup docs | — | ✅ |

### Semantics — Kapareho ng `.gitignore`

Ang `.treeignore` ay may parehong syntax at semantics ng `.gitignore`:

- **Root at nested** — binabasa ang lahat ng `.treeignore` sa tree
- **Per-directory scoped** — ang pattern sa `lib/.treeignore` ay tumutugma
  lang sa loob ng `lib/`
- **Basename at path-based patterns** — pareho ng `.gitignore`
- **Comments (`#`) at blank lines** — ignored

### Additive — Pareho ng `.gitignore`

Ang `.treeignore` at `.gitignore` ay **additive** — pareho silang
nag-a-apply (kung may existing files). Walang override sa pagitan nila:

```text
scan_root/
├── .gitignore          # may "build"
├── .treeignore         # may "docs"
├── build/              # IGNORED (via .gitignore)
├── docs/               # IGNORED (via .treeignore)
└── public/             # VISIBLE
```

Default behavior: **both loaded** (kung existing ang files).

### Pag-disable ng `.treeignore`

Gamitin ang `--huwag-treeignore` / `--no-treeignore`:

```bash
sangaylikha --huwag-treeignore
```

**Tandaan:** Ang `--huwag-gitignore` ay para sa `.gitignore` **lang**.
Hindi nito na-disable ang `.treeignore` — gamitin ang
`--huwag-treeignore` para doon.

| Command | `.gitignore` | `.treeignore` |
|---|---|---|
| `sangaylikha` | ✅ Loaded | ✅ Loaded |
| `sangaylikha --huwag-gitignore` | ❌ Disabled | ✅ Loaded |
| `sangaylikha --huwag-treeignore` | ✅ Loaded | ❌ Disabled |
| `sangaylikha --huwag-gitignore --huwag-treeignore` | ❌ Disabled | ❌ Disabled |

### Halimbawa

```text
project/
├── .gitignore          # "build"
├── .treeignore         # "docs/internal"
├── build/              # IGNORED (.gitignore)
├── docs/
│   ├── internal/       # IGNORED (.treeignore)
│   └── public/         # VISIBLE
└── README.md           # VISIBLE
```

### Interaction sa ibang sources

| Source | `.treeignore` |
|---|---|
| `-i/--isama` | Nananaig — force-include kahit na may `.treeignore` |
| `-w/--balewala` | Additive — parehong gumagana |
| `.gitignore` | Additive — parehong gumagana |
| `DEFAULT_IGNORE` | Additive — parehong gumagana |
| `--huwag-treeignore` | Disables `.treeignore` only |
| `--huwag-gitignore` | Hindi naapektuhan ang `.treeignore` |

---

## Force-include (`-i`) — Paano isama ang nasa ignore

Kung may pattern na nasa `DEFAULT_IGNORE` o `.gitignore` pero gusto
mong isama sa output:

```bash
sangaylikha -i .vscode
sangaylikha -i .pio .vscode
sangaylikha -i "src/lib"
```

Ang `-i` ay tumatanggap ng maramihang patterns (space-separated).

### Limitasyon ng `-i`

Ang `-i` ay **per-entry filter**, hindi path traversal. Kung ignored
ang parent directory, hindi narating ang child — kaya hindi ito
ma-force-include ng `-i` nang mag-isa.

**Workaround:** i-include din ang parent:

```bash
sangaylikha -i .vscode -i .vscode/settings.json
```

### Isama lahat gamit ang `"*"`

Kung gusto mong isama ang **lahat ng files** (kasama ang `.git`, `.venv`,
at lahat ng nasa `DEFAULT_IGNORE`):

```bash
sangaylikha -i "*"
```

Ang `"*"` ay tumutugma sa lahat ng basenames. Dahil `-i` > `-w` priority, hindi ito maaapektuhan ng `-w` patterns.

Halimbawa: kung gusto mong **"lahat except `.log` files"**, gamitin ang specific `-i` pattern:

```bash
sangaylikha -i "src/*" -w "*.log"
```

## Quote ang patterns na may espasyo

Kung may espasyo sa filename o folder name, i-quote:

```bash
sangaylikha -w "spaces in names" "my file.txt"
sangaylikha -l "C:\Users\dima\Documents\My Folder"
```

I-quote din ang glob patterns (`*.log`) upang ang sangaylikha ang
tumugma sa mga pangalan, sa halip na ang shell ang mag-expand.

## Limitasyon — Ano ang hindi pa kayang gawin

Ang kasalukuyang ignore system ay simpleng pattern reader — hindi
ganap na implementasyon ng Git ignore specification:

- **`**/` wildcards** — hindi pa sinusuportahan (single-level lang)
- **Negation patterns** (`!important.log`) — hindi pa sinusuportahan
- **`--isama` per-entry** — hindi path traversal (kung ignored ang parent, hindi narating ang child)

Tingnan ang [Tatahakin](tatahakin.md) para sa mga pinaplanong pagpapahusay.

---

**Naliligaw?** Tingnan ang [Paggamit](paggamit.md) para sa flag details, o [README](../README.md) para sa overview.