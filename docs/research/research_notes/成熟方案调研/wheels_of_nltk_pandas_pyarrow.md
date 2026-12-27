# What the wheels of nltk, pandas and pyarrow hold

Read and access date for everything: 2026-12-27 (US Eastern Time). The
computer: a Mac with an Apple chip, macOS 15. The wheels: for macOS on an
Apple chip and CPython 3.13, or for any platform. Nothing was installed.

A wheel is the file in which PyPI ships a Python package. It is a zip archive.
This note says what the wheels **hold**. The note
`licenses_named_by_pyarrow_pandas_nltk.md` says what their license files
**name**; "row 49 of the earlier note" points to its tables.

"The list" is the list of licenses in `AGENTS.md`. "Mine" marks my own
conclusion. "Unverified" marks what I did not see myself.

## Result in short

1. The three packages bring five more: `joblib`, `cloudpickle`, `defusedxml`,
   `tqdm` and `tzdata`. `tzdata` is in the lock file only for Windows and
   Emscripten, so it is not installed on a Mac or on Linux. No version in the
   old lock file changes. All eight have a wheel for this computer.
2. The license of each of the eight packages is in the list.
3. One part needs the owner's yes before the install: the **documentation of
   `nltk`**. The wheel holds 59 files that may count as documentation, and
   `README.md` puts "NLTK documentation" under a Creative Commons license for
   non-commercial use only. The files themselves point to the license of the
   code. The project does not use them.
4. The part of RapidJSON under the JSON license ("Good, not Evil") is named
   by the license file of `pyarrow`. **No file of that part was seen in the
   wheel.** One header of Arrow with settings for RapidJSON is there. RapidJSON
   itself is probably not compiled in.
5. `pyarrow` holds OpenSSL **3.6.5**, not a version before 3. The old OpenSSL
   license in its license file does not fit the version that is inside.
6. The compiled files of `pyarrow` hold many libraries that no file of the
   wheel names: curl, bzip2, libxml2, the AWS and Azure libraries and more.
   The wheel names no license for them. They are for the next report.
7. No wheel holds a list of parts (an SBOM), a font or a picture file.
8. `nltk` holds about 40 pieces of code or text that name a source outside the
   package, with no terms for that source. Most of them load when the project
   imports `nltk.metrics.agreement`. The first form of this note missed about
   half of them. None adds a question for the owner. They are under (c), for
   the next report.

## The list for the owner

### (a) Terms that limit who may use a part or for what

**1. The documentation of `nltk` 3.10.4. The wheel holds it, or may hold it.**

- What it is: 59 text files with the ending `.doctest`, 773,778 bytes, in
  `nltk/test/`. Each explains a part of `nltk` with examples that also run as
  tests. `index.doctest` calls them "howto". The help texts inside the code
  may count as documentation too.
- What shows the terms: `nltk-3.10.4.dist-info/licenses/README.md`, lines
  46-47, and the same text in `METADATA`, lines 130-131. The documentation is
  under Creative Commons Attribution-Noncommercial-No Derivative Works 3.0
  United States.
- What makes it unclear: 56 of the 59 files say "For license information, see
  LICENSE.TXT", and that file is Apache-2.0. Three say nothing:
  `childes.doctest`, `bleu.doctest`, `paice.doctest`. No file says which files
  are "the documentation". It may mean only the web site (mine).
- What the terms ask: I read the general text of version 3.0, not the one for
  the United States. It lets you copy and pass on the work with credit. The
  rights may not be used in a way "primarily intended for or directed toward
  commercial advantage" (section 4b). Changed copies may not be passed on. It
  asks nothing more of a person who only reads the files.
- Ratings: the Open Source Initiative (OSI) does not approve it. The Free
  Software Foundation (FSF) has no mark for it in the SPDX data. The Blue Oak
  Council does not rate it. By `AGENTS.md` it is not a free license, because
  it bars commercial use and changed copies. So it is a case of (b) too.
- Does the project touch it? No. `nltk.metrics.agreement` is Python code with
  the Apache notice. By a reading of the import lines, it loads no
  `.doctest` file.
- Same terms in the project already? Not this license. `docs/sources.md` has
  one near case: a file of example data in Inspect that may be for
  non-commercial use only. The owner agreed to it on 2026-12-26.

**2. The JSON license, for `bin/jsonchecker/` of RapidJSON. Named by
`pyarrow`, not seen in the wheel.**

- What shows it: `pyarrow-27.0.0.dist-info/licenses/LICENSE.txt`, lines
  1278-1280. They say that it is enough to leave that folder out.
- What that folder is, by the license file: the only code under the JSON
  license in the source of RapidJSON. RapidJSON itself is under MIT. The file
  also says that RapidJSON is "statically linked in certain binary
  distributions, like the python wheels".
- What was seen of the folder: no file with `jsonchecker` in its name, and the
  word in no file but `LICENSE.txt`.
- What was seen of RapidJSON, in readable files: two traces, and neither is
  its code. `include/arrow/json/rapidjson_defs.h` is a header of Arrow, under
  Apache-2.0. It is to be included "before including any RapidJSON headers",
  and it puts RapidJSON into the namespace `arrow::rapidjson`. No other file
  of the wheel includes it. `include/arrow/util/value_parsing.h`, line 130, is
  a comment with a link to the site of RapidJSON.
- What was seen of RapidJSON, in compiled files: no word and no symbol with
  `rapidjson` in any of the 40 files of `pyarrow`. Code of RapidJSON would sit
  in `arrow::rapidjson`, and the files kept the names of much other code. The
  JSON code that shows is simdjson: 676 symbols in `libarrow`. A test header,
  `include/arrow/json/test_common.h`, includes simdjson too. So RapidJSON is
  probably not compiled in any more, and the header and the license text are
  left over (mine). This is a hint and no proof.
- What the terms ask: the software may be used for good and not for evil.
  OSI: not approved. FSF: marked as not free. Blue Oak: not rated.
- Mine: a part that the wheel does not seem to hold needs no yes. But
  `docs/status.md`, point 14, tells the owner that step 3 asks about it. So
  the owner should hear this result.

### (b) Terms that are not a free or open-source license

