# What the wheels of five packages bundle, and under which licenses

Access date for every link: 2026-12-26. This note states what texts say. It gives no legal advice and no recommendation.

## How to read this note

Each statement has one of these marks.

- **[local]** I read the installed file on this computer.
- **[tag]** A file of the project at the version tag.
- **[commit]** A file of the project at the exact commit that PyPI records as the builder of the wheel.
- **[main]** A file on the main branch today. It may differ from the release.
- **[page]** A page of the maker or of a standards body (PyPI, GNU, Unicode, OSI, SPDX, GitHub issues).
- **[report]** One person's or one project's report.
- **[search]** Seen only in a search result.
- **[inference]** My own conclusion.

Limit of the web reading: the fetch tool does not give me the raw page. A small model reads the page and returns an answer. Long pages are cut at 100,000 characters. So [tag], [commit], [main] and [page] mean "read through that tool", not "I saw every line". Check exact wording at the link before you quote it.

No wheel was downloaded. So no file list of a Linux wheel is first hand.

"The list" means the licenses that `AGENTS.md` accepts.

## Summary table

| Package and platform | Bundled parts whose license is outside the list | How sure |
|---|---|---|
| numpy 2.5.5, Linux x86_64 | Parts of `libgfortran`, built into the OpenBLAS file: GPL-3.0-or-later WITH GCC-exception-3.1. (LAPACK is BSD-3-Clause-Open-MPI, a BSD variant with its own id.) `libquadmath` (LGPL) is **not** bundled. | Build recipe and notes. Wheel not opened. |
| numpy 2.5.5, macOS arm64, `macosx_14_0` wheel (the one installed here) | None. No OpenBLAS, no `libgfortran`; it uses Apple's Accelerate. Its license file still names them. | Read from the installed files. |
| numpy 2.5.5, macOS arm64, `macosx_11_0` wheel (for macOS before 14) | Same as Linux. | Build recipe. |
| pyarrow 27.0.0, Linux and macOS | Statically linked: bzip2 (`bzip2-1.0.6`), curl (`curl` license), Boost headers (`BSL-1.0`), Unicode data notice inside utf8proc. | Build scripts and vcpkg port files. Wheel not opened. List may be incomplete. |
| pandas 3.1.2, both | No shared libraries found in the recipe. Copied source code: ujson's number decoder under the TCL license (`BSD-3-Clause AND TCL`). `BSL` text for fast_float, which also offers MIT or Apache-2.0 (a choice). | Project file at tag. |
| nltk 3.10.4 | None. Pure Python. (Its documentation is CC BY-NC-ND; see below.) | PyPI file list, README at tag. |
| scipy 1.18.1, Linux x86_64 (record only) | `libgfortran` (GPL with GCC exception), `libquadmath` (LGPL-2.1-or-later), both as separate shared files. Vendored source: BSL-1.0, Qhull. | Project files at commit and tag. |
| scipy 1.18.1, macOS arm64 (record only) | `libgfortran`, `libgcc` (GPL with GCC exception), `libquadmath` (LGPL), "depending on the build". Vendored: BSL-1.0, Qhull. | Project file at commit. Which wheel has which is not verified. |

## numpy 2.5.5

### A. Declared license

[page] `License-Expression`: `BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0`. No license classifier. No `requires_dist`. Source: https://pypi.org/pypi/numpy/2.5.5/json (wheels uploaded 2026-11-15).

[inference] The expression does not name the bundled OpenBLAS, LAPACK or GCC code. Those are only in the license text inside the wheel.

### B. What the wheel bundles

**Where the files are.** The brief names `tools/wheels/LICENSE_*.txt` of the numpy repository. They are not there at `v2.5.5` [tag; the folder holds only `cibw_before_build.sh`, `cibw_test_command.sh`, `repair_windows.sh`]. They are in a second repository, `numpy/numpy-release`. PyPI's provenance record says the Linux wheel was built from commit `ef53c697b0dc7898c38b077844ed30ee69dedf5c` on branch `maintenance/2.5.x` [page: https://pypi.org/integrity/numpy/2.5.5/numpy-2.5.5-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl/provenance]. I checked the record of the Linux wheel only, and assume the macOS wheels came from the same commit [inference].

