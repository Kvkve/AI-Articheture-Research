# One trial of ScanCode Toolkit for the read of licenses

Trial date and access date for every source: 2026-12-26 (US Eastern Time).
The tool: `scancode-toolkit-mini` 33.0.0. The computer: a Mac with Apple
silicon (M2 Pro, macOS 15.7.8), Python 3.13.2.

"The search by words" is the search with small scripts of the project. Its
notes are in this folder: `what_inspect_holds_besides_python.md`,
`license_files_outside_dist_info.md` and `what_the_wheels_bundle.md`.

## Result in short

1. **It installs and runs on this Mac.** All 78 packages came as wheels.
   Nothing was built. It needs `libmagic` from Homebrew.
2. **It sees nearly all that the search by words saw in text files**: license
   files, long notice files, comments in code, a license inside a text
   string. It gives the file and the lines. It also found licenses that the
   notes of the search do not name.
3. **It does not see all.** It gave nothing for the fonts, nothing for the
   two archives of Inspect, and almost nothing for compiled files. In the
   lists of parts (`sboms`) it is weak: of 717 lines that name a license it
   gave the same expression for 460. It missed every line that says only
   `MIT` (158), every `Unicode-3.0` (42) and four with `Zlib`. It gives the
   WTFPL in the list of `ruff` only as a "clue", not in the license of the
   file.
4. **Would I use it for the next steps? Yes, for text files, and not alone.**
   Next to it, four things are needed: read the fields of the lists of
   parts as data (they are JSON), read the table of names of each font,
   unpack archives before the scan and list compiled files, and search by
   words for files that say that their content comes from another source.
   Ready-made tools exist for the first two: see "What goes next to the
   tool". A person must read each finding: the tool also gives wrong names.
5. **The read before the install missed parts, two times.** The tool's scan
   of its own folder showed four, and the tool was stopped when this was
   found, so the whole scan of the environment of `evaluation/` did not end.
   `reviewer` then found a further kind with a search of its own. The owner
   agreed to all of them on 2026-12-26, after the scans of this note had
   run. See "Parts that the read before the install missed".
6. **No read finds every such part in a tool of this size**: three reads,
   and each found more. The owner changed the rule of `AGENTS.md` for it on
   2026-12-26: see "The rule after this trial".
7. **For the next packages the order changes.** The wheels are fetched and
   unpacked, and the tool scans them before anything is installed. That
   order would have shown the four parts in time.

## The owner's choice on three parts

The read of the wheels before the install found three parts that `AGENTS.md`
leaves to the owner. The main agent asked the owner in the question dialog on
2026-12-26. The owner chose "同意，继续试装 (Recommended)": the tool is
installed with the three parts as they are. This note has the choice from the
main agent. The option said: the tool is used only on the owner's computer,
outside the repository and the product; the record names the three parts and
their terms; and the same holds if the tool is used for the read of licenses
after a trial that succeeds. The three parts:

- `XSD2Schtrn.xsl` and `RNG2Schtrn.xsl` in `lxml` 6.2.1. No license is named.
  `lxml` calls them "unlicensed".
- `iso-schematron.rng` in `lxml`. Its terms name a purpose: "developing,
  implementing, installing and using software based on the Schema".
- The font GLYPHICONS Halflings in the HTML template of the tool. Its terms
  are not clear.

None of these files was deleted, and none was used: no HTML output and no
schematron. The scan of the tool's own folder read them as files.

## Parts that the read before the install missed

The read before the install went by words and by lists. The tool's own scan
of its installed folder then showed these four. When this note was first
written, the owner had not been asked about them, and the scans of this note
had already run with them on the disk.

**The owner's choice on the four, of 2026-12-26, after the trial.** The main
agent asked in the question dialog whether the tool goes on being used with
these four parts. The owner chose "同意，和前 3 个一样处理 (Recommended)".
The option said: the tool is used only on the owner's computer, outside the
repository and the product; the record names the four parts and their terms;
the project does not change these files and does not distribute them.

| Part | File | Terms | Why it was the owner's to decide |
|---|---|---|---|
| Texts of Project Gutenberg and lists of words, 6.5 MB, the text from which the model for "is this text nonsense" is trained | `textcode/data/gibberish/big.txt` in `scancode-toolkit-mini`. Terms at lines 5347-5485, 29592-29920, 53946-54261 and 121554-121706. From there to the end, line 128457: lists of words, with the line "Retrieved from" a page of frequency lists of Wiktionary (128444), and a short function in Python | The Project Gutenberg License and an older "Small Print" text. Limits on the use of the name, and rules on fees for copies. For the lists of words and the function: no license named. `reviewer` found them, and the main agent told the owner on 2026-12-26 that its first description had left them out | Not on the lists of the OSI, the FSF or the Blue Oak Council, as far as seen. No file `.ABOUT` names it |
| Short lines from many projects | `textcode/data/gibberish/good.txt` | Notices such as "All Rights Reserved"; no license named for the collection | Not clear |
| Adobe Glyph List 2.0 | `pdfminer/glyphlist.py`, lines 15-43, in `pdfminer.six` | SPDX `Adobe-Glyph`: free use; the list itself may not be changed; changed works may be made under another name | Not approved by the OSI, no mark of the FSF in the SPDX data, not in the Blue Oak list |
| Code of Markus Kuhn | license file of `wcwidth`, lines 23-27 | SPDX `HPND-Markus-Kuhn`: use, copy, change and distribute "for any purpose and without fee" | The same: in none of the three lists |

