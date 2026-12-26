# Licenses named by the license files of pyarrow, pandas and nltk

Accessed 2026-12-26 (US Eastern).

How to read the marks:

- "Read" means that I read it in the text itself.
- "Mine" means that it is my own conclusion.
- All license statements in the tables are read, unless a cell says "mine".
  All SPDX ids and all "In list / OUT" marks are mine.
- **in** = in the project's list. **OUT** = outside the list. This says nothing
  about whether the license is harmless.

## Important before the tables (mine)

1. The tables hold what the files **name**. They do not prove what the wheels
   **hold**. No wheel was opened. See part 5.
2. The `README.md` of nltk is one of its license files on PyPI. It puts the
   documentation under a non-commercial, no-derivatives license.
3. No pandas file says which parts are in the wheels.

## PyPI fields

| Package | Version read | `license` | `license_expression` | `license_files` |
|---|---|---|---|---|
| pyarrow | 27.0.0 | empty | Apache-2.0 | LICENSE.txt, NOTICE.txt |
| pandas | 3.1.2 | empty | BSD-3-Clause | LICENSE, 15 files in LICENSES/, 3 files in subprojects/fast_float-8.2.10/ (APACHE, BOOST, MIT) |
| nltk | 3.10.4 | Apache License, Version 2.0 | empty | LICENSE.txt, AUTHORS.md, README.md |
| joblib | 1.6.0 | empty | BSD-3-Clause | LICENSE.txt |
| regex | 2026.12.25 | empty | Apache-2.0 AND CNRI-Python | LICENSE.txt |
| tqdm | 4.70.2 | MPL-2.0 AND MIT | empty | LICENCE |
| click | 8.5.1 | empty | BSD-3-Clause | LICENSE.txt |
| defusedxml | 0.7.1 | PSFL | empty | empty |
| cloudpickle | 3.1.3 | empty | BSD-3-Clause | LICENSE |

The versions of the last six are the latest on PyPI on the day of access. The
project may install other versions.

## Which tags were read

- pyarrow: tag `apache-arrow-27.0.0` (commit 90e35eb, the same as
  `27.0.0-rc0`). Matched by version number only (mine). PyPI gave no provenance
  record for the source package (HTTP 404), so the link from the PyPI files to
  this commit is not proven.
- pandas: tag `v3.1.2`. Matched by version number (mine).

## 1. pyarrow

`LICENSE.txt` has 2222 lines. `NOTICE.txt` has 81 lines. I read all of both.

"Use" column: **wheels-static** = the file says that the library is statically
linked in certain binary distributions, like the Python wheels.
**wheels-shared** = the same, as a shared library that is redistributed.
**binaries** = the file says certain binary distributions and does not name
the wheels. **copy** = code or files copied or adapted into the source.

### From LICENSE.txt

