# sangaylikha

[![CI](https://github.com/LakanHaraya/sangaylikha/actions/workflows/ci.yml/badge.svg)](https://github.com/LakanHaraya/sangaylikha/actions/workflows/ci.yml)
[![Version](https://img.shields.io/github/v/tag/LakanHaraya/sangaylikha)](https://github.com/LakanHaraya/sangaylikha/tags)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-purple)](https://github.com/LakanHaraya/sangaylikha)
[![Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)](https://github.com/LakanHaraya/sangaylikha)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Ang **sangaylikha** ay isang zero-runtime-dependency Python CLI na sumusuri ng directory at gumagawa ng Markdown tree structure. Filipino-muna: Filipino ang default na wika at ang mga pangunahing command.

## Mga tampok

- Bumubuo ng nababasang directory tree sa Markdown.
- Filipino ang default na wika; English ay available bilang explicit override.
- Awtomatikong kumukuha ng ignore patterns mula sa `.gitignore` (root at nested) at `.treeignore`.
- Path-based ignore patterns (Git-like), may glob support.
- Force-include patterns (`-i/--isama`).
- Ipinapakita ang symbolic links bilang `link -> target` (hindi sinusundan).
- Lumilikha ng output directory kung hindi pa ito umiiral.

## Dokumentasyon

Masusing gabay para sa bawat aspekto ng tool:

| Dokumento | Nilalaman |
|---|---|
| **[Pagsisimula](docs/pagsisimula.md)** | Unang hakbang para sa bagong user |
| [Paggamit](docs/paggamit.md) | CLI options, exit codes, at mga halimbawa |
| [Pagbubukod](docs/pagbubukod.md) | Ignore rules, priority, at patterns |
| [Wika](docs/wika.md) | Language detection, override |
| [Resulta](docs/resulta.md) | Output format, at symbolic links |
| [Pagpapaunlad](docs/pagpapaunlad.md) | Development setup, tests, CI, at pag-aambag |
| [Tatahakin](docs/tatahakin.md) | Ang mga pinaplano, isinasaalang-alang, at wala sa saklaw |

## Changelog

Tingnan ang [CHANGELOG.md](CHANGELOG.md) para sa tala ng mga pagbabago sa bawat bersiyon.

## Lisensiya

Ipinamamahagi ang sangaylikha sa ilalim ng **MIT License**. Tingnan ang [LICENSE](LICENSE) para sa buong teksto.