Also missed, and free by these lists: the X11 form of the MIT text for
libxslt and libexslt (`LICENSES.txt` of `lxml`; the FSF marks X11 as free).
`python.LICENSE` in `commoncode` also holds the texts for OpenSSL, Tcl,
Berkeley DB (Sleepycat) and bzip2. The wheel holds none of these parts, as
far as seen.

### Files that say that their content comes from another source

`reviewer` searched the unpacked wheels for words that point to a source,
and found parts that neither the first read nor the tool had shown. The tool
matches the texts of licenses, and these files hold none. The main agent saw
each in the files.

- The lists of words in `big.txt`, in the table above.
- `rdflib/namespace/`: 27 files say "Generated from:" and an address of
  another body, such as the W3C (`_PROV.py`), schema.org (`_SDO.py`) or the
  OGC (`_GEO.py`). They hold text that was copied from there, as comments.
  No license is named for that text.
- `pdfminer/_saslprep.py`, lines 15-16: some changes are "licensed under the
  license of the pyHanko project (see LICENSE file)". `METADATA` of the
  wheel says that the license is in the repository, at
  `docs/licenses/LICENSE.pyHanko`. The wheel does not hold it.
- The files under "Seen, and not counted as cases" below are of the same
  kind. The first form of this note set them aside. By the words of
  `AGENTS.md` as they were then, each was the owner's too: a file with no
  notice counts as under the license of its package "unless something points
  to another source".

**The owner's choice on these, of 2026-12-26.** The main agent named the
kind and these examples in the question dialog: the lists of words from
Wiktionary, the 27 files of `rdflib`, the code that points to the license of
pyHanko, and the short pieces of code from Stack Overflow and ActiveState.
The owner chose "同意，和前 7 个一样处理 (Recommended)". The option said:
the tool is used only on the owner's computer, outside the repository and
the product; the record names these parts; the project does not change these
files and does not distribute them; such files cannot all be found, and more
may be found later.

What the search of `reviewer` did not cover: the inside of compiled files
and of data files, such as the models of `chardet`; 11 pictures; the index
of license data; and a pointer to a source in other words than those that it
searched for.

### The rule after this trial

Three reads looked for parts inside this tool, and each found more: the read
by words before the install, the tool's scan of its own folder, and the
search of `reviewer`. The rule as it was asked the owner for each such part
before the tool is used, and no read can promise to find them all. On
2026-12-26 the owner agreed to change it, in the question dialog. A part
inside a tool for which no license is named, or for which it is not clear
which terms hold, is recorded and told to the owner in the next report, and
the work does not stop for it. The owner is still asked first when the terms
of a part limit who may use it or for what, or when they are not a free or
open-source license. `AGENTS.md` has the words.

The owner's three choices cover the parts that this note names, in this
version of the tool. A new version needs a new read.

## What was installed

78 packages from PyPI, 498 MB on the disk with the environment. 404 MB of it
is the index of license data. The wheels are 130,459,870 bytes. Each wheel
matched the size and the SHA-256 of PyPI and the hash of the compiled list.
"In the list" means the list of licenses in `AGENTS.md`.

The tool itself: the package data of `scancode-toolkit-mini` and of
`licensedcode-index` names no license, and the owner agreed to both wheels
by name before the trial. Each wheel holds a file `NOTICE`, the text of
Apache-2.0 and the text of CC-BY-4.0. `NOTICE` says "SPDX-License-Identifier:
Apache-2.0 AND CC-BY-4.0" and "Copyright (c) nexB Inc. and others": the
software is under Apache-2.0 and the data under CC-BY-4.0 (seen by the main
agent in the unpacked wheels). Both licenses are in the list.

`commoncode`: at the tag `v33.0.0` of the tool's repository the file
`pyproject-commoncode.toml` has `license = { text = "Apache-2.0" }`, and
`src/commoncode/__init__.py` begins with the same license (both seen by the
main agent; the first also by me, in a copy). The description on PyPI says
"license: Apache-2.0", and 32.4.x names it in the field. The wheel holds
`apache-2.0.LICENSE`. The main agent counts it as in the list; the owner was
not asked. The main agent's instruction to stop when this wheel names any
other license was too strict, by its own correction: the parts inside it
under Python-2.0, public domain and CC-BY-4.0 are parts inside a tool.

The six packages with "BSD" only: `colorama`, `dockerfile-parse`, `jinja2`
and `webencodings` hold the text of BSD-3-Clause, `semantic-version` that of
BSD-2-Clause. `ply` has no license file in the wheel; the headers of its code
are BSD-3-Clause.