| # | Part | License as stated (SPDX) | Use | List |
|---|---|---|---|---|
| 1 | Apache Arrow itself | Apache-2.0 | the work | in |
| 2 | Chromium code in src/arrow/util | Apache-2.0 or BSD-3-Clause | copy | in |
| 3 | FrameOfReference | Apache-2.0 | copy | in |
| 4 | TensorFlow | Apache-2.0 | copy | in |
| 5 | NumPy code | BSD-3-Clause | copy | in |
| 6 | Boost project code | Boost Software License 1.0 (BSL-1.0) | copy | **OUT** |
| 7 | FlatBuffers | Apache-2.0 | copy | in |
| 8 | tslib | Apache-2.0 | copy | in |
| 9 | jemalloc | BSD-2-Clause | copy (the file says it includes code) | in |
| 10 | Go project code | BSD 3-clause plus a separate PATENTS clause (BSD-3-Clause; the PATENTS file was not read) | copy | in |
| 11 | hs2client | Apache-2.0 | copy | in |
| 12 | r/configure script | MIT | copy | in |
| 13 | Ray logging code | Apache-2.0 | copy | in |
| 14 | Howard Hinnant date library | MIT | copy | in |
| 15 | Hoehrmann UTF-8 decoder | MIT | copy | in |
| 16 | xxHash | BSD-2-Clause | copy | in |
| 17 | double-conversion | BSD-3-Clause | copy | in |
| 18 | conda-forge recipes | BSD-3-Clause | copy | in |
| 19 | utfcpp | Text of BSL-1.0, the file gives no name (mine) | copy | **OUT** |
| 20 | Kudu (CompilerInfo.cmake) | Apache-2.0 | copy | in |
| 21 | Impala | Apache-2.0 | copy | in |
| 22 | Aurora release scripts | Apache-2.0 | copy | in |
| 23 | Snappy cmake files | BSD 3-clause | copy | in |
| 24 | manylinux scripts | MIT | copy | in |
| 25 | cymove | MIT | copy | in |
| 26 | Ursabot (dev/archery) | BSD-2-Clause | copy | in |
| 27 | mingw-w64 polyfill | Zope Public License 2.1 (ZPL-2.1), named only | copy | **OUT** |
| 28 | Asylo | Apache-2.0 | copy | in |
| 29 | protobuf code | BSD-3-Clause text | copy | in |
| 30 | LLVM | Apache-2.0 WITH LLVM-exception. The text also says that LLVM holds third-party software under other terms, and does not name it | binaries (static), and copy | in (as a part inside installed files) |
| 31 | gRPC | Apache-2.0 | wheels-static | in |
| 32 | Apache Thrift | Apache-2.0 | wheels-static | in |
| 33 | Apache ORC | Apache-2.0 | wheels-static | in |
| 34 | zstd | BSD (3-clause text) | wheels-static | in |
| 35 | lz4 | BSD-2-Clause text | wheels-static | in |
| 36 | Brotli | MIT text | wheels-static | in |
| 37 | RapidJSON | MIT | wheels-static | in |
| 38 | msinttypes (inside RapidJSON) | BSD-3-Clause | wheels-static (under RapidJSON) | in |
| 39 | RapidJSON `bin/jsonchecker/` | JSON license, named only | the file says it can be left out; it does not say if it is | **OUT** |
| 40 | snappy | BSD-3-Clause text | wheels-static | in |
| 41 | snappy test data: fireworks.jpeg | CC-BY-3.0 | test data | **OUT** |
| 42 | snappy test data: kppkn.gtb | MIT | test data | in |
| 43 | snappy test data: paper-100k.pdf | CC-BY, no version | test data | **OUT** (4.0 not confirmed, mine) |
| 44 | snappy test data: 4 Project Gutenberg texts | public domain | test data | **OUT** (not in the list, mine) |
| 45 | gflags | BSD-3-Clause text | wheels-static | in |
| 46 | glog | BSD-3-Clause text | wheels-static | in |
| 47 | gettimeofday inside glog | BSD-3-Clause text (Jouni Malinen) | wheels-static (under glog) | in |
| 48 | re2 | BSD-3-Clause text | wheels-static | in |
| 49 | c-ares | An older M.I.T. permission notice. Not the MIT license text. No sure SPDX id (mine) | wheels-static | **OUT** (mine, see part 5) |
| 50 | zlib | zlib license (Zlib) | wheels-shared | in |
| 51 | OpenSSL before version 3 | OpenSSL License and original SSLeay license (OpenSSL) | wheels-shared | **OUT** |
| 52 | rtools-backports | BSD 3-clause | copy | in |
| 53 | pandas code | BSD-3-Clause | copy | in |
| 54 | DyND | BSD-2-Clause | copy | in |
| 55 | Ibis | Apache-2.0 | copy | in |
| 56 | Homebrew formula | BSD-2-Clause | copy | in |
| 57 | base64.cpp | Zlib | copy | in |
| 58 | Folly | Apache-2.0 | copy | in |
| 59 | musl strptime.c | MIT | copy | in |
| 60 | BuildUtils.cmake (Cristian Adam) | MIT | copy | in |
| 61 | portable-snippets | CC0-1.0; each source file may say otherwise | copy | in |
| 62 | µnit (test code in portable-snippets) | MIT | copy | in |
| 63 | fast_float | Apache-2.0 | copy | in |
| 64 | numpydoc docscrape.py | BSD 2-clause | copy | in |
| 65 | packaging version.py | Apache-2.0 and BSD-2-Clause | copy | in |
| 66 | pcg | Apache-2.0 OR MIT | copy | in |
| 67 | dplyr code (R) | MIT | copy | in |
| 68 | CPython code in io_util.cc | PSF License version 2 (PSF-2.0) | copy | in |
| 69 | opentelemetry-cpp | Apache-2.0 | binaries (static) | in |
| 70 | UCX | BSD-3-Clause text | binaries (shared) | in |
| 71 | arrow-r-nightly | Apache-2.0 | copy | in |
| 72 | rsync-docker | MIT | copy | in |
| 73 | rsync-deployments | MIT | copy | in |
| 74 | Netty code (Java) | Apache-2.0 | copy | in |
| 75 | dist-rust | MIT | copy | in |
| 76 | SafeInt | MIT | copy | in |