No part beyond the documentation of `nltk` above. Three that look like it are
free by the rule of `AGENTS.md`, because the Blue Oak Council rates them:

- `nltk/lazyimport.py`: the **eGenix.com Public License 1.1.0**. The project
  *does* run this file: `nltk/__init__.py`, line 175, loads it. Blue Oak:
  "Bronze". OSI: not approved. FSF: no mark. It lets you use, change and pass
  on the code if the license stays with it. It says that installing means
  agreeing, and it names German law. The wheel holds only a link to the text;
  I read the text in the scanner's own data. The head of the file also says
  "All Rights Reserved". `docs/sources.md` has nothing under this license.
- The Tcl license, for code in `pandas`. Blue Oak: "Bronze". OSI: no.
- The notice for c-ares in `pyarrow`. The scanner calls it `NTP`, which the
  OSI approves; the text also fits the older `HPND` form with the name of
  M.I.T. in it (mine). Both ids are approved by the OSI.

### (c) No license named, or not clear which terms hold

For the owner's next report. The work does not stop for these.

In `pyarrow`, inside compiled files, with no name and no license in the wheel
(the versions are from marks in the files):

- curl 8.23.0, bzip2, mimalloc, simdjson, uriparser, nlohmann/json 3.12.0,
  Abseil 20260107.1, Protocol Buffers 36.2 (the wheel names a license only for
  code copied from it), xsimd.
- For Amazon S3: AWS SDK for C++ 1.11.920, aws-crt-cpp 0.44.5, ten libraries
  `aws-c-*`, s2n 1.7.14, cJSON.
- For Google and Azure storage: google-cloud-cpp 2.37.0, CRC32C code, the
  Azure SDK for C++, libxml2, nanoarrow 0.9.0.
- For computing and for Arrow Flight: utf8proc; and, inside gRPC, code made
  from the interface files of Envoy, xDS and others.
- As far as I know, each is under a free license of its own. **Unverified**:
  this read did not fetch their license files.

In `pyarrow`, in readable files:

- `include/arrow/c/dlpack_abi.h`: "Taken from" the project DLPack. A copyright
  line and no license.
- Short code with a link only: `include/arrow/util/bit_util.h`, line 60, and
  `pcg_uint128.hpp`, line 193 (bit tricks from a page of Stanford).
- `NOTICE.txt`, lines 29-32: CMake code with "All rights reserved" and no
  license. A later entry gives BSD-3-Clause for CMake. It is build code.
- Four small `.parquet` test files. Their words ("carat", "Ideal") look like a
  known table on diamonds (mine). No origin is named.

In `nltk`. For each part, **no file of the wheel names the terms of the
source**. Most of the files carry the notice of `nltk` itself, which points to
Apache-2.0. "Loaded" means that the import of `nltk.metrics.agreement` reaches
the file, by a reading of the import lines from `nltk/__init__.py` on. Nothing
was run.

| File and line | Source that is named | Loaded? |
|---|---|---|
| `tokenize/util.py:107`, `:170` | the tokenizer of Moses: ranges of characters, and a port of a check | yes |
| `translate/nist_score.py:108` | a script of Moses: how a value is computed | yes |
| `translate/bleu_score.py:474`, `:636` | `mteval-v13a.pl`: a test example, and a counter that follows the script | yes |
| `tokenize/nist.py:1-14` | `mteval-v14.pl` of NIST, also in Moses, and a port in `nmtpy` | no |
| `stem/snowball.py:19`, `:307` | the Snowball stemmers of Martin Porter; the Arabic one is in the repository `snowballstem/snowball` | yes |
| `stem/porter.py:15-17`, `:72` | the page of Martin Porter, and "other modified implementations found on the web" | yes |
| `stem/lancaster.py:333` | Whoosh, one function | yes |
| `stem/rslp.py:8-13` | a paper, and C code of a Brazilian university | yes |
| `translate/gale_church.py:11`, `:148` | the aligner of Gale and Church, from a paper and its C code | yes |
| `translate/ibm3.py:212` | GIZA++, three start values | yes |
| `corpus/reader/wordnet.py:2109` | `pywordnet` of Oliver Steele | yes |
| `corpus/reader/wordnet.py:762-763` | "an implementation of Ted Pedersen's" method "from the Perl Wordnet module" | yes |
| `corpus/reader/framenet.py:808`, `:938` | Stack Overflow; a GitHub gist | yes |
| `corpus/reader/framenet.py:2066`, `:2208` | excerpts of a book on FrameNet | yes |
| `corpus/reader/rte.py:18` | one example of the RTE3 texts | yes |
| `tokenize/destructive.py:22`, `:131` | the tokenizer of Robert MacIntyre: a list of contractions | yes |
| `tokenize/treebank.py:5`, `:16`, `:98` | the same source: `tokenizer.sed` of the Penn Treebank | yes |
| `tokenize/toktok.py:1`, `:31` | `tok-tok.pl` of Jon Dehdari | yes |
| `tokenize/casual.py:85-86` | a pattern of John Gruber, from a GitHub gist | yes |
| `tokenize/casual.py:263` | "See" `html.py` of `w3lib` (Scrapy), at a function on HTML signs | yes |
| `tokenize/texttiling.py:518` | "Pasted from the SciPy cookbook": a function | yes |
| `tokenize/punkt.py:4-5`, `:1070` | "the original code" of Kiss and Strunk | yes |
| `tag/brill.py:92` | 37 templates of the `fntbl` distribution | yes |
| `ccg/lexicon.py:377` | a small grammar of `openccg` | yes |
| `metrics/aline.py:11-15` | ALINE, "Copyright 2002 by Grzegorz Kondrak" | yes |
| `tree/prettyprinter.py:11` | the project `disco-dop` | yes |
| `treeprettyprinter.py:11` | the same | no |
| `lm/api.py:62` | "Heavily inspired by" `random.choices` of Python 3.6 | yes |
| `sem/relextract.py:111` | "Inspired by example from effbot.org" | yes |
| `util.py:231`, `:263` | David Mertz, two short functions | yes |
| `util.py:848` | `docutils`, one function | yes |
| `util.py:1124` | the recipes in the documentation of Python | yes |
| `util.py:1447` | effbot.org, one function | yes |
| `misc/chomsky.py:2-7` | a recipe of ActiveState, with phrases "from actual books and articles written by Noam Chomsky" | yes |
| `misc/wordfinder.py:8` | "Simplified from PHP version by Robert Klein" | yes |
| `misc/sort.py:15` | a book on algorithms | no |
| `sentiment/vader.py:12`, `:113` | "Modifications to the original VADER code"; a list on Wiktionary next to a list of words | no |
| `langnames.py:8-14` | the language codes ISO 639-3, "(C)" SIL | no |
| `app/nemo_app.py:2` | a recipe of ActiveState, with four pictures as text | no |
| `draw/table.py:24` | a recipe of ActiveState | no |
| `draw/util.py:30-33` | ideas of `CLIG` | no |
| `chat/util.py:8`, `chat/eliza.py:9` | an Eliza by Joe Strout and others | no |
| `chat/suntsu.py:11-14` | quotes of "The Art of War", translated by Lionel Giles, 1910, "Hosted by the Gutenberg Project" | no |
| `test/*.doctest` | examples from outside collections, papers and a book, such as `ccg_semantics.doctest:328` and `portuguese_en.doctest:239` | no |