| Name | Version | License by the package data | Mark |
|---|---|---|---|
| attrs | 26.1.0 | MIT | in the list |
| banal | 1.1.2 | MIT | in the list |
| beartype | 0.23.1 | MIT | in the list |
| beautifulsoup4 | 4.15.0 | MIT License | in the list |
| boolean-py | 5.0 | BSD-2-Clause | in the list |
| certifi | 2026.11.20 | MPL-2.0 | in the list |
| cffi | 2.1.1 | MIT-0 | in the list |
| chardet | 7.8.0 | 0BSD | in the list |
| charset-normalizer | 3.5.3 | MIT | in the list |
| click | 8.5.1 | BSD-3-Clause | in the list |
| colorama | 0.4.6 | classifier only: BSD License | in the list |
| commoncode | 33.0.1 | none in the three fields; description: "license: Apache-2.0" | in the list by its project file and its description; the three fields are empty |
| container-inspector | 33.1.0 | Apache-2.0 | in the list |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause | in the list (a choice: both sides in the list) |
| cyseq | 0.1.4 | Apache-2.0 | in the list |
| debian-inspector | 31.1.1 | Apache-2.0 AND BSD-3-Clause AND MIT | in the list |
| dockerfile-parse | 2.0.1 | BSD | in the list |
| dparse2 | 0.7.0 | MIT | in the list |
| fasteners | 0.20 | Apache-2.0 | in the list |
| fingerprints | 1.2.3 | MIT | in the list |
| ftfy | 6.3.1 | Apache-2.0 | in the list |
| gemfileparser2 | 0.9.4 | GPL-3.0-or-later OR MIT | in the list (a choice: the MIT side) |
| html5lib | 1.1 | MIT License | in the list |
| idna | 3.22 | BSD-3-Clause | in the list |
| importlib-metadata | 10.2.0 | Apache-2.0 | in the list |
| intbitset | 4.1.2 | LGPL-3.0-or-later | agreed by the owner |
| jaraco-functools | 4.6.0 | MIT | in the list |
| javaproperties | 0.8.2 | MIT | in the list |
| jinja2 | 3.1.6 | classifier only: BSD License | in the list |
| jsonstreams | 0.6.0 | MIT | in the list |
| lazy-importer | 0.1.0 | Apache-2.0 | in the list |
| license-expression | 30.4.4 | Apache-2.0 | in the list |
| licensedcode-index | 33.0.0 | **none named**; `NOTICE` in the wheel: Apache-2.0 AND CC-BY-4.0 | agreed by the owner; in the list by its `NOTICE` |
| lxml | 6.2.1 | BSD-3-Clause | in the list |
| markupsafe | 3.0.4 | BSD-3-Clause | in the list |
| more-itertools | 11.2.1 | MIT | in the list |
| multiregex | 2.0.4 | BSD-3-Clause | in the list |
| normality | 2.6.1 | text of the MIT license; classifier: MIT License | in the list |
| packageurl-python | 0.17.6 | MIT | in the list |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | in the list (a choice: both sides in the list) |
| packvers | 21.5 | BSD-2-Clause or Apache-2.0 | in the list (a choice: both sides in the list) |
| parameter-expansion-patched | 0.3.1 | Apache-2.0 | in the list |
| pdfminer-six | 20260107 | MIT | in the list |
| pefile | 2024.8.26 | MIT | in the list |
| pip-requirements-parser | 32.0.1 | MIT | in the list |
| pkginfo2 | 30.1.0 | MIT | in the list |
| pluggy | 1.6.0 | MIT | in the list |
| plugincode | 32.0.0 | Apache-2.0 | in the list |
| ply | 3.11 | BSD | in the list |
| publicsuffix2 | 2.20191221 | MIT and MPL-2.0 | in the list |
| pyahocorasick | 2.3.1 | BSD-3-Clause and Public-Domain | agreed by the owner |
| pycparser | 3.12 | BSD-3-Clause | in the list |
| pygmars | 1.0.0 | Apache-2.0 | in the list |
| pygments | 2.21.1 | BSD-2-Clause | in the list |
| pymaven-patch | 0.3.2 | Apache-2 | in the list |
| pyparsing | 3.3.4 | MIT | in the list |
| pyyaml | 6.0.5 | MIT | in the list |
| rdflib | 7.6.0 | BSD-3-Clause | in the list |
| requests | 2.34.2 | Apache-2.0 | in the list |
| saneyaml | 0.6.1 | Apache-2.0 | in the list |
| scancode-toolkit-mini | 33.0.0 | **none named**; `NOTICE` in the wheel: Apache-2.0 AND CC-BY-4.0 | agreed by the owner; in the list by its `NOTICE` |
| semantic-version | 2.10.0 | BSD | in the list |
| six | 1.17.0 | MIT | in the list |
| soupsieve | 4.1.6 | MIT | in the list |
| spdx-tools | 0.8.2 | Apache-2.0 | in the list |
| text-unidecode | 1.3 | Artistic License; classifiers: Artistic License, GNU General Public License (GPL), GNU General Public License v2 or later (GPLv2+) | agreed by the owner |
| toml | 0.10.2 | MIT | in the list |
| tomli | 2.5.0 | MIT | in the list |
| typecode | 31.0.0 | Apache-2.0 | in the list |
| typecode-libmagic-system-provided | 33.0.0 | apache-2.0 AND bsd-simplified-darwin AND (bsd-simplified AND public-domain AND bsd-new AND isc AND (bsd-new OR gpl-1.0-plus) AND bsd-original) | agreed by the owner |
| typing-extensions | 4.16.0 | PSF-2.0 | in the list |
| uritools | 7.0.3 | MIT | in the list |
| urllib3 | 2.8.1 | MIT | in the list |
| urlpy | 0.5 | MIT | in the list |
| wcwidth | 0.9.6 | classifier only: MIT License | in the list |
| webencodings | 0.6.1 | classifier only: BSD License | in the list |
| xmltodict | 1.1.1 | MIT | in the list |
| zipp | 4.1.2 | MIT | in the list |

