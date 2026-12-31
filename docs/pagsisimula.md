# Pagsisimula — Unang Hakbang

Ang gabay para sa bagong user ng sangaylikha. Kung alam mo na kung
paano gamitin ang tool, tingnan ang [Paggamit](paggamit.md).

## Ano ang sangaylikha?

Ang **sangaylikha** ay isang zero-runtime-dependency Python CLI na
sumusuri ng directory at gumagawa ng Markdown tree structure. 
Filipino-muna: Filipino ang default na wika at ang mga pangunahing
command.

Dinisenyo ito para sa mabilis na pagdodokumento ng mga project folder,
source-code repository, at iba pang directory structure.

## Mga kinakailangan

- Python **3.11 o mas bago**.
- `pip` para sa installation.

Walang third-party runtime dependency ang sangaylikha. Ginagamit
lamang nito ang Python standard library sa normal na paggamit.

## Installation

Kunin muna ang repository:

```bash
git clone https://github.com/LakanHaraya/sangaylikha.git
cd sangaylikha
python -m pip install -e .
```

Pagkatapos, maaari nang gamitin ang `sangaylikha` command:

```bash
sangaylikha --tulong
```

Ang editable installation ay kapaki-pakinabang habang nagde-develop
dahil ang mga pagbabago sa source package ay agad na magagamit nang
hindi muling nag-i-install.

Para sa development setup (tests, lint), tingnan ang
[Pagpapaunlad](pagpapaunlad.md).

## Unang paggamit

Bumuo ng `DIREKTORYO.md` mula sa kasalukuyang directory:

```bash
sangaylikha
```

I-scan ang isang partikular na directory:

```bash
sangaylikha -l ./src
```

## Mga karaniwang halimbawa

```bash
# Default: i-scan ang ., DIREKTORYO.md
sangaylikha

# May custom title at output file
sangaylikha -l src/ -r docs/TREE.md -p "Estruktura ng Proyekto"

# Force-include ang .vscode (nasa DEFAULT_IGNORE)
sangaylikha -i .vscode

# Quick help
sangaylikha ?

# Full help
sangaylikha --tulong
```

## Saan susunod?

| Kung gusto mong... | Tingnan ang... |
|---|---|
| Matutunan ang lahat ng flags | [Paggamit](paggamit.md) |
| I-customize ang ignore rules | [Pagbubukod](pagbubukod.md) |
| Baguhin ang wika | [Wika](wika.md) |
| I-customize ang output | [Resulta](resulta.md) |
| Mag-ambag sa development | [Pagpapaunlad](pagpapaunlad.md) |
| Tingnan ang roadmap | [Tatahakin](tatahakin.md) |

---

**Naliligaw?** Tingnan ang [README](../README.md) para sa overview.