Two rows of this table were added by the main agent on 2026-12-27: those of
`translate/bleu_score.py` and of `corpus/reader/wordnet.py:762-763`. `reviewer`
found them in its second read, with words that this note had not searched,
such as "perl" and "emulate", and read from the import lines that both files
are loaded. Nobody knows whether code was copied or only the method was
followed. The table has 44 rows now, and 33 of them are loaded. So more
sources may be there.

What I believe about five sources, all **unverified**: Moses is under an LGPL,
Snowball under BSD-3-Clause, VADER under MIT, `w3lib` under BSD-3-Clause, and
answers on Stack Overflow under a CC-BY-SA license. If that is right, each is a
free license. An LGPL is not in the list of `AGENTS.md`, but for a part inside
a tool the list does not apply. What is not clear for Moses: the file names
Moses, and gives only the terms of `nltk`. `AUTHORS.md`, lines 365-381, names
the authors of the Porter and the Arabic Snowball stemmer as people "whose work
we've taken and included". It names no terms.

In `pandas`, with no terms for the source in the wheel unless the line says so:

- From matplotlib: `io/formats/_color_data.py:3`, `util/_decorators.py:344`,
  `plotting/_matplotlib/tools.py:139`, `io/formats/format.py:1883`. The second
  links to the license page of matplotlib. The wheel holds no copy of it.
- `io/sas/sas_xport.py:4` (code by Jack Cushman), `io/stata.py:4` (PyDTA and
  Statsmodels), `core/_numba/extensions.py:8` (numba).
- `core/interchange/dataframe_protocol.py:2` and
  `tests/interchange/test_spec_conformance.py:2`: copies from
  `data-apis/dataframe-api`.
- `_typing.py:105`: a type from `hauntsaninja/useful_types`.
- `io/excel/_base.py:1483`: "Adopted from xlrd".
- `_config/display.py:20`: "slightly modified from the way IPython handles" it.
- `io/sas/sas_constants.py:263-264`: a list, with links to SAS and to the
  project `parso` of EPAM.
- `io/clipboard/__init__.py:467`: "heavily based on" a page of Microsoft. It is
  inside the copy of pyperclip.
- `core/arrays/numpy_.py:256`: "Lightly modified version of" a class of NumPy.
  The wheel has the license of NumPy, BSD-3-Clause.
- `tests/tools/test_to_datetime.py:560`: "adapted from" a test of Python. The
  wheel has the license of Python.
- Stack Overflow: `core/indexes/range.py:971`,
  `core/_numba/kernels/min_max_.py:47`, `core/generic.py:1498`,
  `util/_exceptions.py:58`, `_testing/_warnings.py:268`, `io/sql.py:1628` and
  `:2547`, and six tests. Some may be a link only.
- Example data in tests: `tests/reshape/test_melt.py:1069` (a page of UCLA),
  `tests/io/test_stata.py:742` (the World Bank),
  `tests/io/parser/test_read_fwf.py:105` (a link to a help page of IBM),
  `tests/tseries/offsets/test_fiscal.py:59`, `:172`, `:383`, `:512`
  (Wikipedia).

In `pyarrow`, more in readable files, with no terms for the source:

- `include/arrow/type.h:822`: a layout "Adapted from TU Munich's UmbraDB",
  Velox and DuckDB.
- `include/arrow/util/formatting.h:139`: "Based on fmtlib's format_int class".
- `include/arrow/vendored/xxhash/xxhash.h:4334`: some lines "Adapted from"
  `highwayhash` of Google.
- `vendored/version.py:248`: a scheme "taken from" `setuptools`. It is inside
  the copy of `packaging`.
- `include/arrow/util/bit_util.h:240` (the page of Stanford again) and `:263`
  (Stack Overflow).
- With terms in the wheel: `include/arrow/status.h:13` (Kudu and TensorFlow),
  `include/arrow/util/decimal.h:279` (Apache ORC) and
  `include/arrow/ipc/feather.h:18` (Feather). `LICENSE.txt` and `NOTICE.txt`
  put all four under Apache-2.0.

In `joblib`:

- `_utils.py`, line 1: "Adapted from" an answer on Stack Overflow.
- `test/test_numpy_pickle.py`, line 56: a list "borrowed from dill".

- `disk.py`, line 85: "adapted from the one in shutil.rmtree", code of Python.
  No file of the wheel names the terms of Python.

In `cloudpickle`: lines 572 and 1442 of `cloudpickle.py` are "inspired by" code
of Python and a "backport of" it. No terms of Python are named.

In `defusedxml`: `ElementTree.py:39` is "based on" a test helper of Python. The
file and the wheel name the license of Python.

In `tqdm` and `tzdata`: none. `tqdm` links to Stack Overflow as a reference
(`std.py:806`).

Does the longer list under (c) change (a) or (b)? No. No file of a wheel names
a limit on the use, or terms that are not free, for any of these sources. But
the terms at the sources were not read, so this is no proof.