Homebrew installed one formula and nothing else: `libmagic` 5.48,
`/opt/homebrew/Cellar/libmagic/5.48`, 373 files, 13.2 MB, license
"BSD-2-Clause-Darwin AND BSD-2-Clause AND LicenseRef-Homebrew-public-domain".
It asked for no password.

## The commands

`T` is the scratch folder of the trial,
`/private/tmp/claude-501/s/081381990855/scratchpad/scanner_trial`.

```sh
uv pip compile --no-config --only-binary :all: --python /opt/homebrew/bin/python3.13 \
  --generate-hashes --default-index https://pypi.org/simple -o lists/requirements.txt lists/requirements.in
HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_UPGRADE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 \
  HOMEBREW_NO_ANALYTICS=1 brew install libmagic
uv venv --no-config --python /opt/homebrew/bin/python3.13 env
uv pip install --no-config --python $T/env/bin/python --no-index --find-links $T/wheels \
  --only-binary :all: --require-hashes --offline -r lists/requirements.txt
```

`uv` ran through `env -i` too, with its cache in `T`. Each scan:

```sh
env -i HOME=$T/home PATH=/usr/bin:/bin TMPDIR=$T/tmp SCANCODE_CACHE=$T/cache \
  SCANCODE_TEMP=$T/tmp SCANCODE_TMP=$T/tmp LANG=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
  sandbox-exec -f $T/scripts/no_network.sb perl -e 'alarm shift; exec @ARGV' <limit> \
  $T/env/bin/scancode --no-check-version --license --license-text --info --processes 6 \
  --json-pp $T/results/<name>.json $T/inputs/<name>
```

The profile `no_network.sb` is stricter than the project's earlier one:

```
(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write* (subpath "<T>"))
(allow file-write* (literal "/dev/null") (literal "/dev/tty") (literal "/dev/dtracehelper"))
```

The installed folder and the `.dist-info` folder of a package were copied
into one folder of `T`, without `__pycache__`, because each is one run. The
module of `rpds_py` is the folder `rpds`, that of `mssql_python_rs` is
`mssql_py_core`, and `typing_extensions` is one file.

| Scan | Environment | Files | Size | Seconds |
|---|---|---|---|---|
| `rpds_py` | evaluation | 11 | 1.0 MB | 10 |
| `numpy` | evaluation | 925 | 22 MB | 69 |
| `jiter` | evaluation | 11 | 1.0 MB | 11 |
| `inspect_ai` | evaluation | 991 | 53 MB | 78 |
| `anthropic` | evaluation | 3,851 | 22 MB | 69 |
| `regex` | evaluation | 12 | 1.3 MB | 14 |
| `debugpy` | evaluation | 292 | 13 MB | 55 |
| `textual` | evaluation | 270 | 3.3 MB | 23 |
| `aiohappyeyeballs` | evaluation | 12 | 0.1 MB | 9 |
| `secure` | backend | 38 | 0.3 MB | 10 |
| `typing_extensions` | backend | 7 | 0.2 MB | 13 |
| `pydantic_core` | backend | 13 | 4.7 MB | 13 |
| `cryptography` | backend | 122 | 11 MB | 21 |
| `mssql_python` | backend | 45 | 4.6 MB | 15 |
| `mssql_python_rs` | backend | 10 | 54 MB | 62 |
| `mssql_python_odbc`, without Microsoft's own compiled driver | backend | 22 | 1.3 MB | 10 |
| `werkzeug` | backend | 65 | 0.9 MB | 13 |
| `ruff` | backend | 10 | 0.5 MB | 26 |
| `ruff`, the compiled program in `.venv/bin` | backend | 1 | 21 MB | 16 |
| `playwright`, the named files and license files | backend | 20 | 4.4 MB | 54 |
| `playwright`, the rest without the program `node` | backend | 183 | 16 MB | 62 |
| Two hard files again, with `--package --unknown-licenses` too | copies | 2 | 0.5 MB | 27 |
| The tool's own folder, without its index of license data | the trial | 3,732 | about 95 MB | 219 |
| All of `evaluation/`, without the SDK of GitHub Copilot, Microsoft's driver and `__pycache__` | evaluation | not known | up to 399 MB | stopped by me after 291 |

No scan ended with an error in a file, and the start takes about 4 seconds.
The files of results are 22 MB together; the one of `anthropic` is 4.6 MB,
because the tool writes an entry for each file. The tool leaves out files
such as `.gitignore`: two of `debugpy`.

## The comparison

"Seen" means that the tool gives the right license at the right place.
Paths are short. Lines are those of the tool.