**How the license file is put together** [commit: https://raw.githubusercontent.com/numpy/numpy-release/ef53c697b0dc7898c38b077844ed30ee69dedf5c/tools/wheels/cibw_before_build.sh]. The build appends `LICENSE_linux.txt` or `LICENSE_osx.txt` to the end of numpy's own `LICENSE.txt`, by operating system. At this commit it does so for every macOS build, also the Accelerate build. On the main branch today, the step is skipped for Accelerate builds [main: https://raw.githubusercontent.com/numpy/numpy-release/main/tools/wheels/cibw_before_build.sh].

**Named parts** [commit: `.../ef53c697.../tools/wheels/LICENSE_linux.txt` and `LICENSE_osx.txt`, same path as above]:

| Part | Files named | License | How |
|---|---|---|---|
| OpenBLAS | `numpy.libs/` or `numpy/.dylibs/` `libscipy_openblas*.so` | BSD-3-Clause | dynamically linked |
| LAPACK | same file | BSD-3-Clause-Open-MPI | inside OpenBLAS |
| GCC runtime library `libgfortran` | same file | GPL-3.0-or-later WITH GCC-exception-3.1 | statically linked |

`libquadmath` is not named in either file.

**What is really in the OpenBLAS file.** numpy 2.5.5 builds with `scipy-openblas64` / `32` `==0.3.34.237.2` [tag: https://raw.githubusercontent.com/numpy/numpy/v2.5.5/requirements/ci_requirements.txt; commit: `requirements/openblas_requirements.txt` in numpy-release].

- [main] Changelog, version 0.3.34.237.1, 2026-10-09: manylinux, musllinux and macOS wheels have no runtime need for `libgfortran`, "and therefore no libquadmath". https://raw.githubusercontent.com/MacPython/openblas-libs/main/CHANGELOG.md
- [page] numpy PR 33100, merged 2026-10-19 into `maintenance/2.5.x`, milestone 2.5.5: moves to 237.2, drops `libquadmath`, links a static `libgfortran.a`. https://github.com/numpy/numpy/pull/33100
- [commit 596ed7c4 of openblas-libs, the one PyPI provenance gives for the 237.2 Linux wheel] `tools/gfortran_compat.sh`: only two "power" routines are taken from `libgfortran.a` (for the 64-bit integer build). A string-join function is rewritten; its source file says no GCC source was consulted and follows BSD-3 code. Nothing is taken from `libquadmath`. https://github.com/MacPython/openblas-libs/tree/596ed7c42625e6a85b03cd1112b019d2e4c4b350/tools
- [report, 2026-12-23] A project says it looked at the numpy 2.5.5 wheels: Linux `numpy.libs` holds OpenBLAS; macOS has `numpy/.dylibs`; no "quadmath" string anywhere. https://github.com/McIndi/adapt/pull/47
- [page] Wheel sizes fell from 2.5.3 to 2.5.5: Linux 16.7 MB to 15.7 MB, `macosx_11_0` 12.0 MB to 10.7 MB. This fits the removal [inference]. https://pypi.org/pypi/numpy/2.5.3/json

**Older reports do not apply to 2.5.5.** [report] A project found `libquadmath` in numpy **2.5.3** wheels (issue dated 2026-09-23): https://github.com/ContextualWisdomLab/fast-mlsirm/issues/2136

**`libgcc_s`.** Not bundled [inference]. `libgcc_s.so.1` is on the allowed system list of `manylinux_2_28`, so the repair tool does not copy it in; `libgfortran` is not on that list [main: https://raw.githubusercontent.com/pypa/auditwheel/main/src/auditwheel/policy/manylinux-policy.json]. Small pieces of GCC's own runtime are built into binaries that GCC compiles; this is true of GCC builds in general and is what the exception is for [inference].

### C. Required packages

None [page: `requires_dist` is null].

### D1. Does Inspect require numpy without a condition?

Yes [page: https://pypi.org/pypi/inspect-ai/0.3.298/json]. The `requires_dist` entry is exactly `numpy`, with no version rule and no marker. Inspect's `license` field is "MIT License".

### D2. macOS arm64

There are two arm64 wheels for CPython 3.13 [page]: `macosx_11_0_arm64` (10.7 MB) and `macosx_14_0_arm64` (5.5 MB).

The installed one is `macosx_14_0_arm64` [local: `numpy-2.5.5.dist-info/WHEEL`]. In it:

- [local] `RECORD` lists no `.dylibs` folder and no `.dylib` file. The `.so` files are numpy's own modules.
- [local] `numpy/__config__.py` says BLAS and LAPACK are `accelerate`, found by "system".
- [local] `numpy-2.5.5.dist-info/licenses/LICENSE.txt` still has the "also bundles" part with `numpy/.dylibs/libscipy_openblas*.so`, OpenBLAS, LAPACK and `libgfortran`.
- [commit] This fits the build script of that commit, which adds the text to every macOS build. The workflow builds two macOS arm64 variants, `openblas` and `accelerate`; the second sets `INSTALL_OPENBLAS=false` and `MACOSX_DEPLOYMENT_TARGET=14.0`. https://raw.githubusercontent.com/numpy/numpy-release/ef53c697b0dc7898c38b077844ed30ee69dedf5c/.github/workflows/wheels.yml

So in the installed wheel, the text describes parts that are not there [inference from the above].

A Mac with a system older than 14 would get the `11_0` wheel, which uses OpenBLAS [inference from the tags].

### D3. Linux x86_64 files

The names in `numpy.libs/` are **not verified first hand**. PyPI's file viewer did not load.

| Library | In the wheel? | License | Basis |
|---|---|---|---|
| OpenBLAS (`libscipy_openblas64_*.so`, with LAPACK) | Yes | BSD-3-Clause, BSD-3-Clause-Open-MPI | [commit], [report] |
| `libgfortran` as its own file | No | - | [commit], [main], [report] |
| `libgfortran` routines inside OpenBLAS | Yes | GPL-3.0-or-later WITH GCC-exception-3.1 | [commit] |
| `libquadmath` | No | (would be LGPL-2.1-or-later) | [page], [commit], [report] |
| `libgcc_s` | No (system library) | - | [inference] |

### D4. The GCC Runtime Library Exception 3.1

Text: https://www.gnu.org/licenses/gcc-exception-3.1.html (version of 2009-03-31, also reproduced in the installed `LICENSE.txt`, which I read [local]). FAQ: https://www.gnu.org/licenses/gcc-exception-3.1-faq.html [page].

What the text says, in plain words:

- It is an extra permission on top of GPL version 3. It covers only files that their copyright holder marks with it.
- You may pass on compiled code that combines such a runtime library with your own separate code, under terms of your choice.
- The condition: all of it was compiled by an "eligible" process. In short, GCC alone or with GPL-compatible tools.
- One sentence from it: "You may then convey such a combination under terms of your choice, consistent with the licensing of the Independent Modules."
- It does not say that other software is free of the GPL in general.

From the FAQ: if you hand out a runtime library **by itself**, you follow the GPL, including giving source.

[local] GPL version 3, section 2, gives unlimited permission to run the unmodified program. Section 9 says you need not accept the license to receive or run a copy.

My reading, not advice [inference]: someone who only installs and runs the wheel is not passing anything on. The duties in these texts attach to passing copies on. Here the GCC code sits inside OpenBLAS, combined with other code, which is the case the exception is written for. I did not verify that the wheel build was "eligible"; that is the builders' matter.

### D5. LGPL-2.1-or-later for someone who only installs and runs

`libquadmath` is not in the numpy 2.5.5 Linux or macOS wheels (see above), so this does not arise for numpy 2.5.5. It does arise for scipy 1.18.1.

Text: https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html [page].

- Section 0: "The act of running a program using the Library is not restricted."
- Section 4: if you **distribute** the library in compiled form, you give the matching source, or equal access to it.
- Section 6: if you **distribute** a program combined with the library, you give notice and the license, allow changes for the customer's own use, and let the user swap the library (a shared library can do this) or provide the source or a written offer.

[inference] For install and run only, the text sets no duty. Duties start when you pass copies on, for example inside an app or an image that you give to others.

### D6. Another way to install without the bundled parts (Linux)

Nothing was tried.

- [page] No other wheel: PyPI offers the manylinux (and musllinux) wheels. I did not list every file, but the build workflow shows only an OpenBLAS variant for Linux [commit].
- [page] Build from source with the system BLAS: `pip install` with `-Csetup-args=-Dblas=blas -Csetup-args=-Dlapack=lapack`, plus `--no-binary numpy` so that pip does not take the wheel (that flag is my addition). https://numpy.org/doc/2.5/building/blas_lapack.html
- [page] With no BLAS found, numpy builds with its own slow fallback code (`allow-noblas` defaults to true).
- Cost [inference]: a C/C++ compiler and Python headers, a few minutes of build time on each fresh runner unless cached, a build that no longer matches the tested wheel, and different speed and possibly last-digit results. With uv or pip the source build also has to be written into the project's settings. A distribution BLAS is linked from the system, not bundled; it has its own license terms. A Fortran reference BLAS from the system would still load the system's `libgfortran` at run time.
- Other channels (system packages, conda-forge) exist but give other versions or other bundles. Not checked.

### D7. What others say, and criticism

- [page] numpy's own description is the `License-Expression` above plus the "This binary distribution of NumPy also bundles" text.
- [page, 2025-09-10, open] A numpy maintainer calls the appending of licenses to `LICENSE.txt` "quite ugly" and proposes separate files. https://github.com/numpy/numpy-release/issues/11
- [page, 2023-11-23, closed] "GPL3 present in the numpy WHL". A maintainer answers that the runtime exception allows the link; the reporter agrees. https://github.com/numpy/numpy/issues/25237
- [page, 2024-07-30] Concern about `libquadmath` (LGPL) when bundling numpy into an exe. A maintainer says LGPL section 6 applies and that numpy meets it by giving license information. Led to cleanup work. https://github.com/numpy/numpy/issues/27080
- [page, 2026-10-22 to 2026-12-15] Many requests for build records and LGPL compliance of these libraries were filed. Maintainers closed one as spam and questioned others. https://github.com/MacPython/openblas-libs/issues/286 , https://github.com/MacPython/openblas-libs/issues/291 , https://github.com/numpy/numpy/issues/33343 (the last one asks about numpy 1.26.4).
- [search] License checkers in downstream projects flag numpy as copyleft because its license text contains the GPL. https://github.com/thorwhalen/ek/issues/49
- SciPy describes its wheels in the `License` field on PyPI with the same kind of bundled list [page].
- I found no numpy mailing list thread [search].

## pyarrow 27.0.0

### A. Declared license

[page] `License-Expression`: `Apache-2.0`. License files `LICENSE.txt`, `NOTICE.txt`. No license classifier. https://pypi.org/pypi/pyarrow/27.0.0/json . Wheels for CPython 3.13: `manylinux_2_28_x86_64` (62.7 MB), `macosx_12_0_arm64` (38.8 MB).

### B. What the wheel bundles

- [tag] All outside libraries come from vcpkg and are linked **statically** into Arrow's own libraries. Linux: `auditwheel repair`. macOS: the script fails if `delocate-listdeps` shows any dependency other than Arrow's own libraries. https://raw.githubusercontent.com/apache/arrow/apache-arrow-27.0.0/ci/scripts/python_wheel_xlinux_build.sh , `python_wheel_macos_build.sh` in the same folder.
- [tag] Switched on: Acero, Dataset, Parquet, ORC, Flight, Substrait, S3, GCS, Azure, HDFS, OpenTelemetry, mimalloc, jemalloc (off on Linux ARM), and compression with brotli, bz2, lz4, snappy, zlib, zstd. Gandiva is off.
- [tag] Ports in `ci/vcpkg/vcpkg.json`: brotli, bzip2, curl, gflags, glog, lz4, openssl, re2, snappy, uriparser, utf8proc, xsimd, zlib, zstd, abseil, c-ares, grpc, protobuf, sqlite3, rapidjson, simdjson, google-cloud-cpp, five Azure libraries, orc, thrift, aws-sdk-cpp, opentelemetry-cpp. vcpkg is pinned at `8235a7ae` (2026-11-24, `.env`).

Parts outside MIT, Apache-2.0 and BSD:

| Part | License | Outside the list? | Basis |
|---|---|---|---|
| bzip2 | `bzip2-1.0.6` | **Yes** | [main] vcpkg port file, not the pinned commit |
| curl | `curl AND ISC AND BSD-3-Clause` | **Yes** (the `curl` license: keep the notice) | [pinned] port file; text at https://raw.githubusercontent.com/curl/curl/master/COPYING |
| Boost (used by Thrift and built in from headers) | `BSL-1.0` | **Yes** | [pinned] `boost-date-time` port; thrift port lists Boost [main]; Arrow `LICENSE.txt` names Boost code [tag] |
| utf8proc | port says `MIT`; its data tables carry a Unicode data notice (1991-2007) | **Yes, the data notice** | [main] https://raw.githubusercontent.com/JuliaStrings/utf8proc/master/LICENSE.md |
| zlib | Zlib | No | [tag] |
| zstd | `BSD-3-Clause OR GPL-2.0-only` | No (choose BSD) | [main] port file |
| portable-snippets | CC0-1.0 | No | [tag] `LICENSE.txt` |
| Code from CPython | PSF | No | [tag] `LICENSE.txt` |
| `cpu-info.cc` polyfill from mingw-w64 | ZPL 2.1 | Yes, but probably Windows only [inference] | [tag] `LICENSE.txt` |
| sqlite3 | `blessing` (public domain) | Would be; probably not linked, because Flight SQL is not switched on [inference] | [main] port file |

- [tag] `LICENSE.txt` also names test data under CC-BY and public domain, and a JSON license for a RapidJSON tool. These are source files, not wheel content [inference].
- [tag] `LICENSE.txt` has entries for brotli, lz4, snappy, zstd, openssl, grpc, protobuf, re2, jemalloc, thrift. In the part read, it has **no** entry for curl, bzip2, mimalloc, utf8proc, the AWS SDK or libxml2. The last 8,391 characters were not read, so this is not proof of absence. https://raw.githubusercontent.com/apache/arrow/apache-arrow-27.0.0/LICENSE.txt
- Checked and inside the list: grpc Apache-2.0, abseil Apache-2.0, c-ares MIT, mimalloc MIT, libxml2 MIT, azure-storage-common MIT, utf8proc code MIT [port files].

### C. Required packages

None [page and tag: no runtime dependencies].

## pandas 3.1.2

### A. Declared license

[page] `License-Expression`: `BSD-3-Clause`. No license classifier. https://pypi.org/pypi/pandas/3.1.2/json

### B. What the wheel bundles

- [tag] The project's `tool.cibuildwheel` settings shown to me name no repair command or extra library. https://raw.githubusercontent.com/pandas-dev/pandas/v3.1.2/pyproject.toml
- [inference] So the wheels hold pandas' own compiled modules and no extra shared library on Linux and macOS. Not verified against a file list.
- [tag] `LICENSES/` and `license-files` name, with the project's own comments: Bottleneck (BSD-2-Clause), dateutil (Apache-2.0), Haven (MIT), klib (MIT), musl (MIT), NumPy (BSD-3-Clause), packaging (Apache-2.0), PSF (PSF-2.0), pyperclip (BSD-3-Clause), pyupgrade (MIT), sas7bdat (MIT), StatsBase.jl (MIT), **ujson (BSD-3-Clause AND TCL)**, xsimd (BSD-3-Clause), fast_float (Apache-2.0, BSL, MIT).
- [tag] ujson's file holds BSD-3 notices and the Tcl license for a number decoder. **TCL is not in the list.** https://raw.githubusercontent.com/pandas-dev/pandas/v3.1.2/LICENSES/ULTRAJSON_LICENSE
- [tag] musl's file also lists BSD-2 and public-domain pieces.
- [inference] fast_float's three files are a choice of one, so BSL need not be taken.

### C. Required packages

[page] `numpy>=2.0.2` (Python below 3.14), `numpy>=2.3.3` (3.14 and up), `python-dateutil>=2.9.0`, `tzdata` (Windows and Emscripten only).

| Package | Latest seen | Declared license | Brings |
|---|---|---|---|
| numpy | 2.5.5 here | see above | nothing |
| python-dateutil | 4.0.0 (2026-11-01) | BSD-3-Clause | `tzdata` |
| python-dateutil (if an older one is locked) | 2.9.0.post0 | "Dual License" (Apache and BSD classifiers) | `six>=1.5` |
| tzdata | 2026.6 | Apache-2.0 | nothing |
| six | 1.17.0 | MIT | nothing |

Source: `https://pypi.org/pypi/<name>/json` [page]. All are in the list.

## nltk 3.10.4

### A. Declared license

[page] `License`: "Apache License, Version 2.0". No `License-Expression`. Classifier "OSI Approved :: Apache Software License". https://pypi.org/pypi/nltk/3.10.4/json (uploaded 2026-10-21, not yanked).

### B. What the wheel bundles

[page] Pure Python: the only wheel is `nltk-3.10.4-py3-none-any.whl`.

[tag] The README says: source code Apache 2.0; documentation CC Attribution-Noncommercial-No Derivative Works 3.0 US; corpora under their own terms, "available for non-commercial use". https://raw.githubusercontent.com/nltk/nltk/v3.10.4/README.md . `README.md` is listed as a license file of the package. I did not check whether the wheel holds any documentation text. Corpora are a separate download [inference; not checked].

### C. Required packages

| Package | Version rule | Latest seen | Declared license | In the list? |
|---|---|---|---|---|
| click | none | 8.5.1 | BSD-3-Clause | yes |
| defusedxml | none | 0.7.1 | "PSFL" (classifier: Python Software Foundation License) | yes, read as PSF-2.0 [inference] |
| joblib | none | 1.6.0 | BSD-3-Clause | yes |
| regex | `>=2021.8.3` | 2026.12.25 | `Apache-2.0 AND CNRI-Python` | yes |
| tqdm | none | 4.70.2 | "MPL-2.0 AND MIT" | yes (installed, unchanged) |
| cloudpickle (from joblib, `>=3.0`) | | 3.1.3 | BSD-3-Clause | yes |
| colorama (from tqdm on Windows) | | 0.4.6 | BSD classifier | yes |

Source: `https://pypi.org/pypi/<name>/json` [page]. **No required license outside the list was found.**

- joblib says it carries its own copy of loky [page]. I did not check loky's license.
- [main] I did not read click's requirements under a Windows marker; its `requires_dist` is null.
- "Latest seen" is what PyPI shows today. A lock file may pick other versions.

## scipy 1.18.1 (for the record)

### A. Declared license

[page] No `License-Expression`. The `License` field is a long text: SciPy (BSD style) plus bundled parts. Classifier "BSD License". https://pypi.org/pypi/scipy/1.18.1/json (Linux wheel uploaded 2026-08-21).

### B. What the wheel bundles

Built from `scipy/scipy-release` commit `f2dbbd50e96f2e0b78024ef271dd072a4a0636c6` [page: provenance of the Linux wheel].

[commit] https://raw.githubusercontent.com/scipy/scipy-release/f2dbbd50e96f2e0b78024ef271dd072a4a0636c6/tools/wheels/LICENSE_linux.txt and `LICENSE_osx.txt`. The build appends them to `LICENSE.txt` as numpy does.

| Part | Linux files | macOS files | License |
|---|---|---|---|
| OpenBLAS | `scipy.libs/libscipy_openblas*.so` | `scipy/.dylibs/libscipy_openblas*.so` | BSD-3-Clause |
| LAPACK | same | same | BSD-3-Clause-Open-MPI |
| GCC runtime | `libgfortran*.so` | `libgfortran*`, `libgcc*` | GPL-3.0-or-later WITH GCC-exception-3.1 |
| libquadmath | `libquadmath*.so` | `libquadmath*.so` | LGPL-2.1-or-later |

The macOS file says "depending on the build". [tag] scipy 1.18.1 pins `scipy-openblas32==0.3.31.22.0`, older than the change that dropped `libquadmath`.

[tag] Vendored source (`LICENSES_bundled.txt`): most is BSD or MIT; Boost math and ryu are BSL-1.0; Qhull has the Qhull license; xsf includes "Apache-2.0 WITH LLVM-exception" and BSD-3-Clause-LBNL. https://raw.githubusercontent.com/scipy/scipy/v1.18.1/LICENSES_bundled.txt

### C. Required packages

[page] `numpy>=2.0.0,<2.8`.

## E. The Unicode licenses and the parts lists

### E1. What the two licenses allow and ask

Read: https://www.unicode.org/license.txt (Unicode License V3, copyright 1991-2026) [page]; https://spdx.org/licenses/Unicode-3.0.html and https://spdx.org/licenses/Unicode-DFS-2016.html [page].

- **Unicode-3.0.** You may use, copy, change, merge, publish, share and sell the data files or software, free of charge. Condition: the copyright and permission notice goes with all copies, or in the documentation that goes with them. You may not use a holder's name to advertise without written permission. No warranty; no liability.
- **Unicode-DFS-2016.** The same shape: the same broad grant, the same notice condition (with copies or in documentation), the same limit on using names, no warranty. It is written for Unicode's data files and software.
- [inference] Neither text asks you to publish your own source. The duties are about keeping the notice and not using names.

**Open Source Initiative.**

- Unicode-3.0: approved, 2023-11-17 [page: https://opensource.org/license/unicode-license-v3].
- Unicode-DFS-2016: approved 2018-04-30, and marked "Superseded by Unicode License v3" [page: https://opensource.org/license/unicode-inc-license-agreement-data-files-and-software].
- [page] The SPDX list marks both as OSI approved and neither as FSF Free/Libre (blank). https://spdx.org/licenses/

### E2. jiter 0.21.0 and rpds_py 2026.12.2

Declared license of both: `MIT` [page: https://pypi.org/pypi/jiter/0.21.0/json , https://pypi.org/pypi/rpds-py/2026.12.2/json]. jiter declares no required packages; rpds-py none.

Parts lists [local: `*.dist-info/sboms/jiter-python.cyclonedx.json` and `rpds-py.cyclonedx.json`, searched for all `expression` and `name` lines]. Besides MIT, Apache-2.0 and BSD (alone or as a choice):

| Part | Expression | Note |
|---|---|---|
| `unicode-ident` (both) | `(MIT OR Apache-2.0) AND Unicode-3.0` | the Unicode id is not in the list |
| `target-lexicon` (both) | `Apache-2.0 WITH LLVM-exception` | Apache-2.0 plus an added exception; the list does not name this id |
| `r-efi` (jiter) | `MIT OR Apache-2.0 OR LGPL-2.1-or-later` | a choice; no problem |

Nothing else was found.

A limit of these lists [local + inference]: they carry the property `cdx:rustc:sbom:target:all_targets`, so they include crates for every platform (for example `r-efi`, `wasm-bindgen`) and build tools (`autocfg`, `version_check`, `proc-macro2`, `syn`). A listed crate is not proof that its code is in the binary. My guess is that `unicode-ident` and `target-lexicon` are used only while building; I did not verify this.

Also seen in the other installed lists [local]: `pydantic_core` 2.50.5 has many `Unicode-3.0` parts and one `(MIT OR Apache-2.0) AND Unicode-DFS-2016`; `cryptography` and `mssql_python_rs` have `Unicode-3.0` and `LLVM-exception` entries; `platformdirs` names MPL-2.0 (in the list).

### E3. Do numpy, pandas, pyarrow or nltk carry a parts list?

| Package | Answer | Basis |
|---|---|---|
| numpy 2.5.5, `macosx_14_0` | No `sboms` folder | [local] |
| numpy 2.5.5, Linux and `macosx_11_0` | Not known. Repair tools may add one when they copy a library in; I did not verify this. | - |
| pandas 3.1.2 | Not known. PyPI metadata names no such file. | [page] |
| pyarrow 27.0.0 | Not known. No setting for one was seen in `python/pyproject.toml`. | [tag] |
| nltk 3.10.4 | Not known. Unlikely for a pure Python wheel [inference]. | - |

## What the main agent checked

On 2026-12-26 the main agent checked a sample of this note in the installed files of the trial's environment (`where_inspect_lives_trial.md`, in `docs/research/research_notes/知识库第二轮调研/`). It read no web page of this note again.

- `numpy` 2.5.5: the file `WHEEL` names the tag `cp313-cp313-macosx_14_0_arm64`; `RECORD` lists no file with `dylib` in its name; `numpy/__config__.py` names `accelerate` for BLAS and LAPACK; the license file names OpenBLAS, LAPACK and `libgfortran` under "This binary distribution of NumPy also bundles", with the folder `numpy/.dylibs`, which is absent.
- `inspect-ai` 0.3.298: its package data has the line `Requires-Dist: numpy`, with no condition.
- The lists of parts of `jiter` 0.21.0, `rpds_py` 2026.12.2, `cryptography` 50.0.2, `mssql_python_rs` 0.5.0 and `pydantic_core` 2.50.5 each have entries with `Unicode-` and with `LLVM-exception`.
- A search of its own over the 111 packages of that environment, before this note was written: `docs/tasks.md` has what it found, at the start of the plan of task 5.

Everything on the wheels for Linux, on `pyarrow`, `pandas`, `nltk` and `scipy`, and on the texts of the licenses, rests on the note alone. The note says that it read web pages through a tool that sums a page up, and that it opened no wheel.

## What I could not find or verify

1. No file list of any wheel that is not installed here. The Linux content of numpy rests on the build recipe, the changelog and one outside report. To settle it: list `numpy.libs/` and `dist-info/sboms/` on the Linux runner.
2. That the released `scipy-openblas64` 237.2 files are free of `libquadmath`: I read the recipe, not the binary. The function that checks for Fortran runtime links was not shown to me.
3. The commit that built the macOS numpy wheels (only the Linux record was read). The commit hash of the openblas wheel was decoded from a certificate by the fetch tool.
4. pyarrow: the full list of static libraries. Not checked: licenses of aws-c-*, s2n, opentelemetry, nlohmann-json, libevent, crc32c, protobuf, brotli, lz4, snappy, re2, gflags, glog, uriparser, openssl, orc, simdjson, rapidjson and the libraries they pull in, at the pinned vcpkg commit. Arrow's `LICENSE.txt` was not read to the end. Whether sqlite3 or the ZPL file are in the Linux or macOS binaries. Whether the wheel's `LICENSE.txt` equals the one at the tag.
5. pandas: that no shared library is bundled. Most files in `LICENSES/` were not read; their ids come from the project's comments.
6. nltk: whether the wheel holds documentation text under the non-commercial license; loky's license.
7. scipy: which macOS arm64 wheel holds which libraries.
8. No numpy mailing list discussion found. No Arrow issue about missing curl or bzip2 notices found (one search) [search].
9. Whether each build process was "eligible" under the GCC exception.

## Main sources and their dates

| Source | Date |
|---|---|
| PyPI JSON and provenance pages | release dates given above |
| numpy-release commit `ef53c697`, scipy-release commit `f2dbbd50` | date not read; used for the 2026-11-15 and 2026-08-21 wheels |
| openblas-libs CHANGELOG | entries of 2026-10-09 to 2026-10-20 |
| numpy PR 33100 | merged 2026-10-19 |
| apache/arrow files at tag `apache-arrow-27.0.0`; vcpkg `8235a7ae` | vcpkg pin dated 2026-11-24; tag date not read |
| GCC exception 3.1 | 2009-03-31 |
| LGPL 2.1 | February 1999 (from memory, not read) |
| GitHub issues | dates given at each link |