### (d) The license of a package itself is outside the list

None.

## The packages

| Package | Version | License by the package data | In the list | Wheel, bytes | Files |
|---|---|---|---|---|---|
| nltk | 3.10.4 | field `license`: "Apache License, Version 2.0" | yes | 1,722,994 | 382 |
| pandas | 3.1.2 | expression: BSD-3-Clause | yes | 11,193,677 | 1,558 |
| pyarrow | 27.0.0 | expression: Apache-2.0 | yes | 38,789,891 | 750 |
| joblib | 1.6.0 | expression: BSD-3-Clause | yes | 306,115 | 141 |
| cloudpickle | 3.1.3 | expression: BSD-3-Clause | yes | 22,399 | 7 |
| defusedxml | 0.7.1 | "PSFL"; classifier: Python Software Foundation License; the wheel's `LICENSE` is the PSF License Version 2 | yes, as PSF-2.0 | 25,604 | 16 |
| tqdm | 4.70.2 | "MPL-2.0 AND MIT" | yes | 80,326 | 39 |
| tzdata | 2026.6 | "Apache-2.0" | yes | 348,210 | 633 |

Which package brings which: `nltk` needs `click`, `defusedxml`, `joblib`,
`regex` and `tqdm`. `joblib` needs `cloudpickle`. `pandas` needs `numpy`,
`python-dateutil` and, on Windows and Emscripten, `tzdata`. `pyarrow` needs
nothing. `click`, `regex`, `numpy` and `python-dateutil` are in the old lock
file with the same versions and the same files, so they were not read again.

## The parts of each package

"Held" means seen in the wheel. "Held (hint)" means that symbols or words in
a compiled file show it. A symbol is the name of a function that the build
left in the file. It is a hint and no proof. "Named only" means that a
license file names it and no trace was seen.

### nltk

| Part | File | Terms | In the wheel? |
|---|---|---|---|
| The code | `LICENSE.txt`; a line in nearly every file | Apache-2.0 | held |
| Documentation | `README.md:46-47`; `test/*.doctest` | see (a) 1 | unclear, see (a) 1 |
| Corpora (collections of texts) | `README.md:48-49` | each its own | **not held**: the wheel has only `.py`, `.doctest` and `VERSION`, next to its package data |
| Lazy import | `lazyimport.py:1-3` | eGenix 1.1.0 | held, and run by `import nltk` |
| Decorators | `decorators.py:3` and `429-447` | "BSD License"; the text has two conditions (BSD-2-Clause) | held, and run by `import nltk` |
| Averaged perceptron tagger | `tag/perceptron.py:1-9` | MIT | held |
| Tree transformations | `tree/transforms.py:3`, `treetransforms.py:3` | copyright of the Oregon Graduate Institute, then the notice of `nltk` | held |
| Sinica Treebank | `corpus/reader/sinica_treebank.py:21-23` | CC-BY-NC-SA-2.5, for the data | named only: the file is a reader |
| PanLex Swadesh lists | `corpus/reader/panlex_swadesh.py:39` | CC0-1.0, for the data | named only |

### pandas

| Part | File | Terms | In the wheel? |
|---|---|---|---|
| The code | `licenses/LICENSE` | BSD-3-Clause | held |
| packaging | `util/version/__init__.py:5` | Apache-2.0 or BSD-2-Clause | held |
| pyperclip | `io/clipboard/__init__.py` | BSD-3-Clause | held |
| sas7bdat | `io/sas/sas7bdat.py` | MIT | held |
| haven | `tests/io/test_spss.py`, six places | MIT | held, in tests |
| Python (`strptime`) | `_libs/tslibs/strptime*.so`, a text in it | `PSF_LICENSE`: the four agreements of Python and 0BSD | held (hint) |
| UltraJSON | `_libs/_ujson*.so` | BSD-3-Clause | held (hint) |
| Number decoder of Tcl | `ULTRAJSON_LICENSE:75-114`; `_createDouble` and `_decode_numeric` in `_ujson*.so` | `TCL` | held (weak hint) |
| fast_float 8.2.10 | `pandas_parser`, `parsers`, `parsing` | three texts: Apache-2.0, BSL-1.0, MIT | held (hint) |
| xsimd | `_libs/algos*.so` | BSD-3-Clause | held (hint) |
| klib | `hashtable`, `join`, `algos` | MIT | held (hint) |
| NumPy dates | many files in `_libs/` | BSD-3-Clause | held (hint) |
| Bottleneck, dateutil, pyupgrade, StatsBase.jl | their license files | in the list | nobody could tell |
| musl, with its math code and its password code | `MUSL_LICENSE` | MIT; the math code "extremely permissive"; one part public domain | nobody could tell. No trace of the password code |

`pandas/pyproject.toml`, lines 28-48, lists the license of each license file.
It calls the one of UltraJSON "BSD-3-Clause AND TCL".

The seven rows of `pandas` outside the list in the earlier note:

- BeOpen, the CNRI agreement for Python 1.6.1 and CWI: they are parts of the
  license of Python (`Python-2.0`, approved by the OSI). One compiled file
  points to it. `mypy`, `librt` and `typing_extensions` hold the same
  agreements (`docs/sources.md` and `scancode_trial.md`).
- Tcl: a weak hint that the code is inside.
- BSL-1.0, for fast_float: the code is inside. Three license texts lie next to
  each other, and no file of the wheel says that one may choose. BSL-1.0 is
  approved by the OSI.
- The two of musl: no trace seen.

### pyarrow, in readable files