### Named only by NOTICE.txt, or named there with another license

`NOTICE.txt` also names Apache Arrow, DyND, Ibis, Kudu and ORC, which are
rows above.

| # | Part | License as stated (SPDX) | Use | List |
|---|---|---|---|---|
| 77 | SFrame | BSD 3-clause | copy (the file says it includes software) | in |
| 78 | Feather | Apache 2.0 | copy | in |
| 79 | LLVM (second statement) | University of Illinois Open Source (NCSA). This differs from row 30 | copy | **OUT** |
| 80 | mman-win32 | MIT | copy | in |
| 81 | LevelDB | a BSD-style license, text not given | copy | in (mine) |
| 82 | CMake (first entry, with Continuum Analytics) | no license stated, only that all rights are reserved | copy | **OUT** (no license in this entry) |
| 83 | multibuild | BSD 2-clause | copy | in |
| 84 | Dremio | Apache 2.0 | copy | in |
| 85 | Google Guava | Apache 2.0 | copy | in |
| 86 | CMake (second entry) | BSD 3-Clause | copy | in |
| 87 | Web site files made by Jekyll | no license stated | web site | **OUT** (no license stated) |

**pyarrow rows: 87. In the list: 75. Outside: 12.**

## 2. pandas

`LICENSE` has 31 lines. I read it and the 15 files of `LICENSES/` that PyPI
lists, all in full. I also read the 3 fast_float files, from the fast_float
repository at `v8.2.10`, because the pandas repository does not hold that
folder (HTTP 404).

No file says whether a part is in the wheels or is only copied source.

| # | Part (file) | License (SPDX) | List |
|---|---|---|---|
| 1 | pandas (LICENSE) | BSD-3-Clause | in |
| 2 | Bottleneck | BSD-2-Clause | in |
| 3 | dateutil | Apache-2.0 for newer work; BSD-3-Clause for all code | in |
| 4 | haven (HAVEN_LICENSE) | MIT | in |
| 5 | haven (HAVEN_MIT, an unfilled template) | MIT | in |
| 6 | klib | MIT | in |
| 7 | musl as a whole | MIT | in |
| 8 | TRE regex, named in the musl file | 2-clause BSD | in |
| 9 | musl math library, named in the musl file | not named; the file calls the terms very permissive | **OUT** (not identified) |
| 10 | musl ARM memcpy | 2-clause BSD | in |
| 11 | musl AArch64 memcpy and memset | no separate license; taken as under the musl MIT (mine) | in |
| 12 | musl DES crypt | a BSD license, clause count not stated | in |
| 13 | musl blowfish crypt | public domain, with a fallback permissive license that is not named | **OUT** (not identified) |
| 14 | musl smoothsort | MIT-style | in |
| 15 | musl x86_64, mips, mips64, powerpc, microblaze ports | MIT | in |
| 16 | musl public headers and crt files | MIT, with leave to drop the notice | in |
| 17 | NumPy | BSD-3-Clause | in |
| 18 | packaging (the file holds both texts and does not say if one may choose) | Apache-2.0, BSD-2-Clause | in |
| 19 | Python, PSF license (PSF_LICENSE) | PSF-2.0 | in |
| 20 | Python 2.0, BeOpen agreement (same file) | BeOpen Python license | **OUT** |
| 21 | Python 1.6.1, CNRI agreement (same file) | CNRI license for 1.6.1. In SPDX this looks like CNRI-Python-GPL-Compatible, not CNRI-Python (mine) | **OUT** (mine, see part 5) |
| 22 | Python 0.9.0 to 1.2, CWI agreement (same file) | CWI permission notice | **OUT** |
| 23 | Code in the Python documentation (same file) | 0BSD | in |
| 24 | pyperclip | BSD-3-Clause (the holder name is an unfilled placeholder) | in |
| 25 | pyupgrade | MIT | in |
| 26 | sas7bdat | MIT | in |
| 27 | StatsBase.jl | MIT | in |
| 28 | UltraJSON | BSD-3-Clause | in |
| 29 | MODP_ASCII, in the UltraJSON file | BSD-3-Clause | in |
| 30 | TCL number decoder, in the UltraJSON file | TCL license (SPDX TCL) | **OUT** |
| 31 | xsimd | BSD-3-Clause | in |
| 32 | fast_float, LICENSE-APACHE | Apache-2.0 | in |
| 33 | fast_float, LICENSE-BOOST | BSL-1.0 | **OUT** |
| 34 | fast_float, LICENSE-MIT | MIT | in |

