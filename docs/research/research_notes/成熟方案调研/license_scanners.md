# Tools that find licenses inside installed Python packages

Research date and access date for every source: 2026-12-26.

## How to read this note

- **No web page was read as full text.** The web tool gave a small model's summary of each page. Long pages were cut off. Search results are summaries of snippets.
- Marks after a statement:
  - **[page N]** = from the tool's summary of source N.
  - **[search N]** = only from a search result summary. Treat as unverified.
  - **[mine]** = my own conclusion.
  - **[unverified]** = not confirmed by any source.
  - **[local]** = from the project's own note of its word search.
- Kind of evidence: **project claim** (the maker's docs or release notes), **data** (registry metadata, counts, source code), **user report** (one person or one project).
- Nothing was installed, downloaded or run. No tool was tested.
- I saw no web page text that was addressed to an AI model.

## Result in short

1. **Only ScanCode, and Provenant (a young Rust port of it), claim to do clearly better than the word search** on reading file contents with line numbers. [mine]
2. **Try first: `scancode-toolkit-mini` 33.0.0**, with `libmagic` from Homebrew (macOS) or apt (Linux), in an environment of its own. [mine]
3. **It brings licenses outside the project's list** (LGPL, Artistic or GPL, "public domain" terms). Also, two of its own wheels declare no license in their PyPI data. The owner has to decide before an install. See "Licenses that the first choice brings".
4. **On Apple silicon the official pages disagree.** One page says no native support and no pip on ARM. Newer work says pip works. Nobody has tested it for this project. [page 3, 4, 7; search 8]
5. **No tool I found solves two limits:** copied code with no notice (needs snippet matching against a service; the free public one is suspended), and whether a part named in an SBOM is really inside this platform's files. [search 60, page 59, mine]
6. **Archives** are not opened by the mini install. [page 17, mine]
7. A tool does not replace judgement. ScanCode has known false alarms. [search 12] Keep the word search as a cross-check for one round, then compare. [mine]

## Candidates side by side

"Contents" means it reads license text in files, not only package data.

| Tool | Tool's license | Latest release | Use (number) | Contents? | File and line? | Fit |
|---|---|---|---|---|---|---|
| ScanCode Toolkit / mini | Apache-2.0; data CC-BY-4.0 | 33.0.0, 2026-12-01 | 130,418 and 30,554 PyPI downloads a month; 2.7k stars | Yes, text and strings of binaries | File and line | **Fits best** |
| Provenant | Apache-2.0; data CC-BY-4.0 | 1.0.20, 2026-12-22 | 49 stars | Yes (project claim) | Unverified | Watch; too little use |
| Trivy `--license-full` | Apache-2.0 | 0.77.0, 2026-12-01 | 41.4k stars; 155,397 Homebrew installs a year | Text files only | File, no line | Partial; second opinion |
| Syft + Grant | Apache-2.0 | 1.58.0 and 0.8.1, 2026-12-16 | Syft 10.1k stars; Grant 202 | Only files with license-like names | File, no line [unverified] | Partial |
| ORT | Apache-2.0 | 102.0.0, 2026-12-17 | 2.1k stars | Through ScanCode | Through ScanCode | Does not fit: too large |
| FOSSology | GPL-2.0 (some LGPL-2.1) | 4.8.0, 2026-12-24 | 1.1k stars | Yes | [unverified] | Does not fit: server, license |
| pip-licenses | MIT | 6.0.2, 2026-12-12 | 5.9 million a month | Package data and its license files | File, no line | Package data only |
| pip-licenses-cli | MIT | 4.1.0, 2026-05-06 | 156,405 a month | As above | File, no line | Package data only |
| licensecheck (PyPI) | MIT | 2026.0.8, 2026-06-18 | 447,994 a month | No | No | Does not fit |
| liccheck | Apache | 0.9.2, 2023-09-22 | 1.8 million a month | No | No | Does not fit |
| uv | n/a | no license command | n/a | n/a | n/a | Does not exist |
| cyclonedx-py (`cyclonedx-bom`) | Apache-2.0 | 9.0.2, 2026-12-01 | 2.45 million a month | Package data; can gather license texts | No line [mine] | Makes a list, not a search |
| licensee | MIT | 10.1.0, 2026-08-07 | 927 stars; 107 Homebrew installs a year | One project's license files | No line [unverified] | Does not fit alone |
| askalono | Apache-2.0 | 0.5.0, 2024-10-22 | 274 stars | Yes (`crawl`) | [unverified] | Does not fit: unmaintained |
| google/licenseclassifier | Apache-2.0 | 2.0.0, 2022-09-16 | 352 stars | One file at a time | Offset | A library, used by Trivy and Grant |
| go-license-detector | Apache-2.0 | 4.3.0, 2021-07-06 | 144 stars | Root folder only | No | Does not fit |
| App-Licensecheck (Debian, Perl) | AGPL-3.0 | 3.3.10, 2026-04-06 | not found | Source files | [unverified] | License outside the list |
| REUSE | GPL-3.0-or-later and others | 6.3.0, 2026-10-30 | 1.5 million a month | A project's own declarations | n/a | Different job |
| SCANOSS client | MIT | [unverified] | [unverified] | Snippet matching | [unverified] | Needs a service; free one suspended |

Use numbers are data from pypistats, GitHub and Homebrew. Download counts include automated installs. [mine]

## What each tool does on the limits of the word search

| Limit | ScanCode | Trivy | Syft + Grant | pip-licenses |
|---|---|---|---|---|
| Unlisted license text | Much better: over 2,000 license texts (project claim) [page 20] | Better for common licenses; a threshold of 0.9 [page 24] | As Trivy (same classifier) [page 36] | No |
| Notice file in the package folder | Yes, every file [mine] | Yes, `.txt`/`.md` and others [page 25] | Only names like `LICENSE`, `NOTICE.*`, `COPYING` [page 36, 37] | Unclear (see below) |
| Comment at top of source file | Yes [page 9] | Only full license or header texts [page 27, mine] | No, name filter [mine] | No |
| Compiled files | Reads printable strings (ASCII and UTF-16) [page 10, 11] | No [page 25, 29] | No [page 34] | No |
| Font table | No font handling; may see the text as strings [page 10, mine] | No [mine] | No [mine] | No |
| Archive inside a package | Needs a separate extract step [mine] | [unverified] | [unverified] | No |
| Copied code, no notice | No | No | No | No |
| SBOM part really inside? | No [mine] | No [mine] | No [mine] | No |

## ScanCode Toolkit (`scancode-toolkit`, `scancode-toolkit-mini`)

**License.** Code Apache-2.0. License data CC-BY-4.0. Third-party parts in the source tree include LGPL and GPL. [page 1, 2, project claim]

**Maintainer and release.** AboutCode / nexB. v33.0.0, 2026-12-01. [page 5, data]

**Use.** PyPI downloads last month: 130,418 (full), 30,554 (mini). 2.7k GitHub stars. [page 1, 13, 14, data]

**Fit.**
- Reads file contents. Each match has `start_line` and `end_line`. `--license-text` adds the matched text. [page 9]
- Notice files and source comments: it scans every text file, and detects texts, notices, tags and references. [page 9, mine]
- Compiled files: for binaries it extracts printable strings, ASCII and UTF-16, minimum length 4. Non-ASCII is lost. [page 10, 11, data: source code]
- Fonts: no font-specific code. A TrueType file is probably treated as binary and its strings read. [page 10, 12, mine] Not tested. The `codicon` fonts in this project name no license in their name table, so no tool can find one there. [local, mine]
- Archives: extraction is a separate package (`extractcode`). The mini install does not require it. [page 16, 17, mine]
- `--package` reads package manifests. Whether it reads installed `.dist-info` folders was not on the page. [page 9, unverified]

**Install.** Python 3.10 or later. [page 17] pip, release archive, or Docker. [page 3]
- macOS arm64, the sources disagree:
  - Install page: x86-64 only; use emulation; pip does not work on ARM. [page 3, project claim]
  - v33.0.0rc1 notes: adds ARM support for Linux and macOS in archives and wheels. [page 6, project claim]
  - A maintainer wrote on 2026-08-28 that pip install is supported since pull request 4847. [page 7]
  - That change uses placeholder ("dummy") wheels and a system `libmagic`. [page 4] The arm64 wheels of `typecode-libmagic`, `extractcode-7z` and `extractcode-libarchive` on PyPI are only 1 to 2 KB. [page 15, data]
  - A downstream report says the `typecode-libmagic` arm64 wheel is an empty stub and its macOS jobs still failed. [search 8, user report]
  - The release archives for macOS do not name a processor type. [page 5, data]
- The plugin that uses a system `libmagic` has fixed Homebrew paths for macOS (`/opt/homebrew/...`) and paths for Debian-family and Red Hat-family Linux. [page 18, data: source code on the main branch; I did not confirm it matches the released wheel]
- `intbitset` 4.1.2 and `cyseq` have macOS arm64 wheels. [page 19, 21, data]
- `pluggy<1.7.0` is required. The product environment has pluggy 1.7.0, so ScanCode needs an environment of its own. [page 17, local, mine]

**Time.** I found no timing for a folder of this size. Old doc examples: 41 files in 38 seconds with 2 processes. [search 22] Do not use this as an estimate. [mine] The data wheel `licensedcode-index` is 96.6 MB. [page 20, data]

**Output.** JSON and other structured formats. [page 9] SPDX and CycloneDX outputs: [unverified], not on a page I fetched.

**What leaves the machine.** Nothing in the docs I read says a scan calls a service. [unverified] The package requires `requests`. [page 17]

**Cost.** Free. [mine]

**Criticism.**
- False alarms from short or weak rules: a bare URL or the word "GPL" in a binary. [search 12, user reports and a project plan]
- A GPL-3 rule matched text with no version number (2026); a GPL-2.0 header also gave extra matches. [search 12, user reports]
- A 2019 university comparison of six scanners reported many ScanCode false positives. [search 23] I could not read the PDF.
- Install failures on Apple silicon in older versions. [search 24, user reports]

## Provenant

A Rust port of ScanCode's engine that uses ScanCode's license data. [page 38, 40]
- Apache-2.0; data CC-BY-4.0. [page 38]
- v1.0.20, 2026-12-22, with a macOS arm64 binary and Linux binaries. [page 39, data] One program, no Python packages. [mine]
- 49 stars. [page 38, data]
- The project says AI agents wrote most of its 300,000 and more lines, mostly in about four months, and that it is about 20 times faster than ScanCode on average. [page 40, project claim]
- A source file indexed on docs.rs shows it reads font name tables (license description and license URL). [search 41]
- Started in early 2025. Renamed in March 2026 after nexB raised trademark and attribution concerns. [page 40]
- Judgement: it answers the install and font problems on paper. It does not yet show "use by others". [mine] Parts built into the binary (Rust crates) were not checked.

## Trivy

- Apache-2.0, Aqua Security. v0.77.0, 2026-12-01. 41.4k stars. [page 26, 27b, 28]
- `--license-full` scans source, Markdown, text and `LICENSE` files. Without it, only package data. [page 24] For wheels, package data comes from `.dist-info/METADATA` only. [page 29, maintainer reply, 2025-06-30]
- Files are chosen by ending or name. A file with control bytes in its first 300 bytes is skipped, so compiled files and fonts are not read. [page 25, data: source code] A maintainer also said it does not check `.so` files. [page 29]
- Paths that contain `usr/lib`, `usr/share/doc/`, `node_modules/` and some others are skipped. [page 25] This could matter on Linux if the scan root is above such a folder. [mine]
- Output has file path, name, confidence, link. No line number. [page 27, data: source code] JSON, SPDX, CycloneDX. [unverified]
- Use `rootfs` on `site-packages`. In `fs` mode a `.venv` was not picked up. [page 30, maintainer reply, 2024-05-30]
- One program; Homebrew bottles for Apple silicon and Linux ARM. [page 27b]
- Leaves the machine: anonymous usage data, on unless `--disable-telemetry`. [page 31, project claim] Other calls (version check, downloads): [unverified].
- Criticism: **supply chain attack in March 2026.** Release 0.69.4, Docker images and two GitHub Actions carried credential-stealing code. [search 32, includes the project's advisory] Pin a checked version and hash if used. [mine]
- Cost: free.
- Bundled Go modules and their licenses: not checked.

## Syft with Grant

- Apache-2.0, Anchore. Syft 1.58.0 and Grant 0.8.1, both 2026-12-16. Darwin arm64 builds. [page 33, data]
- Syft takes licenses from `METADATA`, then `License-File`, then license files in `.dist-info`. [page 35, data: source code]
- Grant also walks the folder and classifies files whose names match a pattern list: `LICENSE`, `LICENCE`, `COPYING`, `NOTICE` and license IDs. It uses Google's classifier. It skips folders named `vendor`, `build`, `dist`, `target`, `bin`, `tmp`, `.cache`, `.git`. [page 36, 37, data]
- So `ThirdPartyNotices.txt` (the debugpy case) would probably be missed: the name matches no generic pattern. [mine]
- No licenses from compiled files; the request is open. [page 34, 2025-06-30]
- Network: Syft checks for an app update on start by default. Remote license lookup is off by default. [page 42, project docs]
- Output: table and JSON. [page 43] Syft also writes SPDX and CycloneDX [unverified].
- Cost: free. Bundled Go modules: not checked.

## OSS Review Toolkit (ORT)

- Apache-2.0. 102.0.0, 2026-12-17. 2.1k stars. Needs Java 25; the page advises 8 GiB memory and 4 cores. Docker image with all tools. [page 44, 45]
- Its scanner takes an analyzer result, downloads each dependency's source, and scans that. It recommends ScanCode or FossID. [page 46] That is a different question from "what is in the installed files". [mine]
- uv projects are not supported yet; the issue is open. [page 47]
- Does not fit: it is a whole pipeline around the same scanner. [mine]

## FOSSology

- GPL-2.0, with LGPL-2.1 libraries. 4.8.0, 2026-12-24. 1.1k stars. [page 48, 49]
- A web server with PostgreSQL, Apache and PHP, or Docker. Built for Linux. [page 48]
- Does not fit: heavy for one folder, and its license is outside the list. [mine]

## Tools that read package data

- **pip-licenses** (MIT, 6.0.2, 2026-12-12, 5.9 million a month). Reads classifiers and `METADATA`; can print license and notice file texts. Needs `prettytable`. `--python` points it at another environment. [page 50, 51, 52]
  - 6.0 added other license-related files (`--with-other-files`). [page 53] I do not know which names it matches, or if it looks outside `.dist-info` for them. [unverified]
  - A fallback search limited to `.dist-info` was merged on 2026-12-22 for a later release, because a wider search picked wrong files. [page 54]
  - 6.0.2 fixed a security flaw (reading files outside the package). [page 53]
- **pip-licenses-cli** (MIT, 4.1.0, 2026-05-06). A fork by the person who now also maintains the original. Uses `pip-licenses-lib` (MIT, no required packages). [page 55, 56]
- **licensecheck** (MIT, 2026.0.8, 2026-06-18). Works from `pyproject.toml` or requirement files and seems to ask PyPI. [page 57, 58; the network use is inferred from options and dependencies]
- **liccheck** (Apache, 0.9.2, 2023-09-22). Uses `pkg_resources`; no release for three years. [page 61]
- **uv**: a `uv license` command is a draft pull request, not released. [search 62]

All of these are useful for the `METADATA` column only. None replaces the search. [mine]

## Lists of parts, one-file tools, others

- **cyclonedx-py** (Apache-2.0, 9.0.2, 2026-12-01). `environment` mode makes a CycloneDX list; `--gather-license-texts` exists. Which files it reads was not on the page. [page 63, 64, 65]
- **licensee** (MIT, 10.1.0). Ruby gem. Looks at license files, manifests and READMEs of a project. [page 66] It works on a project folder, not on a tree of 110 packages. [mine]
- **askalono** (Apache-2.0). Archived, "unmaintained" by its author. [page 67]
- **google/licenseclassifier**. One summary of the GitHub page said it is archived; the README and a January 2026 index record show no archive notice. [page 68, 69; search 70] Status [unverified].
- **go-license-detector**. Root folder and README only. Last release 2021. [page 71]
- **App-Licensecheck** (AGPL-3.0, 3.3.10, 2026-04-06). A checker for source files. [page 72]
- **REUSE**. Checks that a project declares licenses in its own files in the REUSE way. [page 73] It is not a detector for other people's packages. [mine]
- **Snippet matching (copied code with no notice).** SCANOSS sends to a service. The free public service (OSSKB) is suspended. [page 59] Users report errors from it since 2026-12-22. [search 60] SCANOSS sells access. FossID is commercial. [page 46]

## Which to try first, and with what

**First: `scancode-toolkit-mini` 33.0.0.** [mine]
- Why mini: the full package requires `extractcode[full]`, whose 7-Zip plugin declares an `unrar` license and LGPL-2.1, and on arm64 the plugin wheels are stubs anyway. [page 16, 17b, 15] Mini does not require it. [page 17]
- Steps to plan (not run): own environment; `brew install libmagic` or apt `libmagic1`; scan `site-packages` with `--license --license-text --info`, JSON output. [mine]
- Test it against the findings of the word search. The notice in `debugpy`, the CC-BY-SA comments in `secure`, the Microsoft license files, the `werkzeug` icon file and the WTFPL entry in the `ruff` SBOM are ready test cases. [local, mine]
- Keep beside it: a `find` for archives and fonts, and the reading of SBOM files with a check of what is really installed. No tool does these two better. [mine]
- **If the licenses below are refused:** the next choices are Provenant (young) or Trivy `rootfs --license-full` (no compiled files, no line numbers). [mine]

## Licenses that the first choice brings

Named, not judged. From PyPI metadata unless said.

| Part | License as declared | Source |
|---|---|---|
| `intbitset` | LGPL-3.0-or-later | [page 19b] |
| `text-unidecode` | "Artistic License"; classifiers also name GPL and GPL v2 or later | [page 74] |
| `pyahocorasick` | BSD-3-Clause and Public-Domain | [page 75] |
| `typecode-libmagic-system-provided` | a long expression with `bsd-simplified-darwin`, `public-domain`, `bsd-original`, `(bsd-new OR gpl-1.0-plus)` | [page 76] |
| `gemfileparser2` | GPL-3.0-or-later OR MIT (a choice; MIT is in the list) | [page 77] |
| `libmagic` from Homebrew (not a Python package) | BSD-2-Clause-Darwin AND BSD-2-Clause AND a Homebrew public-domain reference | [page 78] |
| `licensedcode-index` | **no license field at all** in PyPI data. The project's NOTICE says its datasets are CC-BY-4.0 | [page 20, 2] |
| `scancode-toolkit-mini` | **empty license field**; its README says Apache-2.0 | [page 17b] |

The full package adds `extractcode-7z`: apache-2.0 AND lgpl-2.1 AND unrar AND brian-gladman-3-clause. [page 16]

**Checked and inside the list** (metadata only): `cyseq` Apache-2.0, `multiregex` BSD-3-Clause, `publicsuffix2` MIT and MPL-2.0, `chardet` 7.8.0 0BSD, `fingerprints` MIT, `normality` 2.6.1 MIT, `pygmars` Apache-2.0, `spdx-tools` Apache-2.0, `urlpy` MIT, `html5lib` MIT, `pymaven_patch` Apache, `parameter-expansion-patched` Apache-2.0, `dparse2` MIT, `pkginfo2` MIT, `javaproperties` MIT, `jsonstreams` MIT, `debian-inspector` Apache-2.0 AND BSD-3-Clause AND MIT, `saneyaml` Apache-2.0, `ply` BSD. [pages 21, 57b, 79]

**Not checked:** `attrs`, `beautifulsoup4`, `soupsieve`, `boolean.py`, `click`, `colorama`, `container-inspector`, `fasteners`, `ftfy`, `importlib_metadata`, `jaraco.*`, `jinja2`, `license-expression`, `lxml` (and the C libraries in its wheels), `MarkupSafe`, `packageurl-python`, `packvers`, `pdfminer.six` (and `cryptography`), `pefile`, `pip-requirements-parser`, `pluggy`, `plugincode`, `pygments`, `requests` and what it brings, `tomli`, `xmltodict`, `zipp`, `typecode`, `banal`, the further packages of `spdx-tools`, and all parts inside any wheel. The project's own license record process should run on the new environment before first use. [mine]

## What I could not find or verify

- No tool was run. All fit statements rest on docs and source summaries.
- Whether `pip install scancode-toolkit-mini` works on macOS arm64 today.
- Whether ScanCode finds: a license in a font table, the one-line CC-BY-SA comment, or the Microsoft license terms (I did not find the Microsoft entries in its license database).
- Scan time for about 110 packages, for any tool.
- Whether ScanCode, Grant or Trivy make any network call beyond those named above.
- Which files `pip-licenses` 6 and `cyclonedx-py` collect.
- The `licensedcode-index` license file inside the wheel.
- Licenses of the parts built into Trivy, Syft, Grant and Provenant.
- The 2019 scanner comparison (PDF with no readable text for my tool).
- Line numbers and archive handling of Provenant; archive handling of Trivy and Syft.
- Whether `google/licenseclassifier` is archived.

## Sources

Accessed 2026-12-26. "Date" is the publication date where the page showed one.

| N | Source | Date |
|---|---|---|
| 1 | https://github.com/aboutcode-org/scancode-toolkit | no date |
| 2 | https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/develop/NOTICE | no date |
| 3 | https://scancode-toolkit.readthedocs.io/en/latest/getting-started/installation/index.html | no date |
| 4 | https://github.com/aboutcode-org/scancode-toolkit/pull/4847 | not shown |
| 5 | https://github.com/aboutcode-org/scancode-toolkit/releases/tag/v33.0.0 and https://api.github.com/repos/aboutcode-org/scancode-toolkit/releases/latest | 2026-12-01 |
| 6 | https://github.com/aboutcode-org/scancode-toolkit/releases | v33.0.0rc1, 2026-05-19 |
| 7 | https://github.com/aboutcode-org/scancode-toolkit/issues/4650 | opened 2025-12-29 |
| 8 | https://github.com/quicksilver-ai/quicksilver/pull/326 (also https://github.com/aboutcode-org/vulnerablecode/issues/2426) | not shown |
| 9 | https://scancode-toolkit.readthedocs.io/en/latest/reference/scancode-cli/cli-basic-options.html | no date |
| 10 | https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/develop/src/textcode/analysis.py | no date |
| 11 | https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/develop/src/textcode/strings.py | no date |
| 12 | https://raw.githubusercontent.com/aboutcode-org/typecode/main/src/typecode/contenttype.py; search hits https://github.com/nexB/scancode-toolkit/issues/2878, /2877, /4884, /5067 under https://github.com/aboutcode-org/scancode-toolkit/issues/ | issue 4884: April 2026 |
| 13 | https://pypistats.org/api/packages/scancode-toolkit/recent | live |
| 14 | https://pypistats.org/api/packages/scancode-toolkit-mini/recent | live |
| 15 | https://pypi.org/pypi/typecode-libmagic/json , https://pypi.org/pypi/extractcode-libarchive/json , https://pypi.org/pypi/extractcode-7z/json | stubs uploaded 2026 |
| 16 | https://pypi.org/pypi/extractcode-7z/json and https://pypi.org/pypi/extractcode/json | 2021-05-31; 2026-05-18 |
| 17 | https://pypi.org/pypi/scancode-toolkit-mini/33.0.0/json ; 17b: same | 2026-12-01 |
| 18 | https://raw.githubusercontent.com/aboutcode-org/scancode-plugins/main/builtins/typecode_libmagic_system_provided/src/typecode_libmagic/__init__.py | no date |
| 19 | https://pypi.org/simple/intbitset/ ; 19b: https://pypi.org/pypi/intbitset/json | not shown |
| 20 | https://pypi.org/pypi/licensedcode-index/33.0.0/json | 2026-12-01 |
| 21 | https://pypi.org/pypi/cyseq/json | 2026-04-27 (0.1.3 wheel) |
| 22 | https://scancode-toolkit.readthedocs.io/en/latest/tutorials/running-a-scan.html (search) | no date |
| 23 | https://osr.cs.fau.de/wp-content/uploads/2019/08/wolter_2019.pdf (search) | 2019 |
| 24 | https://trivy.dev/latest/docs/scanner/license/ (also, for installs: https://github.com/nexB/scancode-toolkit/issues/3205, search) | no date |
| 25 | https://raw.githubusercontent.com/aquasecurity/trivy/main/pkg/fanal/analyzer/licensing/license.go | no date |
| 26 | https://github.com/aquasecurity/trivy | no date |
| 27 | https://raw.githubusercontent.com/aquasecurity/trivy/main/pkg/licensing/classifier.go | no date |
| 27b | https://formulae.brew.sh/formula/trivy | live |
| 28 | https://api.github.com/repos/aquasecurity/trivy/releases/latest | 2026-12-01 |
| 29 | https://github.com/aquasecurity/trivy/discussions/9089 | 2025-06-30 |
| 30 | https://github.com/aquasecurity/trivy/discussions/6812 | 2024-05-29 |
| 31 | https://trivy.dev/latest/docs/advanced/telemetry/ | no date |
| 32 | https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23 (search) | March 2026 |
| 33 | https://api.github.com/repos/anchore/syft/releases/latest , https://api.github.com/repos/anchore/grant/releases/latest , https://github.com/anchore/syft , https://formulae.brew.sh/formula/syft | 2026-12-16 |
| 34 | https://github.com/anchore/syft/issues/4038 | 2025-06-30 |
| 35 | https://raw.githubusercontent.com/anchore/syft/main/syft/pkg/cataloger/python/parse_wheel_egg.go | no date |
| 36 | https://raw.githubusercontent.com/anchore/grant/main/grant/case.go | no date |
| 37 | https://raw.githubusercontent.com/anchore/grant/main/internal/licensepatterns/patterns.go | no date |
| 38 | https://github.com/mstykow/provenant | no date |
| 39 | https://api.github.com/repos/getprovenant/provenant/releases/latest | 2026-12-22 |
| 40 | https://getprovenant.dev/blog/the-provenant-story/ | not shown |
| 41 | https://docs.rs/crate/provenant-cli/0.1.6/source/src/utils/font.rs (search) | not shown |
| 42 | https://oss.anchore.com/docs/reference/syft/configuration/ | no date |
| 43 | https://github.com/anchore/grant and https://oss.anchore.com/docs/reference/grant/configuration/ | no date |
| 44 | https://github.com/oss-review-toolkit/ort | no date |
| 45 | https://api.github.com/repos/oss-review-toolkit/ort/releases/latest | 2026-12-17 |
| 46 | https://oss-review-toolkit.org/ort/docs/tools/scanner | no date |
| 47 | https://github.com/oss-review-toolkit/ort/issues/11027 | comments 2026 |
| 48 | https://github.com/fossology/fossology | no date |
| 49 | https://api.github.com/repos/fossology/fossology/releases/latest | 2026-12-24 |
| 50 | https://raw.githubusercontent.com/raimon49/pip-licenses/master/README.md | no date |
| 51 | https://pypi.org/pypi/pip-licenses/6.0.2/json , https://pypistats.org/api/packages/pip-licenses/recent | 2026-12-12 |
| 52 | https://pypi.org/rss/project/pip-licenses/releases.xml | 2026-12-12 |
| 53 | https://github.com/raimon49/pip-licenses/releases | 2026-12 |
| 54 | https://github.com/raimon49/pip-licenses/pull/470 | merged 2026-12-22 |
| 55 | https://pypi.org/pypi/pip-licenses-cli/json , https://pypistats.org/api/packages/pip-licenses-cli/recent | 2026-05-06 |
| 56 | https://pypi.org/pypi/pip-licenses-lib/json | not shown |
| 57 | https://pypi.org/pypi/licensecheck/json , https://pypistats.org/api/packages/licensecheck/recent | no date |
| 57b | https://pypi.org/pypi/{multiregex, publicsuffix2, chardet, fingerprints, pygmars, spdx-tools, urlpy, html5lib}/json and https://pypi.org/pypi/normality/2.6.1/json | not shown |
| 58 | https://pypi.org/rss/project/licensecheck/releases.xml | 2026-06-18 |
| 59 | https://www.softwaretransparency.org/osskb ; client: https://github.com/scanoss/scanoss.py | not shown |
| 60 | https://github.com/lajstrom/lajstrom-ui/pull/95 and https://github.com/sktelecom/bomlens/releases/tag/v1.17.0 (search) | December 2026 |
| 61 | https://pypi.org/pypi/liccheck/json , https://pypistats.org/api/packages/liccheck/recent | 2023-09-22 |
| 62 | https://github.com/astral-sh/uv/pull/10292 (search) | not shown |
| 63 | https://pypi.org/pypi/cyclonedx-bom/json , https://pypistats.org/api/packages/cyclonedx-bom/recent | no date |
| 64 | https://api.github.com/repos/CycloneDX/cyclonedx-python/releases/latest | 2026-12-01 |
| 65 | https://cyclonedx-bom-tool.readthedocs.io/en/latest/usage.html | no date |
| 66 | https://github.com/licensee/licensee , https://api.github.com/repos/licensee/licensee/releases/latest , https://formulae.brew.sh/formula/licensee | 2026-08-07 |
| 67 | https://github.com/jpeddicord/askalono , https://api.github.com/repos/jpeddicord/askalono/releases/latest | 2024-10-22 |
| 68 | https://github.com/google/licenseclassifier , https://api.github.com/repos/google/licenseclassifier/releases/latest | 2022-09-16 |
| 69 | https://raw.githubusercontent.com/google/licenseclassifier/main/README.md | no date |
| 70 | https://awesome.ecosyste.ms/api/v1/projects/github.com%2Fgoogle%2Flicenseclassifier (search) | synced 2026-01-11 |
| 71 | https://github.com/go-enry/go-license-detector , https://api.github.com/repos/go-enry/go-license-detector/releases/latest | 2021-07-06 |
| 72 | https://metacpan.org/dist/App-Licensecheck | 2026-04-06 |
| 73 | https://pypi.org/pypi/reuse/json , https://pypistats.org/api/packages/reuse/recent | 2026-10-30 |
| 74 | https://pypi.org/pypi/text-unidecode/json | not shown |
| 75 | https://pypi.org/pypi/pyahocorasick/json | not shown |
| 76 | https://pypi.org/pypi/typecode-libmagic-system-provided/json | 2024-10-31 (33.0.0 wheel) |
| 77 | https://pypi.org/pypi/gemfileparser2/json | not shown |
| 78 | https://formulae.brew.sh/formula/libmagic | live |
| 79 | https://pypi.org/pypi/{pymaven_patch, parameter-expansion-patched, dparse2, pkginfo2, javaproperties, jsonstreams, debian-inspector, saneyaml, ply}/json | not shown |

Source 17 also gives the `requires_python` value. Sources in braces stand for one address per name.

## Why this note was made

On 2026-12-26 the project searched two environments for licenses with small
scripts of its own, by words: see `license_files_outside_dist_info.md` in
this folder. The check for hand-made parts named that as a way of working
that nobody had compared with ready-made tools first. `researcher` on Sonnet
made this comparison on the same day, from a brief of the main agent. "The
project's list" in this note is the list of licenses in `AGENTS.md`, under
"Cite sources". What follows from the note is in `docs/tasks.md`, in the
plan of task 5 under the second question of license, and the question for
the owner is point 16 of "What waits for the owner" in `docs/status.md`.

## What the main agent checked

On 2026-12-26, on pages that it fetched as text with `curl`, and in the
files on the owner's computer. It installed and ran nothing.

- `https://pypi.org/pypi/scancode-toolkit-mini/json` and
  `https://pypi.org/pypi/scancode-toolkit/json`: both are at 33.0.0, with
  files of 2026-12-01. Both name no license and no license classifier in
  their package data. Both need Python 3.10 or later and `pluggy<1.7.0`. The
  smaller package requires 51 packages and not `extractcode`; the full one
  requires 53, with `extractcode[full]`.
- `https://pypi.org/pypi/licensedcode-index/json`: 33.0.0 of 2026-12-01, no
  license and no classifier in the package data.
- `https://pypi.org/pypi/intbitset/json`: 4.1.2, "LGPL-3.0-or-later", with
  the classifier of the LGPL 3 or later.
- `https://pypi.org/pypi/text-unidecode/json`: 1.3 of 2019-08-30, "Artistic
  License", with classifiers of the Artistic License, of the GPL, and of
  the GPL 2 or later.
- `https://pypistats.org/api/packages/scancode-toolkit/recent` and the same
  for the smaller package: 130,418 and 30,554 downloads in the last month.
- `https://pypi.org/pypi/pyahocorasick/json`: 2.3.1, "BSD-3-Clause and
  Public-Domain".
- `https://pypi.org/pypi/typecode-libmagic-system-provided/json`: 33.0.0,
  with the long expression that the table above gives in short. The
  smaller package of ScanCode requires `typecode[system_provided]`, and
  that extra of `typecode` 31.0.0 requires this package.
- `https://formulae.brew.sh/api/formula/libmagic.json`: 5.48,
  "BSD-2-Clause-Darwin AND BSD-2-Clause AND
  LicenseRef-Homebrew-public-domain".
- `https://pypi.org/pypi/extractcode/json`: 31.1.0, Apache-2.0; its extra
  `full` requires `extractcode-7z` and `extractcode_libarchive`.
- The environment of the backend has `pluggy` 1.7.0.
- The owner's computer has no `libmagic` under `/opt/homebrew/lib`.

It did not check: any statement about Trivy, Syft, Grant, Provenant, the OSS
Review Toolkit, FOSSology or the smaller tools; what ScanCode finds in a
file; whether it installs on a Mac with Apple silicon; the licenses of the
packages that the note lists as "Not checked".

## What the check for hand-made parts added

On 2026-12-26, at its second read of the change that holds this note.

- The note missed a mature option for one of the limits. `fontTools`
  reads the tables of a font, the table of names among them. The main
  agent saw on `https://pypi.org/pypi/fonttools/json` and on
  `https://pypistats.org/api/packages/fonttools/recent`: 4.69.1 of
  2026-11-25, MIT by its package data, 319,904,777 downloads in the last
  month. It is a library, not a scanner. It was not tried.
- The table has nineteen rows, and `uv` is one of them, with no command
  for this. So the note compares eighteen tools.
- It confirmed from GitHub's record the advisory on Trivy that the note
  has from a search summary: GHSA-69fq-xp46-6x23, "critical", published
  2026-03-24. The main agent did not check that.