| Part | File | Terms |
|---|---|---|
| The code | nearly every file | Apache-2.0 |
| LevelDB | `include/arrow/status.h:1-3` | "a BSD-style license" |
| Asylo | `include/arrow/result.h` | Apache-2.0 |
| mman-win32 | `include/arrow/io/mman.h` | MIT |
| Date library of Howard Hinnant | `include/arrow/vendored/datetime/` | MIT |
| double-conversion | `include/arrow/vendored/double-conversion/`, 12 files | BSD-3-Clause |
| pcg | `include/arrow/vendored/pcg/` | Apache-2.0 OR MIT |
| portable-snippets | `vendored/portable-snippets/debug-trap.h` | CC0-1.0 |
| SafeInt | `include/arrow/vendored/safeint/` | MIT |
| xxHash | `include/arrow/vendored/xxhash/xxhash.h` | BSD-2-Clause |
| Folly | `vendored/ProducerConsumerQueue.h` | Apache-2.0 |
| pythoncapi_compat | `include/` and `src/arrow/python/vendored/` | 0BSD |
| numpydoc | `vendored/docscrape.py` | "the BSD License"; `LICENSE.txt:1971`: BSD-2-Clause |
| packaging | `vendored/version.py` | Apache-2.0 or BSD-2-Clause |
| Logging code of Ray | `include/arrow/util/logging.h:141` | Apache-2.0, in `LICENSE.txt:484` |
| NumPy dates | `src/arrow/python/datetime.cc:103` | BSD-3-Clause, in `LICENSE.txt:281` |
| Test files of Apache ORC | `tests/data/orc/`, with a `README.md` | from the source of Apache ORC, which is Apache-2.0 |
| Boost, hash code | `include/arrow/util/hash_util.h:24-62` | BSL-1.0, in `LICENSE.txt:313` |
| LLVM, code for random numbers | `include/arrow/testing/uniform_real.h:20-24` | Apache-2.0 with the LLVM exception, in `LICENSE.txt:866` |
| glog, one class | `include/arrow/util/logging.h:223` | "BSD" text of three conditions (BSD-3-Clause), named in `LICENSE.txt` |

All are held. Two names are new against the earlier note: `pythoncapi_compat`
and DLPack, which is under (c).

### pyarrow, inside compiled files

Each row was found by symbols or by words. "Named" means that `LICENSE.txt`
names it.

| Part and version mark | Compiled file | Named? | Terms by the wheel |
|---|---|---|---|
| OpenSSL 3.6.5 ("29 Sep 2026") | `libarrow`, `libarrow_flight` | the text for versions before 3 | not named for version 3. Apache-2.0 by the earlier note (unverified) |
| zlib 1.4 | `libarrow` | yes | Zlib |
| zstd 1.5.7, lz4, Brotli, snappy | `libarrow` | yes | BSD-3-Clause, BSD-2-Clause, MIT, BSD-3-Clause |
| Apache ORC 2.2.2 | `libarrow` | yes | Apache-2.0 |
| Apache Thrift | `libparquet` | yes | Apache-2.0 |
| re2 | `libarrow_compute`, `libarrow_flight` | yes | BSD-3-Clause |
| gRPC 1.84.0 | `libarrow_flight` | yes | Apache-2.0 |
| c-ares | `libarrow_flight` | yes | old notice with the name of M.I.T. |
| opentelemetry-cpp 1.30.0 | `libarrow` | yes | Apache-2.0 |
| FlatBuffers, fast_float, double-conversion, date library, xxHash, base64 | `libarrow` | yes | in the list |
| utfcpp | `libarrow` | yes | BSL-1.0, by its text |
| pcg | `libarrow_acero` | yes | Apache-2.0 OR MIT |
| curl 8.23.0 | `libarrow`, `libarrow_s3`, `libarrow_gcs` | **no** | none |
| bzip2, mimalloc, simdjson, uriparser, xsimd | `libarrow` | **no** | none |
| nlohmann/json 3.12.0 | `libarrow`, `libarrow_gcs` | **no** | none |
| Abseil 20260107.1 | eight libraries, mostly `libarrow` and `libarrow_flight` | **no** | none |
| Protocol Buffers 36.2 | `libarrow`, `libarrow_flight`, `libarrow_substrait` | only copied code | BSD-3-Clause, for that code |
| utf8proc | `libarrow_compute` | **no** | none |
| AWS SDK 1.11.920, aws-crt-cpp, `aws-c-*`, s2n 1.7.14, cJSON | `libarrow_s3` | **no** | none |
| google-cloud-cpp 2.37.0, CRC32C code | `libarrow_gcs` | **no** | none |
| Azure SDK for C++, libxml2, nanoarrow 0.9.0 | `libarrow_azure` | **no** | none |

`import pyarrow` loads `libarrow`, `libarrow_python`, `libarrow_compute`,
`libarrow_acero`, `libarrow_dataset`, `libarrow_substrait` and `libparquet`,
by the output of `otool -L`. `libarrow_s3`, `libarrow_gcs`, `libarrow_azure`
and `libarrow_flight` are loaded only by the modules for S3, Google, Azure and
Flight. So c-ares and libxml2 lie on the disk, and tables do not use them.

The twelve rows of `pyarrow` outside the list in the earlier note:

| Row | Part | In this wheel? |
|---|---|---|
| 6 | Boost code, BSL-1.0 | held, a few lines: `include/arrow/util/hash_util.h`, lines 24-62, "Hash utilities from Boost". No Boost library was seen |
| 19 | utfcpp, BSL-1.0 | held (hint): the class `utf8::invalid_utf8` and others |
| 27 | mingw-w64 code, ZPL-2.1 | named only; it is for Windows |
| 39 | `jsonchecker`, JSON license | no file of it seen, see (a) 2 |
| 41, 43, 44 | test files of snappy: a picture, a PDF, texts | not held: no such file |
| 49 | c-ares | held (hint), in `libarrow_flight` |
| 51 | OpenSSL before 3 | not held: the mark is 3.6.5 |
| 79 | LLVM, NCSA by `NOTICE.txt` | held, a port: `include/arrow/testing/uniform_real.h`, lines 20-24, from libc++ of LLVM. `LICENSE.txt:863-866` puts code from LLVM under Apache-2.0 with the LLVM exception. No symbol of LLVM |
| 82 | CMake, no license | named only; it is build code |
| 87 | web site by Jekyll | not held |

Also named, with no trace in compiled files: RapidJSON (a header of Arrow with
settings for it is there, see (a) 2), msinttypes, gflags, glog, UCX and LLVM as
a library. `include/arrow/util/config.h`, line 56, says that glog is
not used as a library; one class copied from it is in the table above. jemalloc is not in: the file holds the words "jemalloc support is
not built". The rest of the rows marked "copy" are build scripts, R, Java, or
code of which a compiled file leaves no mark.