| # | Finding of the search by words | What the tool gave | Seen? |
|---|---|---|---|
| 1 | `secure`: text under CC-BY-SA 2.5 in 12 files | In all 12: `CC-BY-SA-2.5`, lines 5 and 7. Also `CC-BY-4.0` on line 5, which is wrong, with the higher score | Yes, with a false name |
| 2 | `textual/demo/game.py:165`, CC BY-SA 4.0 inside a text string | `CC-BY-SA-4.0`, 165-166, score 65 | Yes |
| 3 | `mssql_python_odbc`: Microsoft's terms for the ODBC driver, five copies | The five files, but under the names of other Microsoft products (`ms-azure-spatialanchors-2.9.0`, `ms-edge-devtools-2022`). `METADATA`: `proprietary-license` | Yes, with wrong names |
| 4 | The same: terms of Visual Studio 2017 | `ms-visual-studio-2017-tools`, score 100 | Yes |
| 5 | `mssql_python` `LICENSE:33,42`: two agreements of Microsoft for Windows files | Line 33 `proprietary-license`; line 42 (Visual C++) not | Partly |
| 6 | `libodbc`, `libodbcinst`, `libltdl`: no license file, LGPL by knowledge only | Nothing | No, as the search |
| 7 | `werkzeug` `ICON_LICENSE.md:5-6`: CC-BY-2.5 or CC-BY-3.0 | Both, lines 5 and 6. It says AND where the file says or | Yes |
| 8 | `mypy`, `librt`: BeOpen and CWI | Not scanned: not in the brief. See 9 for the same text | - |
| 9 | `typing_extensions` `LICENSE:126,244`: BeOpen and CWI | One name for the whole text, `Python-2.0`, 73-265. BeOpen and CWI are not named. `GPL-1.0-or-later` five times, which is wrong | Seen as a whole |
| 10 | `aiohappyeyeballs`: the same two older agreements | The same as 9 | Seen as a whole |
| 11 | `playwright` `webp_codec.LICENSE:73`: NCSA or MIT | `MIT OR NCSA`, 72-83, and `NCSA`, 112-139 | Yes |
| 12 | `numpy/random/LICENSE.md:1`: NCSA next to BSD-3-Clause | `NCSA`, 1-35, and `BSD-3-Clause` | Yes |
| 13 | `ruff`, WTFPL in the list of parts, line 8141 | `WTFPL` as a "clue" with score 50, line 8141. Not in the license of the file | Only as a clue |
| 14 | `ruff` program: is that part compiled in? | One wrong hit on a help text, no WTFPL | No |
| 15 | `playwright/driver/LICENSE:2124`: Artistic 2.0 | `Artistic-2.0`, 2124 and 2151-2344 | Yes |
| 16 | The same, 843 and 872: GPL with the Autoconf exception | GPL-2.0-or-later WITH the exception, 842-861; GPL-3.0-or-later and its exception, 871-889 | Yes |
| 17 | The same: data of time zones, public domain, 754-764 | `public-domain`, 754-773 | Yes |
| 18 | The same: the typeface "used with permission" | A clue, line 2147, "Used with permission" | As a clue |
| 19 | `playwright`: three copies of the font codicon with no license | Nothing. There is none to find | As the search |
| 20 | `numpy` `LICENSE.txt:135`: GPL with the GCC exception | `GPL-3.0-or-later` and `GCC-exception-3.1`, from 135 on; the full GPL text 240-913 | Yes |
| 21 | `numpy`: BSD-3-Clause-Open-MPI, CC0, Zlib, 0BSD, MIT in its license files | All five | Yes |
| 22 | `numpy` `libdivide.h:7`: zlib or Boost | `Zlib`. Boost not named, "unknown reference" | Partly |
| 23 | `cryptography` list of parts, 945: Apache-2.0 OR GPL-2.0-only | The right choice, joined with a wrong `generic-cla` | Yes, with a false name |
| 24 | `cryptography`: OpenSSL in `sbom.json` with no license | Nothing | As the search |
| 25 | `pydantic_core:1804`, `jiter:928`: `r-efi`, MIT OR Apache-2.0 OR LGPL-2.1-or-later | `MIT OR Apache-2.0` AND `LGPL-2.1-or-later`: the choice is lost | License yes, choice no |
| 26 | `ruff:7022`, `mssql_python_rs:4160`: Apache-2.0 OR BSL-1.0 | Both names, joined with AND | License yes, choice no |
| 27 | `rpds_py`: LLVM exception and Unicode-3.0 in the list of parts | The LLVM exception, line 501. `Unicode-3.0` not at all | Half |
| 28 | `pydantic_core`, `cryptography`, `jiter`, `mssql_python_rs`, `ruff`: Unicode-3.0 | None of the 42 lines with it. Of two lines with `Unicode-DFS-2016`: both | No |
| 29 | `regex`: Apache-2.0 and CNRI-Python | Both, in the data, the license file and two code files | Yes |
| 30 | `anthropic`: BSD-3-Clause in `_vendor`; Apache-2.0 with the MIT text of old versions | All | Yes |
| 31 | `debugpy` notice file: EPL 1.0, line 25 | `EPL-1.0`, 25-68, score 99.8. The second place, line 76 "License: EPL.", not | Yes |
| 32 | The same: PSF, BeOpen, CNRI | `Python-2.0`, 81-255, as one | Seen as a whole |
| 33 | The same: CWI | `python-cwi`, 257-272 | Yes |
| 34 | The same: Secret Labs | `secret-labs-2011`, 421-441 | Yes |
| 35 | The same: Apache-2.0, MIT (three), BSD-3-Clause (three) | All blocks found. Two of the BSD texts under wrong names: IPython as `BSD-3-Clause-acpica OR GPL-2.0-only`, scandir as `pi-lab-1.0` | Yes, two wrong names |
| 36 | `debugpy/_vendored/pydevd`: under the EPL as a whole, files with no notice of their own | Nothing for these files, for example `pydevd.py`. The three compiled files: nothing | No |
| 37 | `inspect_ai`: font Bricolage Grotesque, OFL 1.1, the link is in its table of names | Nothing, also with `--unknown-licenses` | **No** |
| 38 | `inspect_ai`: font Inter, OFL 1.1, in a compressed font file | Nothing | **No** |
| 39 | `inspect_ai`: `bootstrap-icons`, `codicon`, no license inside | Nothing | As the search |
| 40 | `inspect_ai/binaries`: GPL 3.0 (Readline), PyInstaller, bzip2, ncurses, CPython inside two compressed archives | Nothing. The tool does not open archives | **No** |
| 41 | `inspect_ai` log viewer: MIT, BSD-3-Clause, Apache-2.0 and MPL-2.0 in comments | All four, with lines. Five hits on comments of MIT also as "BSD-3-Clause OR GPL-2.0-only" or "MIT OR GPL-3.0-only" with low scores | Yes, with false names |
| 42 | `inspect_ai`: example data, `theory_of_mind.jsonl` | Nothing. The files name no license | As the search |