About rows 32 to 34: the three files do not say that one may choose. I believe that
fast_float offers any one of the three (mine, unverified: its README was not
read). If so, BSL-1.0 can be avoided.

**pandas rows: 34. In the list: 27. Outside: 7.**

## 3. nltk and what it requires

All files in this table were read in full.

| # | Part | License (SPDX) | List |
|---|---|---|---|
| 1 | nltk source code (LICENSE.txt, README.md) | Apache-2.0 | in |
| 2 | nltk documentation (README.md) | Creative Commons Attribution-Noncommercial-No Derivative Works 3.0 United States (CC-BY-NC-ND-3.0-US) | **OUT** |
| 3 | nltk corpora (README.md) | each corpus has its own terms; the README says all allow non-commercial use | **OUT** |
| 4 | joblib | BSD-3-Clause | in |
| 5 | loky, copied inside joblib (read from the loky repository, tag 3.7.0) | BSD-3-Clause | in |
| 6 | regex, additions by its author | Apache-2.0 | in |
| 7 | regex, part derived from the CPython `re` module | CNRI Python 1.6 license (CNRI-Python), named only | in |
| 8 | tqdm, files by Casper da Costa-Luis | MPL-2.0 | in |
| 9 | tqdm, work by other authors | MIT | in |
| 10 | click | BSD-3-Clause | in |
| 11 | defusedxml | PSF-2.0 | in |
| 12 | cloudpickle (required by joblib) | BSD-3-Clause | in |

`AUTHORS.md` names no license. It lists people whose work nltk took over
(Porter stemmer, Snowball Arabic stemmer).

**nltk rows: 12. In the list: 10. Outside: 2.**

## 4. Every license outside the list

"Asks" is in my own words. "Use" = a person who installs and runs the package.
"Pass on" = a person who gives copies to others.