### joblib, cloudpickle, defusedxml, tqdm, tzdata

| Package | Part | File | Terms |
|---|---|---|---|
| joblib | loky **3.6.0**, a copy | `externals/loky/__init__.py:45` | no license file next to it. Two files say "Licensed to PSF under a Contributor Agreement". BSD-3-Clause for loky 3.7.0 by the earlier note |
| joblib | code of Python, adapted; one part "Copied from Python 3.14.7" | `externals/loky/_base.py`, `process_executor.py`, and in `backend/`: `resource_tracker.py`, `stdlib_py314_resource_tracker.py` and eight more, `process.py` and `queues.py` among them | not named, but for the two files above; PSF-2.0 as code of Python (mine) |
| joblib | one function of NumPy 1.10.2 | `numpy_pickle_utils.py:246` | not named there; NumPy is BSD-3-Clause |
| joblib | cloudpickle | - | **no copy any more**: it is a package of its own |
| cloudpickle | the code, from the `cloud` package of PiCloud | `cloudpickle.py:19-50` | BSD-3-Clause |
| defusedxml | the code | `LICENSE` | PSF-2.0 |
| tqdm | files of one author; the rest | `LICENCE:9-26`; `LICENCE:29-49` | MPL-2.0; MIT |
| tzdata | the package | `licenses/LICENSE` | Apache-2.0 |
| tzdata | tables of time zones | `zone.tab`, `zone1970.tab`, `zonenow.tab`, `iso3166.tab`, `leapseconds`, `tzdata.zi` | "in the public domain", said in each file. By `AGENTS.md` this counts as free |

## The scan

ScanCode Toolkit 33.0.0 read each unpacked wheel. No scan had an error or
reached the limit of 30 minutes.

| Scan | Files | Seconds | Files with no finding |
|---|---|---|---|
| cloudpickle | 7 | 14 | 4 |
| defusedxml | 16 | 12 | 3 |
| joblib | 141 | 14 | 118 |
| nltk | 382 | 41 | 26 |
| tqdm | 39 | 13 | 37 |
| tzdata | 633 | 17 | 623 |
| pandas | 1,558 | 159 | 1,534 |
| pyarrow | 750 | 119 | 58 |
| the opened archives | 39 | 12 | 39 |

I read every finding, grouped by license and by matched words, and opened the
files where the group did not explain itself. The tool was wrong or loose in
these places:

- `MPL-2.0` in `pandas/tests/plotting/frame/test_frame_color.py`: it is the
  name of a test, `test_mpl2_color_cycle_str`.
- `MPL-2.0` in `pyarrow/include/arrow/io/mman.h`: the text says MIT.
- `GPL-1.0-or-later` in `PSF_LICENSE` of `pandas`: sentences about the GPL.
- `BSD-3-Clause` for "Zero-Clause BSD": it is 0BSD.
- `BSD-3-Clause` in `nltk/decorators.py`: the text has two conditions.
- `Python-2.0` for "Licensed to PSF" and for `PSFL`: PSF-2.0.
- `CC-BY-4.0` in `LICENSE.txt:1387` of `pyarrow`: the text gives no version.
- `proprietary-license` for `README.md` of `nltk`: it is the line on corpora.
- `Unknown` in `nltk/downloader.py`: a default value in the code.
- `BSD-3-Clause` in `libarrow` and `libarrow_flight`: a text of OpenSSL on
  code for one kind of chip, "SPDX BSD-3-Clause". This one is right.

The scan said nothing about the unnamed libraries of `pyarrow`. They came
from the symbols and the words in the compiled files.

## The lists of parts

None of the eight wheels holds one. There is no folder `sboms`, no CycloneDX
or SPDX file and no JSON file at all. So `jq` had nothing to read.

## The search by words

The first search looked for these words. The number is the lines that hold
them; one line can hold more than one. "vendored" 134, "Wikipedia" 68, "taken
from" 63, "port of" 52 (mostly "import of"), "derived from" 52, "Stack
Overflow" 36, "code from" 34, "adapted from" 33, "extracted from" 27, "copied
from" 18, "all rights reserved" 17, "generated from" 15, "ported from" 11,
"excerpt" 8, "retrieved from" 8, "permission to" or "is" 8, "originally" with
one of five words 7, "downloaded from" 7, "obtained from" 7, "inspired by" 6,
"public domain" 6, "Creative Commons" 6, "based on" with "code" or a link 5,
"non-commercial" 3, "ActiveState" 3, "borrowed from" 2, a gist 2, "credit to" 1.
It gave **634 lines**: 42 in the five small packages, 148 in `nltk`, 215 in
`pandas` and 229 in `pyarrow`. All 634 were read again one by one on
2026-12-27, after the review.

The second search used further words: "based on" 516, "derived from" 52,
"Python port", "version" or "implementation" 52, "adapted from", "by", "for" or
"to" 36, "written by" 34, "copy" or "copied from" 30, "originally" 29,
"modification(s) to", "of", "by" or "from" 25, "port of", "from" or "to" 22,
"modified from", "by" or "version" 18, "thanks to" 13, "credit" 12, "inspired
by" 7, "contributed by" 5, "original code", "author" and the like 4,
"reimplementation" 3, "reference" or "official implementation" 3,
"implementation of" with a link 3, "borrowed from" 2, "translated from" or
"translation of" 2, "follows the algorithm" 1, "courtesy of" 0; and lines that
name an author, 347. It gave **1,203 different lines**. 141 of them were in the
first search. Of the other 1,062, 716 were read one by one. The 346 lines with
an author were read only as a sorted list of names.

The third search used phrases that the second had shown, such as "pasted from",
"simplified from", "heavily based", "quoted from", "code from" and "from" with
a link. It gave **358 different lines**, and all were read.

Last, the links to other sites in the eight packages: **529**, each once for a
file, without links to the own site, to issues and, outside `nltk`, to the pages
of Python and NumPy. All were read. They showed sources that no word had shown, such as
`w3lib` and `parso`.