### What the tool saw and the notes of the search do not name

- `playwright/driver/LICENSE`: `ICU` (425), `NAIST-2003` (511, 596-662),
  `NTP` (901-909), and terms of Unicode as `unicode` (671). None is in the
  list of `AGENTS.md`. Whether each part is inside is not known.
- `webp_codec.LICENSE:44-66`: a grant of patents for WebM.
- `numpy/random/bit_generator.cpython-313-darwin.so`, a compiled file: the
  MIT text, from strings in it. `_rust.abi3.so` of `cryptography`:
  BSD-3-Clause, from a string of OpenSSL.
- `textual/_compat.py:13`: code under the license of the Python Software
  Foundation. `numpy/_utils/_pep440.py`: BSD-2-Clause.

### The hard cases

- **A list of parts.** The tool reads the file as text, not as data. It joins
  all with AND, loses many choices, and misses short names. The option
  `--package` did not help: it gave no package for such a file.
- **A part inside a compiled file.** Only two of the compiled files gave a
  license. No result there means nothing.
- **A font.** No result for any font, also when the font holds a link to the
  license in its table of names.
- **A file with no notice.** No result, which is right. It does not say which
  license file above it holds.

### How to read a result

- Look at `license_detections` and at `license_clues`. The WTFPL is only in
  the second.
- A finding can be copied from another file. The tool puts what a license
  file holds onto files that point to it, such as `RECORD`. The field
  `from_file` names the true place.
- `unknown-license-reference` mostly means a line such as "License-File:
  LICENSE".
- "GPL" in a sentence about the GPL gives `GPL-1.0-or-later`. The short
  "Zero-Clause BSD" gives `BSD-3-Clause`. A low score or a low coverage
  needs a look at the text.

## What goes next to the tool

The check for hand-made parts read what exists for the gaps, on 2026-12-26,
so that the next step writes no script for them. It tried only what is
marked "tried", and the main agent read none of these tools. Each needs its
own read of licenses before an install. The script of this trial that
compared the lists of parts finds a license with a pattern on lines: fine
for one test, and not the reader of lists of parts.

| Gap | Ready-made way | License | Tried? |
|---|---|---|---|
| A list of parts (CycloneDX, JSON) | `jq`, which macOS has (`/usr/bin/jq`): one line gives every license entry of a list | part of macOS | Tried on the list of `jiter`: all 47 entries, with Unicode-3.0, MIT and the full choice for `r-efi` |
| The same, with a verdict from a list of allowed licenses | `sbom-utility` 0.19.2 of CycloneDX, in Homebrew: `license list --summary` with a policy file. It handles AND and OR | Apache-2.0 | No |
| A choice of licenses, set against the list of `AGENTS.md` | `license-expression` 30.4.4, which ScanCode brings | Apache-2.0 | No |
| A font | `ttx` of `fontTools` 4.69.1 prints the table of names. A compressed font such as Inter needs `brotli` 1.2.1 too | MIT, both | No. `fc-scan` of fontconfig was tried: it gives the family name and nothing on the license |
| An archive | Unpack it, then scan the folder. The two files of Inspect are `tar` archives packed with gzip, and `tar` of macOS opens them | - | No |
| A compiled file | No tool says which licenses are inside. `delocate` 0.13.0 (BSD-2-Clause) lists the libraries that a wheel for macOS carries. A library that is built in and leaves no mark stays unseen, so the way stays: list the compiled files and say what nobody could read | - | No |
| A file that says that its content comes from another source | The search by words stays for this, for words such as "Generated from", "Copied from", "Retrieved from" and "taken from" | - | By `reviewer`, on the 78 wheels: it found the parts above |

## What leaves the machine

- The install took package data and the 78 wheels from `pypi.org` and
  `files.pythonhosted.org`, and `libmagic` from Homebrew's store at
  `ghcr.io`. The install step itself ran with `--offline`.
- **The tool asks PyPI for its latest version at each scan, unless
  `--no-check-version` is set.** The option is hidden from its help. By its
  code (`scancode/outdated.py`) it only fetches
  `https://pypi.org/pypi/scancode-toolkit/json`, and sends nothing of the
  scan. It was off in every scan.
- Every scan ran with all network use refused. A test before the first scan
  showed that the profile refuses a connection and a file outside `T`. The
  scans ended without an error, so they need no network. By `reviewer`: the
  logs do not record the sandbox itself, so this rests on the script
  `scan.sh`, which starts each scan under the profile, and on the log of
  times; no output of the test of the profile was kept.