| License | Parts | Do the files say it is in the wheels? | What the text asks |
|---|---|---|---|
| BSL-1.0 | pyarrow 6, 19; pandas 33 | No. Source code. | Use: nothing. Pass on: keep the notices and the license text with copies, except copies that are only compiled code. |
| ZPL-2.1 | pyarrow 27 | No. A fill-in for old mingw-w64 (Windows). | The Arrow file only names it; I read the SPDX text. Use: nothing. Pass on: keep the notice and terms, in documents too for binaries; do not use holder names or trademarks to promote; mark changed files with the date. |
| NCSA | pyarrow 79 (LLVM, per NOTICE) | No. LICENSE.txt gives LLVM as Apache-2.0 with the LLVM exception. | The NOTICE only names it; I read the SPDX text. Use: nothing. Pass on: keep the notice, terms and disclaimers; do not use the names to promote. |
| JSON license | pyarrow 39 | No. The file says this folder can be left out. | The Arrow file only names it; I read the SPDX text. Use: the software may be used only for good and not for evil. Pass on: the same, and keep the notice. |
| CC-BY-3.0 | pyarrow 41 (a test picture) | No. | The Arrow file only names it; I read the SPDX text. Use: nothing for private use. Pass on: give credit and the title, include the license or its link, mark changes, add no further limits. |
| CC-BY, no version | pyarrow 43 (a test document) | No. | Version unknown, so the exact terms are unknown. CC-BY licenses ask for credit when copies are passed on (mine). |
| Public domain statements | pyarrow 44; pandas 13 (with an unnamed fallback) | No. | No condition is stated. |
| OpenSSL and SSLeay | pyarrow 51 | **Yes**, as a shared library, for versions before 3 only. The file does not say which version today's wheels hold. | Use: nothing beyond the terms for copies. Pass on: keep notices; reproduce them in documents; advertising that mentions its features must name the OpenSSL Project and Eric Young; do not use the OpenSSL name for your product. |
| Old M.I.T. permission notice | pyarrow 49 (c-ares) | **Yes**, statically linked. | Use: nothing. Pass on: keep the copyright and permission notice in copies and in documents; do not use the M.I.T. name in advertising. |
| BeOpen Python license | pandas 20 | No. | Use: the text says that using it means agreeing. Pass on: keep the license; California law applies; no use of BeOpen trademarks. |
| CNRI agreement for Python 1.6.1 | pandas 21 | No. | Use: the text says that using it means agreeing. Pass on: keep the agreement and notice; summarise your changes; Virginia or US federal law applies. |
| CWI permission notice | pandas 22 | No. | Use: nothing. Pass on: keep the notices in copies and documents; do not use the CWI name in advertising. |
| TCL license | pandas 30 | No. | Use: nothing. Pass on: keep the notices and include the text as it is. It has a special clause for the US government. |
| Unnamed terms of the musl math library | pandas 9 | No. | No terms are given; they are in source files that were not read. |
| CC-BY-NC-ND-3.0-US | nltk documentation | The README does not say what is in the wheel. | I did **not** read the license text (no plain text found). From its name (mine): credit, no commercial use, no changed versions passed on. |
| Terms of each nltk corpus | nltk corpora | The README does not say that corpora are in the package. I believe they are downloaded separately (mine, unverified). | Not read. The README says non-commercial use is allowed for all. |
| No license stated | pyarrow 82, 87 | No. | Nothing is granted by these entries (mine). The second CMake entry gives BSD 3-Clause (row 86). |


Also to know: row 10 (Go code) has a separate patent clause. Row 81 (LevelDB)
gives no license text.

## 5. What I could not find or verify

1. **The Arrow files may not name all that the pyarrow wheels hold.** From my
   own knowledge of Arrow builds (unverified, not read in any file here), the
   wheels may also hold, for example: mimalloc, AWS SDK for C++, Azure SDK,
   google-cloud-cpp, curl, bzip2, Abseil, protobuf libraries, utf8proc,
   nlohmann/json, xsimd, Boost libraries, and the C++ runtime on some
   platforms. `LICENSE.txt` names none of these as a linked library. Some have
   licenses of their own that are outside the list (curl and bzip2 do). Only
   the file list and license files of the built wheel, or the build settings of
   the release, can settle this.
2. Whether the wheels hold OpenSSL before version 3 or version 3 or later
   (Apache-2.0).
3. Which of the rows marked "copy" reach the installed files. Many look like
   build scripts, R, Java or test files (mine).
4. **Copies inside joblib.** I was allowed to fetch license files only, not
   folder listings. I tried common paths in `joblib/externals/` at tag 1.6.0
   and found no license file there. So I read loky's license from loky's own
   repository. I do not know which loky version joblib 1.6.0 holds, or whether
   joblib holds other copied code.
5. Whether the nltk wheel holds documentation that falls under the
   non-commercial license. Source files of nltk were not read; they may hold
   code from others under other notices.