Lines were cut at 110 to 190 characters for the read. Where a hit named a
source, the lines around it were read too. Every such hit is now under (c) or
in the tables. Hits that only point to a page to read more are not listed.

Another search looked for limits, such as "academic use" and "used with
permission". In code it found only the Sinica Treebank line.

A search for text that speaks to an AI model found none.

## Fonts, pictures, archives and compiled files

- **Fonts and picture files: none.** `nltk/app/nemo_app.py` holds four
  pictures as text.
- **Archives:** no file holds a folder. 39 files are packed: 35 in
  `joblib/test/data/` (37 to 1,021 bytes each) and 4 in
  `pyarrow/tests/data/orc/` (50, 323, 19,313 and 182,453 bytes). All were
  opened and scanned. They hold small tables and made-up values. No notice.
- **Other test data:** 4 `.parquet`, 4 `.orc` and 1 `.feather` file in
  `pyarrow`, from 0.5 to 31 KB each; 20 `.npy` and 10 `.pkl` files in `joblib`. Only
  the plain words in them were looked at.
- **Time zones:** `tzdata` holds about 600 small binary files made from the
  public tables.
- **Compiled files: 85.** 45 in `pandas` (18.5 MB) and 40 in `pyarrow`
  (124 MB). The largest are `libarrow` (31.3 MB), `libarrow_flight` (24.8 MB)
  and `libarrow_compute` (16.5 MB). In `pyarrow`, 9 of the 19 `.dylib` files
  are three libraries, each three times.
- All compiled files link only to each other and to libraries of macOS.
  `libarrow_azure` uses `libiconv` of macOS and does not hold it.

**What nobody could read:** the machine code of the 85 files. A library that
is built in and leaves no name stays unseen. "Held (hint)" and "not seen" above rest
on symbols and words. No tool closes this gap. A list of parts from the makers
would, and the wheels hold none.

## What was fetched

From `files.pythonhosted.org`, by the addresses in the lock file. Each file
matched the size and the SHA-256 of the lock file.

| Wheel | Bytes | SHA-256 |
|---|---|---|
| `cloudpickle-3.1.3-py3-none-any.whl` | 22,399 | `1654f4f18e416447210a63c5c25a135d65a292156aa5fa519dfa4baf7726dddb` |
| `defusedxml-0.7.1-py2.py3-none-any.whl` | 25,604 | `a352e7e428770286cc899e2542b6cdaedb2b4953ff269a210103ec58f6198a61` |
| `joblib-1.6.0-py3-none-any.whl` | 306,115 | `3dbbf9f6e4b592a2357b854608e980fe6390d131d7a82f011a377ef2ebef7aba` |
| `nltk-3.10.4-py3-none-any.whl` | 1,722,994 | `769ba5413f265b7d3e87cd163cc28efa01e29eeef8bb6080bc907949d9fcfb51` |
| `pandas-3.1.2-cp313-cp313-macosx_11_0_arm64.whl` | 11,193,677 | `7993f966066ad8d33e0011bc13937205e1a679fde3dae97a2f46c712dffce375` |
| `pyarrow-27.0.0-cp313-cp313-macosx_12_0_arm64.whl` | 38,789,891 | `6b5e24acc271458145b55a89af2e4bd5dbceec6bd032bb44acd4714b83b0ecce` |
| `tqdm-4.70.2-py3-none-any.whl` | 80,326 | `5420da0446299e28e4ffacbf567e78f76c304202c830ce2d8333284137ec592e` |
| `tzdata-2026.6-py2.py3-none-any.whl` | 348,210 | `0a10eec6e13ef16b627fabed9a5f2ba61a62b1c67f327305f4e7e412a70b4aec` |

Not fetched and not read, for task 9: the wheels for Linux with x86-64 and
CPython 3.13. The six wheels for any platform are the same files as above.

| Wheel | Bytes |
|---|---|
| `pandas-3.1.2-cp313-cp313-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl` | 11,989,029 |
| `pandas-3.1.2-cp313-cp313-musllinux_1_2_x86_64.whl` | 13,048,896 |
| `pyarrow-27.0.0-cp313-cp313-manylinux_2_28_x86_64.whl` | 62,700,091 |
| `pyarrow-27.0.0-cp313-cp313-musllinux_1_2_x86_64.whl` | 66,473,801 |

## The commands

`T` is the folder of the scanner,
`/private/tmp/claude-501/s/962677659975/scratchpad/scanner_trial`. `L` is the
folder of this read, `license_read_step3` next to it. `clean_uv.sh` and
`run_py.sh` are small scripts of this read. The first starts `uv` through
`env -i` with its cache in `L`. The second starts the Python of the scanner
through `env -i` with `-I -B`.

The scanner, from its 78 kept wheels, with no download. The old path in six
files of `T/scripts` was changed first. The 78 versions are those of the table
in `scancode_trial.md`:

```sh
clean_uv.sh venv --no-config --python /opt/homebrew/bin/python3.13 env
clean_uv.sh pip install --no-config --python $T/env/bin/python --no-index \
  --find-links $T/wheels --only-binary :all: --require-hashes --offline \
  -r lists/requirements.txt
```

The new packages, on a copy of the four project files in `L/lock`, with
`"nltk"`, `"pandas"` and `"pyarrow"` added to the copy of
`evaluation/pyproject.toml`:

```sh
cd $L/lock/evaluation && clean_uv.sh lock
diff $L/lock_before/evaluation/uv.lock uv.lock
```

Package data, wheels, hashes, unpacking, archives:

```sh
run_py.sh $L/scripts/package_data_and_wheels.py $L
run_py.sh $L/scripts/open_archives.py $L
```

Each scan, with the options that `scancode_trial.md` gives, among them
`--no-check-version`:

```sh
$T/scripts/scan.sh <name> 1800 $L/unpacked/<name>
$T/scripts/scan.sh step3_archives 1800 $L/archives
run_py.sh $L/scripts/findings.py $L/results/<name>.json
```

Every scan ran inside `sandbox-exec` with the profile `no_network.sb`. Before
the first scan, a test under the same profile tried an outside address, an
address of this computer, and a write outside `T`. All three were refused
with "Operation not permitted".

The compiled files:

```sh
/usr/bin/file -b <file>; /usr/bin/otool -L <file>
/usr/bin/strings -a <file>; /usr/bin/nm <file> | /usr/bin/c++filt
```

The version marks of `pyarrow` come mostly from paths of the build that stayed
in the files, such as `vcpkg/buildtrees/curl/src/url-8_23_0-...`.

## The open points of the earlier note, its part 5

1. What else the wheels of `pyarrow` hold: answered above, as far as symbols
   show. All the names guessed there were found, but for the Boost libraries
   (a few copied lines of Boost are there); the C++ runtime is the one of
   macOS. RapidJSON, which the license file calls statically linked, showed no
   trace in the compiled files.
2. OpenSSL: version 3.6.5.
3. Which "copy" rows reach the installed files: answered for the readable
   files. For compiled code, only where a name is left.
4. `joblib`: loky 3.6.0, parts of Python 3.14.7, one function of NumPy.
   cloudpickle is not copied. No license file lies in `externals/`.
5. Documentation in the wheel of `nltk`: 59 `.doctest` files, and it is not
   clear which terms hold.
6. The terms of the math code of musl, of its password code, the PATENTS file
   of Go and the CNRI text for `regex`: still not read. No wheel here has them.
7. The link from the PyPI files to a git tag: still by version number only.
   `pandas` names a commit in `_version_meson.py`: `c00460c6f860`.
8. fast_float: the three license files are in the wheel of `pandas`.
9. `numpy` and `python-dateutil`: not part of this read either.

## What was not done or not verified

- The license files of the libraries that `pyarrow` holds without a name were
  not fetched: the brief allowed only wheels and package data. To say which
  licenses they have, a further read of about 25 license files is needed.
- To rate the licenses, this read opened three public lists in memory: the
  SPDX list, and two lists of the Blue Oak Council. No file was kept. These
  are not wheels or package data. The license page of the FSF was not opened;
  the marks of the FSF are those in the SPDX data.
- The text of CC-BY-NC-ND-3.0 for the United States was not read, only the
  general text of version 3.0 in the scanner's data. The page of eGenix that
  `nltk` links to was not opened.
- That tables and `nltk.metrics.agreement` touch no `.doctest` file is from
  reading the import lines. Nothing was run.
- The import lines show that `import nltk.metrics.agreement` runs
  `nltk/__init__.py`, and with it `lazyimport.py`, `decorators.py` and
  `misc/chomsky.py`.
- **A correction of 2026-12-27.** The first form of this note said that the
  words `rapidjson` and `jsonchecker` had no hit in the text or in any file
  name. That was wrong. Only the output of `strings` and `nm` had been searched
  for these names. The readable files and the file names had not. The main
  agent found the two files. The same gap was there for the other names of
  libraries. So the search ran again over the readable files and the file names
  of `pyarrow` and `pandas`, for 34 names, from mimalloc and curl to musl and
  CMake. It gave three parts that the note had missed: the lines from Boost, the
  port from LLVM and one class from glog. For names with many hits, only lines that also have a word such as "from", "based on"
  or "copyright" were read; those are the three.
- **A second correction of 2026-12-27.** The first form of this note said that
  the hits of the search by words were plain sentences, "under (c) or in the
  tables". That was not true. The hits had been looked at as a list, and not
  each was set against the note. The reviewer found seven hits in `nltk` that
  were in neither place, Moses and Snowball among them, and VADER with other
  words. The read of all
  hits, and the further searches, found more of the same kind in `nltk`,
  `pandas`, `pyarrow`, `joblib`, `cloudpickle` and `defusedxml`.
- The terms of the sources under (c) were not read at the sources. What the
  note says about five of them is from memory and marked "unverified".
- How much code each part under (c) took over was not checked. Some may be an
  idea or a link only.
- The search by words cannot find a source that is named in other words. The
  third search and the links each found sources that the one before had missed,
  so more may be there.
- The wheels for Linux were not read.

Assumptions: the version that `uv` resolved today is the one that the build
pins. The checks run on Python 3.13. A part that only lies in test data or in
an example counts as a part of the package.

## Sources

All accessed on 2026-12-27.

- Package data: `https://pypi.org/pypi/<name>/<version>/json` for the eight
  packages and versions above.
- Wheels: the addresses in the lock file, on `https://files.pythonhosted.org`.
- Ratings of the OSI and the FSF:
  <https://raw.githubusercontent.com/spdx/license-list-data/main/json/licenses.json>.
- Ratings of the Blue Oak Council: <https://blueoakcouncil.org/list.json> and
  <https://blueoakcouncil.org/copyleft.json>.
- License texts of eGenix 1.1.0 and CC-BY-NC-ND-3.0: the data of ScanCode
  Toolkit 33.0.0, read with no network.
- Package data of `pycm` and `art`: <https://pypi.org/pypi/pycm/json> and
  <https://pypi.org/pypi/art/json>.
- Links that files of the wheels name were not opened.

## Not read: pycm and art

`pycm` was named as another possible source of Cohen's kappa, in the place of
`nltk`. **No wheel of the two was opened or fetched, and nothing was
installed.** These are facts of the package data only.

| | pycm | art |
|---|---|---|
| Latest version | 4.6 | 6.5 |
| Uploaded | 2026-03-09 | 2025-04-12 |
| `license` | MIT | MIT |
| `license_expression` | empty | empty |
| License classifier | OSI Approved :: MIT License | OSI Approved :: MIT License |
| `requires_dist` | `art>=1.8`, `numpy>=1.9.0` | nothing for use; four tools under the extra `dev` |
| Wheel, for any platform | `pycm-4.6-py3-none-any.whl` | `art-6.5-py3-none-any.whl` |
| Bytes | 74,340 | 610,382 |

`art` turns text into pictures made of letters. Its description counts 677
fonts. It does not say where a font or a picture comes from, and names no terms
for them. Under the heading "References" (lines 835-868) it lists 32 links with
no explanation, among them FIGlet, patorjk.com, `ascii-art.de`, Wikipedia and
several sites for "Instagram fonts". So the fonts and pictures may come from
others (mine), and a read of its wheel would have to look for this. The links
were not opened.