- One fault: I started `scancode --help` once without `env -i` and without
  the sandbox. It scanned nothing. By its code the help ends before the
  check for a version; I did not watch the network. It made four empty
  folders, in `~/.cache` and in the temporary folder of the system. I
  removed them.

## What the tool holds inside its files

`AGENTS.md` asks for this record for a part inside a tool. From the read of
the wheels before the install; the parts that it missed are above.

| Part | File that names it | Terms | Case for the owner? |
|---|---|---|---|
| Two style sheets, `XSD2Schtrn.xsl` and `RNG2Schtrn.xsl`, in `lxml` | `lxml-6.2.1.dist-info/licenses/LICENSES.txt`: "unlicensed and copyright the respective authors". The two files name authors and no license | **no license named** | **yes**, answered: see "The owner's choice" |
| `iso-schematron.rng`, a schema of ISO/IEC, in `lxml` | its own header | a permission notice of its own: use, copy, modify, merge and distribute "for the purposes of developing, implementing, installing and using software based on the Schema" | **yes**, limited to a purpose; answered |
| Font GLYPHICONS Halflings 1.009 (five formats), in `scancode-toolkit-mini` | `formattedcode/templates/html-app/assets/bootstrap-fonts.ABOUT`: MIT, as part of Bootstrap 3.3.4. The table of names in the font: "2014 by Jan Kovarik. All rights reserved." | MIT by the `.ABOUT`. Bootstrap's page of that version says the set is normally not free and was made available "for Bootstrap free of cost" | **yes**, not clear; answered |
| iconv and libcharset, inside `lxml/etree*.so` | `LICENSES.txt`: "LGPL 2.1"; header `includes/extlibs/libcharset.h`: LGPL 2 or later; the symbols `_libiconv*` are in the file | LGPL-2.1 | no, free |
| libxml2, libxslt, libexslt, inside `lxml` | `LICENSES.txt` | MIT | no |
| zlib 1.4, inside `lxml` | `LICENSES.txt`; strings of the file | Zlib | no |
| Code of ElementTree in `lxml/_elementpath.py` | its header (Secret Labs AB, Fredrik Lundh) | the text that the project matched to `MIT-CMU` before | no, free (Blue Oak "Bronze") |
| Code of CPython in `lxml` (`xml.etree`, `difflib`) | `LICENSES.txt` | PSF-2.0 | no |
| Schematron skeleton, XSL files, in `lxml` | headers of the files | MIT in one, and texts of the zlib/libpng kind in the others | no |
| `test.py` of `lxml` | `LICENSES.txt`: GPL | not in the wheel | no |
| OpenSSL 4.1.1, inside `cryptography/hazmat/bindings/_rust.abi3.so` | `sboms/sbom.json`, with no license | Apache-2.0 by `LICENSE.txt` of OpenSSL at its tag `openssl-4.1.1` | no: the terms are clear, but not in the wheel |
| Rust crates in `cryptography` | `sboms/cryptography-rust.cyclonedx.json` | MIT, Apache-2.0, BSD-3-Clause; one with Unicode-3.0, one with the LLVM exception, one choice Apache-2.0 OR GPL-2.0-only | no |
| Code of CPython in `commoncode` (`fileutils.py`, `dict_utils.py`), `scancode-toolkit-mini` (the same two, `licensedcode/seq.py`) and `typecode` (`mimetypes.py`) | their files `.ABOUT`; `python.LICENSE` | `python` (Python-2.0) | no, free |
| `flatten` in `commoncode/functional.py` | its docstring: "This file is in the Public Domain" (E. S. Andreasen) | public domain | no, a statement of the author |
| ScanCode data sets | `scancode-data.ABOUT`, `NOTICE`, `license_key_index.json.ABOUT` | CC-BY-4.0 | no |
| Pure Python part of pyahocorasick in `license-expression` | `_pyahocorasick.ABOUT` | public domain | no |
| Other code in `scancode-toolkit-mini` | 35 files `.ABOUT` | MIT: DataTables, Bootstrap, HTML5 Shiv (its file says "MIT/GPL2"), jQuery, jsTree, Respond.js, attrs, python-frontmatter, mark.js, spectre.css, bundler, dephell_setuptools, pip, pool, Gibberish-Detector. BSD-3-Clause: D3.js, Django, pyserial. BSD-2-Clause: Whoosh, bashlex, groovy_lexer, pyrpm. Apache-2.0: Simple Sidebar, diff-match-patch, rpmhelper, robotframework, floss-strings. `interrupt.py` (Thread2): public domain, "or, if you prefer, under the MIT license" | no |
| Pygments 2.9.0, copied into `typecode` | `pygments.ABOUT` | BSD-2-Clause with parts BSD-3-Clause, Apache-2.0 and public domain | no |
| python-magic in `typecode` | `magic2.py.ABOUT` | MIT | no |
| PGPpy pattern and version code in `debian-inspector` | two files `.ABOUT` | BSD-3-Clause; MIT | no |
| Public Suffix List in `publicsuffix2` | `public_suffix_list.ABOUT` | MPL-2.0 | no |
| Terms of `file` 5.39, in `typecode-libmagic-system-provided` | `libmagic.ABOUT` | the mix that the owner agreed to. The wheel holds the texts and one Python file, and no library | no |
| Adobe CMap data in `pdfminer.six` | `pdfminer/cmap/README.txt` | BSD-3-Clause text | no |
| Adobe font metrics in `pdfminer.six` | `pdfminer/fontmetrics.py` | a notice like SPDX's `APAFML` | no, free (Blue Oak "Silver") |
| `arcfour.py`, `runlength.py` in `pdfminer.six` | their headers | public domain | no |
| Notation3 parser in `rdflib` | `plugins/parsers/notation3.py` | W3C Software License | no, free |
| N-Triples parser in `rdflib` | `plugins/parsers/ntriples.py` | "GPL 2, W3C, BSD, or MIT", a choice | no |
| `gemfileparser2` | two license files, and the header of the code | GPL-3.0-or-later OR MIT | no, the MIT side |