6. The musl math terms, the blowfish fallback license, the CNRI 1.6 text for
   regex, and the Go PATENTS file were not read.
7. The link from the pyarrow PyPI files to the git tag is by version number
   only.
8. The fast_float files were read from upstream `v8.2.10`, not from the copy
   inside the pandas build.
9. The other packages that pandas requires (numpy, python-dateutil, and others)
   were not part of this read.

## 6. Sources

All accessed 2026-12-26.

PyPI data pages: `https://pypi.org/pypi/pyarrow/27.0.0/json`,
`https://pypi.org/pypi/pandas/3.1.2/json`,
`https://pypi.org/pypi/nltk/3.10.4/json`, and
`https://pypi.org/pypi/<name>/json` for joblib, regex, tqdm, click,
defusedxml, cloudpickle. Also
`https://pypi.org/integrity/pyarrow/27.0.0/pyarrow-27.0.0.tar.gz/provenance`
(404).

Tags were listed with `git ls-remote --tags` on the repositories below.

Under `https://raw.githubusercontent.com/`:

- `apache/arrow/apache-arrow-27.0.0/` LICENSE.txt, NOTICE.txt
- `pandas-dev/pandas/v3.1.2/` LICENSE and LICENSES/ (BOTTLENECK_LICENCE,
  DATEUTIL_LICENSE, HAVEN_LICENSE, HAVEN_MIT, KLIB_LICENSE, MUSL_LICENSE,
  NUMPY_LICENSE, PACKAGING_LICENSE, PSF_LICENSE, PYPERCLIP_LICENSE,
  PYUPGRADE_LICENSE, SAS7BDAT_LICENSE, STATSBASE_JL_LICENSE,
  ULTRAJSON_LICENSE, XSIMD_LICENSE)
- `fastfloat/fast_float/v8.2.10/` LICENSE-APACHE, LICENSE-BOOST, LICENSE-MIT
- `nltk/nltk/v3.10.4/` LICENSE.txt, README.md, AUTHORS.md
- `joblib/joblib/1.6.0/LICENSE.txt`
- `joblib/loky/3.7.0/LICENSE.txt`
- `mrabarnett/mrab-regex/2026.12.25/LICENSE.txt`
- `tqdm/tqdm/v4.70.2/LICENCE`
- `pallets/click/8.5.1/LICENSE.txt`
- `tiran/defusedxml/v0.7.1/LICENSE`
- `cloudpipe/cloudpickle/v3.1.3/LICENSE`
- `spdx/license-list-data/main/text/` ZPL-2.1.txt, NCSA.txt, JSON.txt,
  CC-BY-3.0.txt

## What the main agent checked

On 2026-12-26 the main agent checked this note against the texts that the
reader had fetched. It did not read the texts in full a second time.

- `LICENSE.txt` of Arrow has 2222 lines and `NOTICE.txt` has 81.
- The words on the wheels are in `LICENSE.txt` as the note says. It says of
  gRPC, Thrift, ORC, zstd, lz4, Brotli, RapidJSON, snappy, gflags, glog, re2
  and c-ares that each is statically linked in certain binary distributions,
  like the Python wheels, and of zlib and OpenSSL that each is passed on as a
  shared library in such distributions.
- The text for OpenSSL is the one for versions before 3. The file does not
  say which version a wheel of today holds.
- The text for c-ares is a permission notice of 1998 with the name of M.I.T.
  It is not the text of the MIT license.
- The file `LICENSES/ULTRAJSON_LICENSE` of pandas holds the license of Tcl for
  a decoder of numbers.
- The file `LICENSES/PSF_LICENSE` of pandas holds the four agreements of
  Python one after the other, and the license for code in its documentation.
- `README.md` of nltk says that the source code is under Apache-2.0, the
  documentation under a non-commercial license of Creative Commons, and each
  corpus under terms of its own.

What this note does not settle, and a later read must: which of the named
parts a wheel really holds. No wheel was opened and no list of the files of
a wheel was read. The three packages are for step 3 of task 5 at the
earliest. The owner decides on them before that step.

The reader worked from a brief of the main agent. The reader ran on the
model Sonnet.