What the tool's scan of its own folder (3,732 files) gave next to it:

- The two XSL files: nothing. The schema: `iso-schematron-19757-3`, a name
  of its own, score 100. The font: nothing in all five files.
- iconv and libcharset: `LGPL-2.1-only` in `LICENSES.txt:49` and
  `LGPL-2.0-or-later` in the header. In the compiled `etree` file: nothing.
- OpenSSL in `cryptography`: nothing in `sbom.json`.
- It confirms most rows of the table, and it found the parts that the read
  had missed.
- Many names are no parts: the tool's code and tests of rules talk about
  licenses. `AGPL-3.0-only` in `licensedcode/required_phrases.py` is an
  example in a comment.
- Not scanned: the index of license data. It holds the texts of over 2,000
  licenses as data.

### Seen, and not counted as cases

These files point to another source and name no license for it. They were
seen in the read before the install, and the builder set them aside. They
are of the kind that the owner agreed to afterwards: see "Files that say
that their content comes from another source".

- `pefile.py`, lines 48-49: "taken from" a page of Stack Overflow, about 15
  lines.
- `packvers/_musllinux.py`, line 25: "Based on" a gist.
- Recipes of ActiveState in `jaraco.functools`, `importlib_metadata`,
  `more_itertools` and `commoncode/text.py`.
- Links to Stack Overflow in `beartype`, `ftfy`, `urllib3`, `rdflib`,
  `pyparsing`, `colorama` and `commoncode/version.py`.
- `requests/utils.py`: three functions "From mitsuhiko/werkzeug (used with
  permission)".

## How to remove everything

```sh
rm -r /private/tmp/claude-501/s/081381990855/scratchpad/scanner_trial
brew uninstall libmagic
```

Homebrew also keeps the downloaded file in its cache; `brew cleanup libmagic`
is the way to remove it (not tried).

## What was not done or not verified

- The scan of the whole environment of `evaluation/` did not end: I stopped
  it. How long it takes and how large the result is, is not known.
- Not scanned: `playwright/driver/node`, Microsoft's compiled driver and its
  resource file, the SDK of GitHub Copilot (all of `copilot`, to be safe),
  `mypy`, `librt`, `ast_serialize`.
- `fontTools`, which reads the tables of a font, was not tried.
- The search by words was not run again. The comparison is with its notes.
- Not tried: the tool on Linux, other options, another number of processes.
- The read before the install was by words, not of every file. The index of
  license data was not opened.
- Assumptions: Python 3.13, as in the project. Six processes. `__pycache__`
  left out, because it repeats the source.
- No text that was read spoke to an AI model.

## Sources

All accessed on 2026-12-26 and read as text or data by me, unless marked.

- `https://pypi.org/pypi/<name>/<version>/json` for the 78 packages, and the
  wheels that these pages name.
- https://github.com/aboutcode-org/scancode-toolkit at the tag `v33.0.0`:
  `NOTICE`; `pyproject-commoncode.toml` (from a copy of the main agent);
  `src/commoncode/__init__.py` (seen by the main agent, unverified by me).
- https://github.com/aboutcode-org/commoncode
- https://raw.githubusercontent.com/lxml/lxml/lxml-6.2.1/LICENSES.txt
- https://raw.githubusercontent.com/openssl/openssl/openssl-4.1.1/LICENSE.txt
- https://raw.githubusercontent.com/twbs/bootstrap/v3.3.4/LICENSE and
  https://raw.githubusercontent.com/twbs/bootstrap/v3.3.4/docs/_includes/components/glyphicons.html
- https://raw.githubusercontent.com/yaml/libyaml/master/License
- https://raw.githubusercontent.com/spdx/license-list-data/main/json/licenses.json
  for the marks of the OSI and the FSF
- https://blueoakcouncil.org/list.json and https://blueoakcouncil.org/copyleft.json
- https://github.com/Homebrew/homebrew-core/blob/HEAD/Formula/lib/libmagic.rb,
  through `brew info`

The trial was made by `implementer` from a brief of the main agent. The
results in JSON and the scripts are in the scratch folder, and not in this
repository.

`reviewer` and the check for hand-made parts read the note on 2026-12-26.
`reviewer` looked up 27 of the 42 rows of the comparison in the results, and
all 78 rows of the table of packages in the fetched package data, and found
each right. The check for hand-made parts found no hand-made part in the
trial. The main agent then changed the note: the license of the tool itself,
the owner's two later choices, the change of the rule, points 3 to 7 of the
result, the row of `big.txt`, the sentence on the logs of the network, and
the section "What goes next to the tool".
