# What the checks hold on Linux

Step 4 of task 9, part B. Date: 2026-12-30. The plan is in `docs/tasks.md`.

`implementer` did this work with tools: downloads, lists, scans and comparisons. A tool can
only mark a place. What it marked is not judged here. `researcher` reads the marked places
next. All of it is about tools of the checks. The product holds none of it, but for eight
wheels that are also in the image, which part A read.

## Result in short

- 34 wheels for Linux on x86-64, 210,457,960 bytes, were fetched and not installed. The hash
  of each is in its lock file.
- Eight of them are also in the image. Every file of these eight is in the image as the same
  file, but for `RECORD`, to which the install only added lines. They were not read again.
- The other 26 were scanned: 5,619 files, no error, no file cut short. An earlier note read
  each of the 26 as it is for macOS, some of them only by words. So no wheel is new to the project.
- **The files of text are almost the same as on macOS.** Apart from `RECORD` and `WHEEL`, only
  nine of them differ, and none of the nine brings terms outside the list that the copy for macOS
  does not have. One, the list of parts of
  `ruff`, has five parts that the list for macOS does not have, all with MIT, ISC or
  Apache-2.0 as a choice.
- Two wheels bundle a library that the copy for macOS does not have as a file: `numpy` has
  OpenBLAS and `ijson` has `libyajl`. Both have a text of their license in the wheel.
- The two packages of npm have the `integrity` value of the lock file. The one of Rolldown has
  no license file, as on macOS.
- The browser: its MD5 value is the one that Google publishes. It holds 287 files, against 18
  on macOS. 272 of them are 52 files for hyphenation and 220 files with texts in many languages.
- **The license file of the browser has 15 parts that the one for macOS does not have.** Seven
  of them have a key outside the list. Three are whole texts of the LGPL (`gtk`, `Speech
  Dispatcher`, `plasma-wayland-protocols`). One, `hyphenation-patterns`, names 52 files with
  many terms, among them the LGPL, a choice of MPL 1.1, GPL and LGPL, and CC-BY-3.0.
- **`ffmpeg` for Linux is statically linked, and holds parts of the GNU C library.** The copy
  for macOS does not show that. Its folder has no word on it. **For the owner.**
- `pip` 25.0, with which the wheels were fetched, carries 18 packages of others. For eleven of them
  its files name no license. **For the owner.**
- Syft has not read the compiled files. That is part C.

## The programs

| Program | Version | License, and where it is recorded |
|---|---|---|
| uv | 0.13.10 | Apache-2.0 or MIT: the two license files next to the program. `docs/sources.md` names it in the row on the path dependency of uv |
| `packaging`, in the environment of the backend | 26.4 | Apache-2.0 or BSD-2-Clause: its `METADATA` |
| `pip`, from `ensurepip` | 25.0 | MIT: see the next section |
| npm | 10.9.2 | Artistic-2.0: `docs/sources.md` has a row with the owner's answer |
| `curl`, of macOS | 8.7.1 | "curl", by the head of its manual page. The list of `AGENTS.md` does not have it. **For the owner** |
| ScanCode Toolkit (`scancode-toolkit-mini`) | 33.0.0 | Apache-2.0, and CC-BY-4.0 for the data: `docs/sources.md` has a row |
| `jq`, of macOS | 1.7.1 | No file on this computer was found that names one. **For the owner** |
| `unzip`, `tar`, `file`, `shasum`, `openssl`, `strings`, `csplit`, `comm`, `diff`, `join` | as macOS 15.7.8 and the command line tools of Apple have them | part of macOS |

In this note `W` is the folder of the repository, `S` the scratch folder of this part, `T` the
folder of the trial of ScanCode Toolkit, `N` the folder of the session of the night, and `P` the
folder `site-packages` in the unpacked image of part A.

- `S`: `/private/tmp/claude-501/s/676557744641/scratchpad/task9_step4_b`
- `T`: `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`
- `P`: `/private/tmp/claude-501/s/676557744641/scratchpad/task9_step4/volume/amd64-task9-f4e2631/product/backend/.venv/lib/python3.13/site-packages`

A restart of the computer clears `S` and `T`.

## `pip`, read before its first use

`W/backend/.venv/bin/python` points to `/opt/homebrew/opt/python@3.13/bin/python3.13`. That is
Python 3.13.2, which Homebrew installed on 2025-03-09, by the file `INSTALL_RECEIPT.json` in its folder.
The wheel is `ensurepip/_bundled/pip-25.0-py3-none-any.whl` in it, with the SHA-256
`7014abc1d3b7485993957b49ad91a6736c87811228dd1dc4351de5d58385c1af` and 438 files.

- `METADATA` says "License: MIT". `LICENSE.txt` is a text of MIT. It is the only license file.
- `pip/_vendor/vendor.txt` names 18 packages. The folder has each of them, and `setuptools` only
  as `pkg_resources`.
- `distlib` holds six programs for Windows: `t32.exe`, `t64.exe`, `t64-arm.exe`, `w32.exe`,
  `w64.exe` and `w64-arm.exe`. No file names terms for them.
- `certifi` holds `cacert.pem`, a list of certificates. It names no terms.

| Package | Version | A license in its files? |
|---|---|---|
| `CacheControl` | 0.14.1 | Apache-2.0, in the heads of its files |
| `certifi` | 2024.8.30 | none |
| `distlib` | 0.3.9 | No name. It points to a file `LICENSE.txt` that is not there, and says "Licensed to the Python Software Foundation under a contributor agreement" |
| `distro` | 1.9.0 | Apache-2.0 |
| `idna` | 3.10 | none |
| `msgpack` | 1.1.0 | none |
| `packaging` | 24.2 | Apache-2.0 or BSD |
| `platformdirs` | 4.3.6 | none |
| `pygments` | 2.18.0 | "BSD, see LICENSE for details" in 33 files. That file is not there |
| `pyproject-hooks` | 1.2.0 | none |
| `requests` | 2.32.3 | Apache-2.0. `utils.py` 374, 406 and 441 say "From mitsuhiko/werkzeug (used with permission)" |
| `resolvelib` | 1.0.1 | none |
| `rich` | 13.9.4 | none for itself. `_spinners.py` has a text of MIT for `cli-spinners` |
| `setuptools`, as `pkg_resources` | 70.3.0 | none |
| `tomli` | 2.2.1 | MIT. Four files say "Licensed to PSF under a Contributor Agreement" |
| `truststore` | 0.10.0 | none |
| `typing_extensions` | 4.12.2 | none |
| `urllib3` | 1.26.20 | MIT. `ssl_match_hostname.py` is under the license of Python, and `securetransport.py` also under that of `oscrypto` (a text of MIT) |

So eleven packages have no license named in this wheel: the ten with "none", and `distlib`. The read
was a search with `grep` for words such as "license", "SPDX" and "public domain" in the files of
Python and of text. The wheel of `pip` 26.2.2, which part A read, has a license file for each
package. That the terms of these older versions are the same is unverified.

After this read the environment was made. It downloaded nothing:

```sh
uv run --no-sync --project W/backend python -m venv S/pip_env
```

## The runner of the checks

`.github/workflows/checks.yml`, the job `checks`:

```yaml
    runs-on: ubuntu-latest
    steps:
      ...
      - run: ./scripts/setup.sh
      - run: uv run --no-sync playwright install-deps chromium
        working-directory: backend
      - run: ./scripts/check.sh
```

- **The version of `glibc` of the runner is unverified.** No file of the repository names it. The
  number 2.39 comes from the script of the session of the night. It is the version of Ubuntu 24.04 by my own
  knowledge. The note `what_the_question_of_step_3_rests_on.md` has a page of GitHub by which
  `ubuntu-latest` was to move to Ubuntu 26.04 by 2026-11-19.
- **The result does not hang on it.** The highest level for x86-64 in both lock files is
  `manylinux_2_34`. So each `glibc` from 2.34 on gets the same 34 wheels. And in
  `playwright/driver/package/lib/coreBundle.js`, lines 32912, 32913, 33017 and 33018, Ubuntu 24.04 and
  26.04 have the same address of the browser and the same of `ffmpeg`.
- That the runner has a processor for x86-64 is unverified here.
- `playwright install-deps chromium` installs packages of Ubuntu on the runner. They were not read,
  as the plan says.

**For ARM**, by the script, with no download: `backend/uv.lock` gives 15 wheels that are not the wheel for
macOS, 96.6 MB, and `evaluation/uv.lock` gives 32, 150.4 MB. The levels go up to `manylinux_2_34` too.
One is of another kind: for `debugpy` the lock file has no wheel for Linux on ARM, so it gives `py2.py3-none-any`.

```sh
uv run --no-sync --project W/backend python S/scripts/linux_wheels_with_hashes.py W/<backend or evaluation> linux-arm-glibc-2.36 dev list
```

## The wheels

### Fetched

`S/scripts/linux_wheels_with_hashes.py` is a copy of `N/wheel_sizes_with_pylock.py`. It can also write a
line for pip for each wheel. The changed lines are in "The small files" below. The script of the night
still gave the same 34 files as its saved result.

```sh
uv run --no-sync --project W/backend python S/scripts/linux_wheels_with_hashes.py W/backend linux-x86-64-glibc-2.39 dev requirements > S/lists/requirements_backend.txt
uv run --no-sync --project W/backend python S/scripts/linux_wheels_with_hashes.py W/evaluation linux-x86-64-glibc-2.39 dev requirements > S/lists/requirements_evaluation.txt
LC_ALL=C sort -u S/lists/requirements_backend.txt S/lists/requirements_evaluation.txt > S/lists/requirements_34.txt
uv run --no-sync --project W/backend python S/scripts/linux_wheels_with_hashes.py W/backend linux-x86-64-glibc-2.39 dev platforms > S/lists/platforms.txt
zsh S/scripts/fetch_wheels.sh > S/logs/fetch_wheels.log 2>&1
```

- pip fetched 34 files, and `comm` shows no difference between their names and the list of the script.
- The sum of the sizes is 210,457,960 bytes. 15 files are in `backend/uv.lock`, 32 in
  `evaluation/uv.lock`, and 13 in both.
- The SHA-256 of each file stands in its lock file, on the line of that file. pip checked it too.

| Wheel | Tags | Lock file | Bytes | SHA-256 |
|---|---|---|---|---|
| `aiohttp` 3.14.5 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | evaluation | 1911038 | `1ffa3a523a36d8628f98c06492ae16a31a23d14c0b4ec721757b477319f656d6` |
| `argon2_cffi_bindings` 26.2.0 | `cp310-abi3-manylinux_2_26_x86_64.manylinux_2_28_x86_64` | both | 26650 | `2d475baecbcb506e40ab1cb05a84c9cc913a8950061a4045fd0ec0eb54aa7fa2` |
| `ast_serialize` 0.13.1 | `cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64` | both | 1313260 | `9f99786e0d62082a5b121b3437f3167562133711df22128de1e9886f57f0b226` |
| `cffi` 2.1.1 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64` | both | 221824 | `a931079504ecc49efed7744c476a5c343a92fabf66dec2db95edb1b2fdc770e2` |
| `charset_normalizer` 3.5.3 | `cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64` | both | 256179 | `656b9744bac4493561d28b56d7d646afd7a8471254ef7004d849aa8368020037` |
| `cryptography` 50.0.2 | `cp311-abi3-manylinux_2_34_x86_64` | both | 4752576 | `9dab55f57c74c3cad24c323bacbbd04be4705ba6eb0d92e920b1fc4837ed5079` |
| `debugpy` 1.8.23 | `cp313-cp313-manylinux_2_34_x86_64` | evaluation | 4006461 | `658f33d81f877ef27f7197148e7436cb1256dbed9014c2ff74c4b34a307daec9` |
| `frozenlist` 1.8.0 | `cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64` | evaluation | 234391 | `fb30f9626572a76dfe4293c7194a09fb1fe93ba94c7d4f720dfae3b646b45027` |
| `greenlet` 3.5.6 | `cp313-cp313-manylinux_2_24_x86_64.manylinux_2_28_x86_64` | backend | 623779 | `f98e8215e172f567ce80eeaed9107fb4d32b6c44f26983d9b8334658136a205a` |
| `ijson` 3.6.0 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | evaluation | 150203 | `3cdf857bf286c5e4854eacb6434a9c1006fbc1c44c58ff79293ccaca95ec7b82` |
| `jiter` 0.21.0 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64` | evaluation | 458086 | `509aab1b15f117ea350d908ed1c04d8907cb1a54e46a5668f0a03cc7aeec5570` |
| `librt` 0.17.0 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | both | 622828 | `e3dad4792d84979f5f1aaa46d22cd062b15f4551bcadc7d2b695d42aac971bf5` |
| `markupsafe` 3.0.4 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | both | 23017 | `434139499bb20b502ed3baa1f169e618f924a97e7a777fea1a49446d80106cf6` |
| `mmh3` 5.3.2 | `cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64` | evaluation | 103640 | `9e4d6e67f96080471fdc5b81c64781ddfc4b538cad79b678d212c2f54a85b2fe` |
| `mssql_python` 1.19.0 | `cp313-cp313-manylinux_2_28_x86_64` | both | 3785058 | `1b710641238e11bc749d6de2aa5858db47423515d2c904b871ec1e4eafd41c40` |
| `mssql_python_odbc` 18.6.2.2 | `py3-none-manylinux_2_28_x86_64` | both | 2926924 | `f5ed985f6d9854345e3e65dbc38e0b574ff13d8e04e6a58492d37bb19e714553` |
| `mssql_python_rs` 0.5.0 | `cp310-abi3-manylinux_2_34_x86_64` | both | 11928258 | `8fa92e1dcaeb5eb32b645aea4b6c33db39b0650df9c890c14aaa2126dde29f32` |
| `multidict` 7.3.0 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | evaluation | 542012 | `8dd1cdfeab333501abb99657744ef072a8be51dc19f6bd9589f934343d997d03` |
| `mypy` 2.4.1 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | both | 15467623 | `1fb70621535c22fd4b1a0450d37ed1d6c5eb39656a1cebfb189084c12de54ba7` |
| `numpy` 2.5.5 | `cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64` | evaluation | 15713899 | `824025655df929268bfe6b47ed91a00d14209a6f760847cf150be446829e1ce4` |
| `pandas` 3.1.2 | `cp313-cp313-manylinux_2_24_x86_64.manylinux_2_28_x86_64` | evaluation | 11989029 | `8b019b0f4875226840cd5ccaed037214f3498f11a28429b62e0d484686ca194f` |
| `playwright` 1.63.0 | `py3-none-manylinux1_x86_64` | backend | 48217159 | `ad21bc07516b187965a7521c5cf0df0bd657b17482eaad74335272d35a2b07de` |
| `propcache` 0.5.4 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | evaluation | 234316 | `f85915e00dcb1cd9f2f890ead064ed40a27df06f0db65be427b29482ae357572` |
| `psutil` 7.2.2 | `cp36-abi3-manylinux2010_x86_64.manylinux_2_12_x86_64.manylinux_2_28_x86_64` | evaluation | 155560 | `076a2d2f923fd4821644f5ba89f059523da90dc9014e85f8e45a5774ca5bc6f9` |
| `pyarrow` 27.0.0 | `cp313-cp313-manylinux_2_28_x86_64` | evaluation | 62700091 | `21cd19d77ca7c8a448bca363470416e146044a275e979388f403b976fc74817d` |
| `pydantic_core` 2.50.5 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64` | both | 2264332 | `cbfde3ad127786f1dea1a6cd89a5eb824a16203f24743ad2b4e07506f43bc844` |
| `pyyaml` 6.0.5 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | evaluation | 839453 | `7ff4001d34d9ff63ad938638843db68848258d6c7f5d3590b2fd95ace847002e` |
| `regex` 2026.12.25 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | evaluation | 837391 | `88c41ebb270e3ecda19432fdc3a28d166308501184e3cc8ce1f20331eaf0d4f4` |
| `rpds_py` 2026.12.2 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64` | evaluation | 370391 | `ab65e50ee17fdc6bffc64aaf4b5c904b1f0b022f9f823fdfe01929f8e6c2752c` |
| `ruff` 0.17.6 | `py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64` | both | 10645279 | `aa3b08254a732acba246891089a152c47c5733dc36b8ecb76ce8602f8326e5e4` |
| `tiktoken` 0.14.0 | `cp313-cp313-manylinux_2_28_x86_64` | evaluation | 1203884 | `26e60f6a956ee171ab728b37b8439905d7ea1db435c30f9822f291e9861c861d` |
| `wrapt` 2.5.2 | `cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64` | evaluation | 248696 | `8b039b3a296762db1908d6108365225393c4fb33c1dbc5f00aa36f8302eaeaa0` |
| `yarl` 1.25.1 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64` | evaluation | 117012 | `be80550d9bfe83d9b62398a37081a90434e6df2d978ec345c3d2820de6beddab` |
| `zstandard` 0.26.0 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64` | evaluation | 5567661 | `11a4300b83d33dc531e33f2680750ed336af385c0b8a28152aa8b05cdfd92e82` |

### The eight that the image holds too

`argon2_cffi_bindings`, `cffi`, `charset_normalizer`, `cryptography`, `mssql_python`,
`mssql_python_odbc`, `mssql_python_rs` and `pydantic_core`. Each was unpacked, and each file was held against
the same path in `P` by its SHA-256.

| Wheel | Files in the wheel | The same file in the image | Differs |
|---|---|---|---|
| `argon2_cffi_bindings` | 6 | 5 | `RECORD` |
| `cffi` | 31 | 30 | `RECORD` |
| `charset_normalizer` | 21 | 20 | `RECORD` |
| `cryptography` | 120 | 119 | `RECORD` |
| `mssql_python` | 64 | 63 | `RECORD` |
| `mssql_python_odbc` | 20 | 19 | `RECORD` |
| `mssql_python_rs` | 7 | 6 | `RECORD` |
| `pydantic_core` | 11 | 10 | `RECORD` |

- Each `RECORD` in the image has all lines of the one in the wheel, and the lines that the install added:
  for `INSTALLER` and `REQUESTED`, and for a small program in `bin` with `cffi` and `charset_normalizer`.
  So these wheels were not read again.
- Only the image has `INSTALLER`, `REQUESTED` and the files `.pyc`. The `.pyc` files were left out of the lists.
- **So what part A says of these eight packages holds for the checks on GitHub too.** Among it are the
  terms of Microsoft, and the four libraries with no license file.
- On the compiled files of `mssql_python` and `mssql_python_odbc` only `find`, `stat` and `shasum` ran here.

### The other 26

"Outside the list" gives the keys of the scan that the group `allowed` of the table of the list does not have.
References that the tool could not follow are left out. "Same" counts the files that are the same, byte for
byte, in the install for macOS on the owner's computer.

| Wheel | License in the metadata | License files | Outside the list | Compiled files | Same |
|---|---|---|---|---|---|
| `aiohttp` | Apache-2.0 AND MIT | 2 | none | 4 | 67 of 73 |
| `ast_serialize` | MIT | 2 | `boost-1.0`, `llvm-exception`, `unicode-dfs-2016` | 1 | 6 of 10 |
| `debugpy` | MIT | 2 | `epl-1.0`, `gpl-1.0-plus`, `gpl-2.0`, `intel-bsd`, `pi-lab-1.0`, `python`, `python-cwi`, `secret-labs-2011` | 3 | 285 of 290 |
| `frozenlist` | Apache-2.0 | 1 | none | 1 | 7 of 10 |
| `greenlet` | MIT AND PSF-2.0 | 2 | none | 5 | 93 of 99 |
| `ijson` | BSD-3-Clause AND ISC | 1 | none | 2 | 19 of 23 |
| `jiter` | MIT | 1 | `lgpl-2.1-plus`, `llvm-exception` | 1 | 5 of 9 |
| `librt` | MIT | 1 | `python`, `python-2.0.1` | 7 | 12 of 21 |
| `markupsafe` | BSD-3-Clause | 1 | none | 1 | 8 of 11 |
| `mmh3` | MIT License | 1 | `public-domain`, `python` | 1 | 9 of 12 |
| `multidict` | Apache-2.0 | 1 | none | 2 | 11 of 15 |
| `mypy` | MIT | 3 | `other-permissive`, `python`, `python-2.0.1` | 233 | 1237 of 1472 |
| `numpy` | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | 20 | `bsd-3-clause-open-mpi`, `free-unknown`, `gcc-exception-3.1`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-3.0`, `uoi-ncsa` | 22 | 897 of 924 |
| `pandas` | BSD-3-Clause | 19 | `boost-1.0`, `gpl-1.0-plus`, `musl-exception`, `other-copyleft`, `other-permissive`, `public-domain`, `python`, `tcl` | 45 | 1511 of 1558 |
| `playwright` | Apache-2.0 | 8 | `artistic-2.0`, `autoconf-simple-exception`, `autoconf-simple-exception-2.0`, `damail`, `google-patent-license-webm`, `gpl-1.0-plus`, `gpl-2.0-plus`, `gpl-3.0-plus`, `mit-old-style-no-advert`, `naist-2003`, `ngpl`, `nosl-1.0`, `public-domain`, `public-domain-disclaimer`, `unicode`, `unicode-v3`, `unknown`, `uoi-ncsa`, `x11` | 2 | 187 of 190 |
| `propcache` | Apache-2.0 | 2 | none | 1 | 10 of 13 |
| `psutil` | BSD-3-Clause | 1 | none | 1 | 13 of 16 |
| `pyarrow` | Apache-2.0 | 2 | `boost-1.0`, `cc-by-3.0`, `json`, `llvm-exception`, `mit-old-style-no-advert`, `openssl-ssleay`, `other-permissive`, `protobuf`, `public-domain`, `python`, `zpl-2.1` | 40 | 707 of 750 |
| `pyyaml` | MIT | 1 | none | 1 | 21 of 24 |
| `regex` | Apache-2.0 AND CNRI-Python | 1 | none | 1 | 7 of 10 |
| `rpds_py` | MIT | 1 | `llvm-exception` | 1 | 5 of 9 |
| `ruff` | MIT | 1 | `boost-1.0`, `llvm-exception`, `unicode-dfs-2016`, `unknown-spdx`, `wtfpl-2.0` | 1 | 5 of 9 |
| `tiktoken` | MIT License | 1 | none | 1 | 11 of 14 |
| `wrapt` | BSD-2-Clause | 1 | none | 1 | 19 of 22 |
| `yarl` | Apache-2.0 | 2 | none | 1 | 14 of 17 |
| `zstandard` | BSD-3-Clause | 1 | none | 2 | 7 of 11 |

- The table was made with a filter, and the 290 of `debugpy` by hand: the tool skips two files `.gitignore`.
- In every wheel the scan found the text of a license.
- 5,173 of the 5,612 files are the same as on macOS. The other 439: 378 compiled files, 51 files `RECORD` and `WHEEL`, nine other files of
  text, and a second copy of a header. Three of the 381 compiled files are the same: two of `greenlet` for Windows, and `webp_codec.wasm`.

**Lists of parts.** Four wheels carry one, in `.dist-info/sboms/`:

| Wheel | Parts | Against the list for macOS | Terms that are not only MIT, Apache-2.0, BSD, ISC, Zlib, MPL-2.0 or CC0-1.0, or a choice with one of them |
|---|---|---|---|
| `ast_serialize` | 96 | the same parts, versions and terms | Unicode-3.0, Unicode-DFS-2016, and Apache-2.0 with the LLVM exception: one each |
| `jiter` | 47 | the same | Unicode-3.0, and Apache-2.0 with the LLVM exception: one each |
| `rpds_py` | 17 | the same | the same two |
| `ruff` | 330 | five more: `cpufeatures`, `inotify`, `inotify-sys`, `linux-raw-sys` and `mio`; one less: `fsevent-sys` | `terminfo` under the WTFPL, as on macOS. Unicode-3.0: 19. Unicode-DFS-2016, the LLVM exception alone, and MIT with PSF-2.0: one each |

`numpy`, `pandas` and `pyarrow` carry no list of parts on Linux. That was an open question of
`what_the_wheels_bundle.md`.

**Bundled libraries.** Seen in the list of `unzip -l`:

| Wheel | Library | A license text for it in the wheel? |
|---|---|---|
| `numpy` | `numpy.libs/libscipy_openblas64_-4b78795a.so`, 23,848,649 bytes | yes: `LICENSE.txt` names OpenBLAS, LAPACK and the runtime library of GCC, for this file |
| `ijson` | `ijson.libs/libyajl-9393e5bd.so.2.1.1`, 47,865 bytes | yes: `LICENSE.txt` has the text of `yajl`, ISC |
| `pyarrow` | the libraries of Arrow itself, `libarrow*` and `libparquet` | yes for Arrow. For many libraries inside them no: see below |
| `debugpy` | `pydevd_attach_to_process/attach_linux_amd64.so` | by its place a part of PyDev.Debugger, EPL-1.0 by `ThirdPartyNotices.txt` |

**No file of a bundled library is without a license text in these 26 wheels.** What is built into a compiled
file is another question.

### What is new against macOS

- **`numpy`.** The notes for macOS said what its wheel for Linux holds by recipes only. Now it was seen. `numpy.libs` has
  one file, OpenBLAS. There is no `libgfortran` and no `libquadmath` as a file. In the file, the names
  `_gfortran_pow_r4_i8`, `_gfortran_pow_r8_i8` and `_gfortran_concat_string` stand, and the word `quadmath` does not. The license file
  differs from the one for macOS in three lines, with the folder of the library.
- **`ijson`.** `libyajl` is a file of its own. The license file is the same.
- **`pyarrow`.** `config.h` says that `jemalloc` is switched on. On macOS it is off. The
  license file, which is the same, has a text for `jemalloc`. The names of the libraries that
  `wheels_of_nltk_pandas_pyarrow.md` lists, such as curl, bzip2, libxml2 and those of AWS, are in the
  compiled files for Linux too. The word `rapidjson` is in none.
- **`ruff`.** The five parts above. The program itself was scanned: nothing but one line on SPDX.
- **`playwright`.** The brief said to read it as the note of step 2 did. That note did not read this wheel. The notes
  `license_files_outside_dist_info.md` and `scancode_trial.md` did, without the program `node`. Two files besides
  `RECORD` differ: the program `node`, and one line of `driver/README.md` with the name of the wheel. Here
  `node` was scanned: 212 notices of Unicode, and three findings with a doubt: the bare word `ngpl`, the bare word `nosl`,
  and a line "Copying and distribution of this file" of the Free Software Foundation.
- **`debugpy`.** `attach_linux_amd64.so` in the place of `attach.dylib`, and two compiled modules.
- **`tiktoken`.** It has no list of parts. Its compiled file names eleven packages of Rust: `aho-corasick`, `bit-set`,
  `bit-vec`, `bstr`, `fancy-regex`, `memchr`, `once_cell`, `pyo3`, `pyo3-ffi`, `regex-automata` and
  `regex-syntax`. No file of the wheel names terms for them. The copy for macOS names the same eleven, and no note
  had said so. **For the owner.**
- **`zstandard`.** The compiled files hold names of the library Zstandard, such as `ZSTD_`. The license file does not name it.
  It is the same on macOS by its text. **For the owner.**
- The other wheels: only the compiled files, `RECORD` and `WHEEL` differ. `greenlet` also has a copy of its header, which the
  install puts into another folder.

The nine files of text that differ, besides `RECORD` and `WHEEL`: the four lists of parts, `LICENSE.txt`, `__config__.py` and
`_numpyconfig.h` of `numpy`, `config.h` of `pyarrow`, and `driver/README.md` of `playwright`.

**The earlier reads for macOS.** `license_files_outside_dist_info.md` read all but `debugpy`, `pandas` and `pyarrow`, by a search for words. More was read in
`what_inspect_holds_besides_python.md` (`debugpy`), `wheels_of_nltk_pandas_pyarrow.md` (`pandas` and `pyarrow`), `what_the_wheels_bundle.md` (`numpy`, `jiter`, `rpds_py`)
and `scancode_trial.md` (`debugpy`, `jiter`, `numpy`, `playwright`, `regex`, `rpds_py`, `ruff`). The last one is
the trial of ScanCode Toolkit, which later read `pandas` and `pyarrow` too. For 17 wheels the notes name no scan before this one: `aiohttp`,
`ast_serialize`, `frozenlist`, `greenlet`, `ijson`, `librt`, `markupsafe`, `mmh3`, `multidict`, `mypy`, `propcache`, `psutil`, `pyyaml`, `tiktoken`, `wrapt`, `yarl` and `zstandard`.

### Archives, fonts and pictures

- Nine archives: four `.jsn.gz` in the tests of `pyarrow`, and three `.pkl.gz` and two `.npz` in the tests of `numpy`. Each
  was unpacked into `S/unpacked/scan/archives_of_wheels/` before the scan. They hold data of tests. One
  is empty. The scan found no license in them.
- Three fonts, not read: `codicon*.ttf` in `playwright/driver/package/lib/vite/`, the same files as on macOS.
- Nine pictures in `playwright`: two `.png` and seven `.svg`, among them signs of Firefox, Safari and Playwright. They are the
  same files as on macOS.
- Other files that are no text: 16 files of data in the tests of `numpy` and `pyarrow`.

## The two packages of npm

```sh
cd S/npm/rolldown && npm pack --json --cache=S/npm_cache --logs-dir=S/npm_logs @rolldown/binding-linux-x64-gnu@1.2.19 > S/lists/npm_pack_rolldown.json
cd S/npm/lightningcss && npm pack --json --cache=S/npm_cache --logs-dir=S/npm_logs lightningcss-linux-x64-gnu@1.33.0 > S/lists/npm_pack_lightningcss.json
tar -xzf S/npm/rolldown/rolldown-binding-linux-x64-gnu-1.2.19.tgz -C S/npm/rolldown_unpacked
tar -xzf S/npm/lightningcss/lightningcss-linux-x64-gnu-1.33.0.tgz -C S/npm/lightningcss_unpacked
```

npm also asked its registry for a newer version of itself, and printed that there is one.

| Package | Packed, bytes | `integrity`, the same text in `npm pack` and in `frontend/package-lock.json` |
|---|---|---|
| `@rolldown/binding-linux-x64-gnu` 1.2.19 | 8,836,972 | `sha512-rm75/9DkHKeU2WnA8w4X94WGYgLlDCFCfkQC+4bguVJmC/jvDRv2B+2wLOYhyE0fVuv7//Ckk39OoOufyCu76Q==` |
| `lightningcss-linux-x64-gnu` 1.33.0 | 3,855,795 | `sha512-ar+Ju7LmcN0Jo4FpL4hpFybwNG9/3A/Br5KW2n2jyODg3MEZXaDYADdemoNS+BDNfMgKvylJLj4S5tyRActuAg==` |

| Package | File | Bytes | Against the package for macOS | The scan |
|---|---|---|---|---|
| Rolldown | `package.json` | 884 | differs in the name, the system, the processor and `libc` | MIT |
| Rolldown | `README.md` | 109 | differs in the names | nothing |
| `lightningcss` | `LICENSE` | 15,648 | the same | MPL-2.0 |
| `lightningcss` | `package.json` | 745 | differs in the same way | MPL-2.0 |
| `lightningcss` | `README.md` | 123 | differs in the name | nothing |

- No finding outside the list. **The package of Rolldown has no license file**, as on macOS.
- The compiled files were not started:

| File | Bytes | What `file` says | SHA-256 |
|---|---|---|---|
| `rolldown-binding.linux-x64-gnu.node` | 21,117,344 | ELF 64-bit shared object, x86-64, stripped | `7e79113e678d4bd365ac7cda25307e0fcde747c3da04a97a06812b3cdcba5d65` |
| `lightningcss.linux-x64-gnu.node` | 10,032,264 | ELF 64-bit shared object, x86-64, stripped | `84c6f35fb9c78f9920090f4017a9dc6dc50842a56c543f509943a0d434325d93` |

## The browser

### Fetched

Playwright named the two addresses, and fetched nothing:

```sh
cd W/backend && PLAYWRIGHT_HOST_PLATFORM_OVERRIDE=ubuntu24.04-x64 uv run --no-sync playwright install --dry-run --only-shell chromium
curl -L --fail -sS -w '%{url_effective} %{http_code} %{size_download}\n' -o S/browser_zip/chrome-headless-shell-linux64.zip https://cdn.playwright.dev/builds/cft/153.0.8010.12/linux64/chrome-headless-shell-linux64.zip
curl -L --fail -sS -w '%{url_effective} %{http_code} %{size_download}\n' -o S/ffmpeg_zip/ffmpeg-linux.zip https://cdn.playwright.dev/dbazure/download/playwright/builds/ffmpeg/1011/ffmpeg-linux.zip
/usr/bin/openssl dgst -md5 -binary S/browser_zip/chrome-headless-shell-linux64.zip | /usr/bin/openssl base64
```

| File | Bytes | SHA-256 |
|---|---|---|
| `chrome-headless-shell-linux64.zip` | 119,809,080 | `a9da028861a0cf789ff25c2fed45f5f1aaf969ed9247835b6a7821a4f7af9d1d` |
| `ffmpeg-linux.zip` | 2,376,500 | `ebc74fc5b94830176a3c2914ae96bd8bc7f6a91f4f33890230f84a172ee61ccc` |

- The MD5 of the browser is `mo62E1sc2lbej1R3dikeNQ==`. That is the value that the storage of Google gives, as the main
  agent read it on 2026-12-30. MD5 guards against a mix-up. It is no proof against an attacker.
- **The file came from the storage of Google itself.** The server of Playwright only leads on: the last address was
  `https://storage.googleapis.com/chrome-for-testing-public/153.0.8010.12/linux64/chrome-headless-shell-linux64.zip`.
- `ffmpeg` came from `https://playwright.download.prss.microsoft.com/dbazure/download/playwright/builds/ffmpeg/1011/ffmpeg-linux.zip`.
  No published checksum is known for it, so that it is the file that its makers built is **unverified**.

### The files

287 files, by `unzip -l` and on the disk. The copy for macOS has 18.

| File | Bytes | What `file` says | Against macOS |
|---|---|---|---|
| `chrome-headless-shell` | 197,422,408 | ELF 64-bit executable, x86-64 | another program |
| `libvk_swiftshader.so` | 3,980,504 | ELF 64-bit shared object | in the place of `.dylib` |
| `libvulkan.so.1` | 689,840 | ELF 64-bit shared object | in the place of `.dylib` |
| `libEGL.so`, `libGLESv2.so` | 230,712 each | ELF 64-bit shared object | in the place of `.dylib` |
| `icudtl.dat` | 10,823,536 | data | the same |
| `headless_command_resources.pak` | 3,033 | data | the same |
| `headless_lib_data.pak` | 730,171 | data | differs |
| `headless_lib_strings.pak` | 4,210,995 | data | differs |
| `v8_context_snapshot.bin` | 747,232 | data | in the place of `v8_context_snapshot.arm64.bin` |
| `locales/*.pak`, 220 files | | data | only on Linux |
| `hyphen-data/*.hyb`, 52 files | 554 to 317,251 | data | only on Linux |
| `ABOUT` | 248 | text | the same |
| `LICENSE.headless_shell` | 2,257,005 | text | differs, see below |
| `vk_swiftshader_icd.json` | 107 | JSON | differs in the name of the library |
| `deb.deps`, `rpm.deps` | 660; 2,701 | text | only on Linux: names of packages of the system that the browser needs |

- The SHA-256 of each file is in `S/lists/browser_files_linux.tsv`. That of the main program is `ded93a9c9a53a1ae040f08124badcca95c938e9d5015ff340c3b5538c41bf39e`,
  and that of `LICENSE.headless_shell` is `b92247f7a44c14627ef5cbbe0aa6dcca4e4422b7c05e6f2c660054061a5e3da7`.
- Only on macOS: the two files in `PrivacySandboxAttestationsPreloaded/`, and the three in `resources/accessibility/`.
- **`ABOUT` is the same file**, with "Google Chrome", "All rights reserved" and the terms of service. So what the note of step 2
  says of it holds here. The owner chose on 2026-12-30 to keep the browser for now.
- `LICENSE.headless_shell` names each of the 52 files `.hyb`. No name of another file of the folder is in it, but for the word "about". For the
  220 files in `locales/` no part of it could be named.
- `strings` finds the notice of the color profile, "Created by Graeme W. Gill. Released into the public domain", in the main program, as on macOS. The
  license file does not name it. The notice of the font `SpiderSymbol` was not found in this copy.

### `LICENSE.headless_shell`

It has 42,329 lines and 295 parts. It was cut at its headings in the way of the note of step 2, and the pieces together equal the file. The
heading and the SHA-256 of each piece were held against those of the 283 pieces for macOS:

- 280 parts are the same. So the note of step 2 holds for them. `researcher` read those of them that had other terms.
- Three are only on macOS: "Blackmagic DeckLink SDK - Mac", "Core ML Tools" and "libusbx". So the LGPL of `libusbx` does not hold here.
- 15 are only on Linux:

| Part | Heading at line | Keys of the scan |
|---|---|---|
| Android Explicit Synchronization | 1089 | `apache-2.0` |
| compiler-rt | 4137 | **`uoi-ncsa`**, as a choice with `mit`; `apache-2.0` with `llvm-exception` |
| EGL-Registry | 7644 | `apache-2.0`, **`khronos`** |
| fontconfig | 10372 | `mit`, **`mit-modern`**, **`public-domain`**, **`unicode`**, **`x11-keith-packard`** |
| google-glog's symbolization library | 11027 | `bsd-new` |
| gtk | 11264 | **`lgpl-2.0`**, the whole text |
| hyphenation-patterns | 12454 | see the next table |
| minigbm | 21682 | `bsd-new` |
| NVidia Control X Extension Library | 22956 | `mit` |
| PDFium | 23593 | `apache-2.0`, `bsd-new` |
| plasma-wayland-protocols | 24165 | **`lgpl-2.1`**, the whole text |
| Speech Dispatcher | 29615 | **`lgpl-2.1`**, the whole text |
| wayland | 39459 | `mit` |
| wayland-protocols | 39492 | `mit` |
| xdg-user-dirs | 41349 | `mit` |

"Heading at line" is the line of dashes before the heading, as in the note of step 2. The keys in bold are not in the list. Whether code of `gtk` or `Speech Dispatcher` is in the program, or only their headers, is not
known.

"hyphenation-patterns" has a text for each of the 52 files in `hyphen-data/`: the names in the text and the names of the files are
the same. The files with a key outside the list:

| File | Lines | Keys |
|---|---|---|
| `hyph-en-gb.hyb`, `hyph-eu.hyb`, `hyph-hr.hyb` | 12793-12826, 12899-12928, 13064-13097 | `unicode`: older texts of Unicode |
| `hyph-en-us.hyb` | 12832, 12836-12838 | `other-permissive`, `fsfap-no-warranty-disclaimer` |
| `hyph-hu.hyb` | 13101-13136 | `mpl-1.1` or `gpl-2.0-plus` or `lgpl-2.1-plus` |
| `hyph-hy.hyb` | 13140-13641 | `lgpl-2.1` |
| `hyph-lv.hyb` | 13770-13777 | `lgpl-2.1` or `gpl-2.0-plus`, "at your option" |
| `hyph-nb.hyb`, `hyph-nn.hyb` | 13851-13853, 14215-14217 | `fsfap-no-warranty-disclaimer` |
| `hyph-nl.hyb` | 13891-14211 | `cc-by-3.0`, after a text of BSD-3-Clause |
| `hyph-ru.hyb` | 14311-14823 | `lgpl-2.1` |

- **`hyph-nb.hyb` and `hyph-nn.hyb` point to a file that is not there.** The text says that they use patterns from `nohyphbx.tex`, and "Please see that
  file for copyright information on those patterns". **For the owner.**
- `hyph-und-ethi.hyb`: "You may freely use, copy, modify and / or redistribute this file". The scan found no key for this line.

The parts of the whole file:

| Parts | Count |
|---|---|
| Only licenses of the group `allowed` | 226 |
| Only Unicode-3.0 besides, or a line that the tool could not follow | 26 |
| At least one other key | 43 |

For 43: the 38 of the copy for macOS, less two (`boost-1.0` of DeckLink, `lgpl-2.1` of `libusbx`), and seven of the table above.

## `ffmpeg`

| File | Bytes | What `file` says | SHA-256 |
|---|---|---|---|
| `ffmpeg-linux` | 5,101,056 | ELF 64-bit executable, x86-64, **statically linked**, stripped | `460d44f3416005662f528d4b92e7b94ace924e8a0288106d3803b73c56eaadc8` |
| `COPYING.LGPLv2.1` | 26,526 | text | `b634ab5640e258563c536e658cad87080553df6f34f62269a21d554844e58bfe`, the same file as on macOS |

The brief asked only for `file` on a compiled file. `implementer` also read the output of `strings`, as step 2 did for macOS, because the terms hang on it.
Nothing was started.

- The same version, `n7.0.1-playwright-build-1011`, and the same settings. There is no `--enable-gpl`, no `--enable-nonfree` and no
  `--enable-version3`. The seven libraries say "LGPL version 2.1 or later".
- The same two works inside: `libvpx` 1.14.1 and `zlib` 1.3.1, with no license text in the folder.
- **New: it is linked with `-static`, on Ubuntu 20.04** ("GCC: (Ubuntu 9.4.0-1ubuntu1~20.04.2)"). It holds messages and names of
  the GNU C library, such as "Fatal glibc error" and `GLIBC_TUNABLES`. So parts of that library are built in, by inference. No
  file of the folder names it. That it is under the LGPL is my own knowledge, unverified. **For the owner.**

## The scans

```sh
zsh T/scripts/scan_with_times.sh wheels_of_the_checks_linux 7200 S/unpacked/scan
zsh T/scripts/scan_with_times.sh browser_linux_license_parts 3600 S/scan_browser/license_parts
zsh T/scripts/scan_with_times.sh browser_linux_text_files 3600 S/scan_browser/text_files
zsh T/scripts/scan_with_times.sh npm_linux_text_files 3600 S/scan_npm
zsh T/scripts/scan_with_times.sh ffmpeg_linux_text_files 3600 S/scan_ffmpeg
```

| Scan | Files in the folder | Files in the result | Seconds | Errors | Cut short |
|---|---|---|---|---|---|
| The 26 wheels, with the nine unpacked archives | 5,621 | 5,619 | 742 | 0 | 0 |
| The 295 pieces of the license file | 295 | 295 | 17 | 0 | 0 |
| The files of text of the browser | 5 | 5 | 55 | 0 | 0 |
| The files of text of the two packages of npm | 5 | 5 | 6 | 0 | 0 |
| The file of text of `ffmpeg` | 1 | 1 | 5 | 0 | 0 |

- **The two files that are not in the result** are `.gitignore` files of `debugpy`, which the tool skips.
- **No file was cut short, but one came near.** The tool stops matching a file after 480 seconds. `playwright/driver/node` took 468.
  The next were `libarrow.so.2700` of `pyarrow` with 215 and `libparquet.so.2700` with 115. On a slower computer `node` could be cut
  short with no word about it.
- **No connection.** Each scan ran in the sandbox `T/scripts/no_network.sb`, which refuses every connection. It was not tested again here.
- The hashes of the files of the wheels were the same before and after the scan.
- The scan of the wheels found a license in 1,009 files.

## The lists for `researcher`

Nothing here is judged. `S/lists/findings_for_researcher.tsv` has one line for each finding, sorted by the key: the key, the scan, the
package or piece, the file in which the text truly stands, the lines, the score and the beginning of the text.

| List | Count | Where |
|---|---|---|
| Files of the wheels with a finding outside the group `allowed`, or with an unknown reference | 72: 33 with a key, 55 with a reference, 16 with both | `S/lists/findings_wheels_of_the_checks_linux.jsonl` |
| The same by key, package and file | 48 keys | `S/lists/keys_package_file_wheels.tsv` |
| Of the 72, files that are not the same as on macOS | 15: five lists of parts and license files, seven `RECORD`, three compiled files | |
| Unknown references in the wheels | 55 files: 25 `METADATA`, 6 `RECORD`, 24 others | the same |
| Pieces of the license file of the browser with a finding | 69: 43 with another key | `S/lists/browser_parts_with_terms.jsonl` |
| Of these, pieces that are new against macOS and have a key outside the group `allowed` | 7 | the tables above |
| Wheels in which the scan found no text of a license | 0 | |
| Packages of npm with no text of a license | 1: Rolldown | |
| Bundled libraries with no license file, in the 26 wheels | 0. In the eight of part A: 4 | |
| Files with an error, or cut short | 0 | |
| Compiled files of the wheels, which the tool cannot read | 381 | `S/lists/compiled_files_wheels.txt` |
| Files of text of the browser that differ from macOS, or that only Linux has | 4: `LICENSE.headless_shell`, `vk_swiftshader_icd.json`, `deb.deps`, `rpm.deps` | |
| Lines with a strong word of origin in the wheels | 3,622; 2,332 without set phrases | `S/lists/words_strong.txt`, `S/lists/words_strong_without_set_phrases.txt` |

- The words of origin were searched in 5,208 files of text. All of them but the nine above, `RECORD`, `WHEEL` and the copy of one header are the same as on
  macOS. In the nine, a word stands in the four lists of parts and in the license file of `numpy`. **A search by words is no proof that the list is full.**
- Words on limits of use were not searched here.

Where each key of the wheels truly stands. `RECORD` is left out where the tool only copied a finding to it:

| Wheel | File | Keys |
|---|---|---|
| `ast_serialize` | the list of parts | `boost-1.0`, `llvm-exception`, `unicode-dfs-2016` |
| `debugpy` | `ThirdPartyNotices.txt` | `epl-1.0`, `intel-bsd` or `gpl-2.0`, `pi-lab-1.0`, `python`, `python-cwi`, `secret-labs-2011` |
| `debugpy` | `pydevd_attach_to_process/add_code_to_python_process.py` | `gpl-1.0-plus` |
| `jiter` | the list of parts | `lgpl-2.1-plus`, `llvm-exception` |
| `librt`, `mypy` | `licenses/LICENSE` | `python`, `python-2.0.1` |
| `mmh3` | `METADATA`, `murmurhash3.c`, `murmurhash3.h` | `public-domain` |
| `mmh3` | `hashlib.h` | `python` |
| `mypy`, `pyarrow` | `pythoncapi_compat.h`, three copies | `other-permissive` |
| `numpy` | `licenses/LICENSE.txt` | `bsd-3-clause-open-mpi`, `gcc-exception-3.1`, `gpl-3.0`, `gpl-3.0-plus` |
| `numpy` | the license files of `highway`, `lapack_lite` and `random` | `lgpl-3.0` as a choice with `apache-2.0`; `bsd-3-clause-open-mpi`; `free-unknown` and `uoi-ncsa` |
| `pandas` | `MUSL_LICENSE`, `PSF_LICENSE`, `ULTRAJSON_LICENSE`, `LICENSE-BOOST` | `musl-exception`, `other-permissive`, `public-domain`; `gpl-1.0-plus`, `other-copyleft`, `python`; `tcl`; `boost-1.0` |
| `pandas` | `strptime.cpython-313-x86_64-linux-gnu.so` | `python`, the line "Licence at LICENSES/PSF_LICENSE" |
| `playwright` | `driver/LICENSE` | `artistic-2.0`, `autoconf-simple-exception`, `gpl-1.0-plus`, `gpl-2.0-plus` with an exception of Autoconf, `gpl-3.0-plus`, `mit-old-style-no-advert`, `naist-2003`, `public-domain`, `public-domain-disclaimer`, `unicode`, `unicode-v3`, `x11` |
| `playwright` | `driver/node` | `damail`, `ngpl`, `nosl-1.0`, `unicode` |
| `playwright` | `webp_codec.LICENSE` | `google-patent-license-webm`, `unknown`, `uoi-ncsa` |
| `pyarrow` | `licenses/LICENSE.txt` | `boost-1.0`, `cc-by-3.0`, `json`, `llvm-exception`, `mit-old-style-no-advert`, `openssl-ssleay`, `protobuf`, `public-domain`, `python`, `zpl-2.1` |
| `rpds_py` | the list of parts | `llvm-exception` |
| `ruff` | the list of parts; the program | `boost-1.0`, `llvm-exception`, `unicode-dfs-2016`, `wtfpl-2.0`; `unknown-spdx` |

The scan does not see all entries of a list of parts: it names no `unicode-v3` in them. `jq` read the lists whole.

## For the owner

These are findings of tools. `researcher` has not read them yet. The rule for a part inside a tool has the cases.

**The tool itself has a license that the list does not have, or none was found**

- `curl` of macOS: its own license, "curl". The head of the manual page says "SPDX-License-Identifier: curl", and
  `/Library/Documentation/Acknowledgements.rtf` of Apple has a text for it. It is a part of the system of the owner's computer. This read used it for two downloads.
- `jq` of macOS: no file on the computer was found that names a license. Steps 1 and 2 and part A used it too.

**Terms that limit the use, or an agreement of a company**

- Nothing new. The JSON license, which `pyarrow` names, has the owner's yes of 2026-12-27. `ABOUT` in the browser has the owner's
  answer of 2026-12-30. The terms of Microsoft in the two packages of the driver are in the note of part A.

**No license is named, or it is not clear which terms hold**

- The GNU C library inside `ffmpeg` for Linux, next to `libvpx` and `zlib`, which step 2 named.
- `hyph-nb.hyb` and `hyph-nn.hyb` in the browser, and the 220 files in `locales/`.
- The eleven packages of Rust inside `tiktoken`, and the library Zstandard inside `zstandard`.
- The libraries inside `pyarrow` that no file of the wheel names, as on macOS.
- The font `codicon*.ttf` in `playwright`, as on macOS.
- Eleven packages inside `pip` 25.0, the six programs for Windows of `distlib`, and three places in `requests` with "used with permission".

**Free or open-source terms, by their names, that the list does not have.** How each is rated was not looked up here.

- In the browser for Linux and not for macOS: LGPL-2.0 for `gtk`, LGPL-2.1 for `Speech Dispatcher`, `plasma-wayland-protocols` and the Armenian and Russian
  files for hyphenation; a choice of MPL 1.1, GPL and LGPL for the Hungarian file; LGPL or GPL for the Latvian file; CC-BY-3.0 for the Dutch file; older terms of
  Unicode; and texts of X11 kind in `fontconfig`.
- In the wheels: the keys of the table above. Each stands in a file that is the same as on macOS, or in a list of parts with the same terms.

## For the list of step 5

Everything under "For the owner" goes into it. All of it runs only in the checks, or on the owner's computer for this read. None of it is in the
image, and none goes to a browser of a user. The eight wheels of part A are the exception: they are in the image, and the note of part A has them.

## What `researcher` read itself

This read comes next. Nothing of it is here yet.

## What part C adds

Syft has not read the compiled files yet. These wait for it: the 381 compiled files of the 26 wheels, of which five are of Rust by their text (`ast_serialize`, `jiter`,
`rpds_py`, `ruff` and `tiktoken`); the compiled files of the eight wheels of part A, but for those under the terms of Microsoft; the two `.node` files of
npm; the program and the four libraries of the browser; and `ffmpeg-linux`.

## Who read what

- **Read by a tool.** ScanCode Toolkit read 5,619 files of the wheels, 295 pieces and five files of text of the browser, five of npm and one of `ffmpeg`. `jq` read the
  four lists of parts. `shasum` with `comm` and `join` held the files against the image and against the installs for macOS. `file` named the kind of each file but those of
  the eight wheels. `strings` or `grep` looked at compiled files of `numpy`, `pyarrow`, `tiktoken`, `zstandard`, `pyyaml`, of the browser and of `ffmpeg`.
- **Read by `implementer` itself.** The differences of the files of text. The heads of the 15 new parts of the license file of the browser, and the text on hyphenation in
  part. `ABOUT`. The license file of `ijson`. The files of `pip` that the table names, in part. `implementer` is an agent.
- **Read by `researcher`.** Nothing yet.
- **Not read by anyone.** The inside of the compiled files. The files `.hyb` and `.pak`: `file` calls them data. The fonts and the pictures. The packages of Ubuntu
  that `playwright install-deps` installs. The wheels for ARM. Most of the texts that the scan marked in this read.

## The small files of this read

The whole paths are shortened to `W`, `S`, `T`, `N` and `P`.

### The script for the wheels

`diff N/wheel_sizes_with_pylock.py S/scripts/linux_wheels_with_hashes.py`. The text of the first script is in
`what_the_question_of_step_3_rests_on.md`:

```diff
7c7,9
< Use: wheel_sizes_with_pylock.py <folder of uv.lock> <platform> <dev or no-dev> [list]
---
> This copy also writes a line for pip for each wheel that is not the wheel for macOS.
> 
> Use: linux_wheels_with_hashes.py <folder of uv.lock> <platform> <dev or no-dev> [list or requirements or platforms]
55,56c57,58
< def select(lock: Pylock, platform: str) -> tuple[dict[str, int], list[str]]:
<     """The size of each wheel by its file name, and the packages with no wheel."""
---
> def select(lock: Pylock, platform: str) -> tuple[dict[str, int], list[str], dict[str, str]]:
>     """The size of each wheel by its file name, the packages with no wheel, and the line for pip of each wheel."""
60c62
<     wheels, others = {}, []
---
>     wheels, others, lines = {}, [], {}
63a66
>             lines[source.filename] = f"{package.name}=={package.version} --hash=sha256:{source.hashes['sha256']}"
66c69
<     return wheels, others
---
>     return wheels, others, lines
75,76c78,79
< wheels, others = select(lock, platform)
< mac_wheels, _ = select(lock, "macos-arm")
---
> wheels, others, lines = select(lock, platform)
> mac_wheels, _, _ = select(lock, "macos-arm")
77a81,86
> if sys.argv[4:] == ["requirements"]:
>     print("\n".join(sorted(lines[file] for file in different)))
>     sys.exit()
> if sys.argv[4:] == ["platforms"]:
>     print("\n".join(PLATFORMS[platform][1]))
>     sys.exit()
```

### The download of the wheels

`S/scripts/fetch_wheels.sh`:

```zsh
#!/bin/zsh
# fetch_wheels.sh: pip fetches the 34 wheels of requirements_34.txt into a folder and installs nothing.
set -eu
S=S
platforms=()
for level in $(grep manylinux $S/lists/platforms.txt); do platforms+=(--platform $level); done
$S/pip_env/bin/python -m pip download --isolated --disable-pip-version-check --no-cache-dir \
  --python-version 3.13 --implementation cp --abi cp313 --abi abi3 --abi none \
  --only-binary=:all: --no-deps --require-hashes $platforms \
  --dest $S/wheels --requirement $S/lists/requirements_34.txt
```

### The scans that followed the first

`S/scripts/scan_the_rest.sh`:

```zsh
#!/bin/zsh
# scan_the_rest.sh: waits for the scan of the wheels, then scans the pieces of the license file, the files of text of the browser and of ffmpeg, and those of the two packages of npm, one after the other.
while pgrep -f 'scan_with_times.sh wheels_of_the_checks_linux' > /dev/null; do sleep 5; done
for pair in browser_linux_license_parts:S/scan_browser/license_parts browser_linux_text_files:S/scan_browser/text_files npm_linux_text_files:S/scan_npm ffmpeg_linux_text_files:S/scan_ffmpeg; do
  zsh T/scripts/scan_with_times.sh ${pair%%:*} 3600 ${pair#*:}
done
```

### The read of `pip`

```sh
unzip -l <wheel of pip>; unzip -p <wheel of pip> pip-25.0.dist-info/METADATA; unzip -p <wheel of pip> pip/_vendor/vendor.txt
unzip -q <wheel of pip> -d S/pip_wheel/unpacked; cd S/pip_wheel/unpacked/pip/_vendor
LC_ALL=C grep -a -r -n -i -E 'licen[sc]e|copyright|public domain|SPDX|copying' . --include='*.py' --include='*.pem' --include='*.txt'
```

### The hashes, and the wheels against the lock files, the image and macOS

```zsh
ls S/wheels | LC_ALL=C sort > S/lists/wheels_fetched.txt
grep -h -o '[^ ]*\.whl' S/lists/wheels_today.txt | LC_ALL=C sort -u > S/lists/wheels_listed.txt
LC_ALL=C comm -3 S/lists/wheels_listed.txt S/lists/wheels_fetched.txt
(cd S/wheels; for f in *.whl; do h=$(shasum -a 256 $f | cut -c1-64); b=$(grep -c "/$f\".*sha256:$h" W/backend/uv.lock); e=$(grep -c "/$f\".*sha256:$h" W/evaluation/uv.lock); printf '%s\t%s\t%s\t%s\t%s\n' $f $(stat -f %z $f) $h $b $e; done) > S/lists/wheels_hashes.tsv
# one list of paths and hashes for a folder; used for each wheel, for P and for the two installs for macOS
find . -type f -not -name '*.pyc' -print0 | xargs -0 shasum -a 256 | sed -E 's#^([0-9a-f]{64})  \./(.*)$#\2	\1#' | LC_ALL=C sort
# for each of the eight wheels <name>; the list of the image is cut to the folders that the wheel has
LC_ALL=C comm -3 S/lists/wheel_<name>.tsv S/lists/image_<name>.tsv
diff <(tr -d '\r' < S/unpacked/in_image/<name>/<name>.dist-info/RECORD | LC_ALL=C sort) <(tr -d '\r' < P/<name>.dist-info/RECORD | LC_ALL=C sort)
# for each of the 26 wheels <name>, against W/evaluation/.venv, or W/backend/.venv for greenlet and playwright
LC_ALL=C comm -12 S/lists/against_macos/<name>.linux.tsv S/lists/against_macos/<name>.macos.tsv
LC_ALL=C join -t'	' <name>.linux.tsv <name>.macos.tsv | awk -F'\t' '$2!=$3{print $1}'
```

The lists of parts, with `jq`, for each platform, and then `diff`:

```sh
jq -r '.components[]?|[.name,.version,([.licenses[]?|(.expression//.license.id//.license.name)]|join(" ; "))]|@tsv' <list of parts> | LC_ALL=C sort
```

### The archives and the kinds of files

```zsh
cd S/unpacked/scan
for a in $(grep -E '\.(gz|npz)$' S/lists/wheel_files.txt); do d=S/unpacked/scan/archives_of_wheels/$(echo $a | cut -d/ -f1)/$(basename $a).unpacked; mkdir -p $d; case $a in *.gz) gunzip -c $a > $d/$(basename $a .gz);; *) unzip -q $a -d $d;; esac; done
find . -type f -print0 | xargs -0 file --separator '|' -N > S/lists/file_types.txt
grep -E '\| *(ELF|Mach|PE32|.*COFF|current ar|WebAssembly)' S/lists/file_types.txt | sed 's#^\./##' > S/lists/compiled_files_wheels.txt
LC_ALL=C xargs grep -l -a -E 'cargo/registry|/rustc/' < S/lists/compiled_names.txt
strings -a tiktoken/tiktoken/_tiktoken*.so | grep -o -E 'index\.crates\.io-[a-z0-9]+/[A-Za-z0-9_.+-]+' | sed 's#.*/##' | sort -u
strings numpy/numpy.libs/*.so | grep -i -E 'gfortran|GCC: ' | sort -u
```

### The summary of a scan, and the findings outside the list

```sh
jq -c '[.files[]|select(.type=="file")] as $f|{files:($f|length),errors:([$f[]|select((.scan_errors|length)>0)]|length),found:([$f[]|select(.detected_license_expression)]|length)}' T/results/<name>.json
jq -r '.files[]|select(.type=="file")|[([.scan_timings[]?]|add//0),.path]|@tsv' T/results/<name>.json | sort -rn | head -4
jq -c --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json -f S/config/findings_outside_the_list.jq T/results/<name>.json > S/lists/findings_<name>.jsonl
jq -c --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json -f S/config/wheels.jq T/results/wheels_of_the_checks_linux.json > S/lists/wheels_read.jsonl
jq -r --rawfile meta S/lists/wheels_metadata.tsv --rawfile compiled S/lists/compiled_counts.tsv --rawfile counts S/lists/same_counts.tsv -f S/config/wheels_table.jq S/lists/wheels_read.jsonl
jq -r '. as $f|(.outside+.only_for_a_part)[]|[.,$f.package,$f.path]|@tsv' S/lists/findings_wheels_of_the_checks_linux.jsonl | sort > S/lists/keys_package_file_wheels.tsv
# for each of the four scans <name> with a finding; the four outputs together, sorted, are the list for researcher
jq -r --arg r <name> '. as $f|.matches[]|[.terms,$r,$f.package,(if .from_file!="" then .from_file else $f.path end),.start_line,.end_line,.score,.place,(.text|gsub("\\s+";" ")|.[0:200])]|@tsv' S/lists/findings_<name>.jsonl
```

`S/config/findings_outside_the_list.jq`, from the filter of part A:

```jq
# For each file: the keys that the scan found, less the keys of the list of AGENTS.md. The two groups of that list stay apart.
# "package" is the first folder below the folder that was scanned. "from_file" names another file when the tool copied a finding from there.
def keys_of: [scan("[A-Za-z0-9.+_-]+")] | map(select(ascii_downcase | IN("and", "or", "with") | not));
def short: sub("^[^/]+/"; "");
$list[0] as $list
| .files[] | select(.type == "file")
| ([.detected_license_expression // empty] + [.license_detections[].matches[].license_expression] + [.license_clues[]?.license_expression // empty]
   | map(keys_of) | add // [] | unique) as $found
| ($found - $list.allowed) as $outside
| select($outside != [])
| {package: (.path | short | split("/")[0]), path: (.path | short),
   outside: ($outside - $list["allowed only for a part inside a package"]),
   only_for_a_part: ($outside - ($outside - $list["allowed only for a part inside a package"])),
   expression: .detected_license_expression,
   matches: [((.license_detections[].matches[] | . + {place: "detection"}), (.license_clues[]? | . + {place: "clue"}))
             | (.license_expression | keys_of) as $here | select($here - $list.allowed != [])
             | {place, terms: .license_expression, from_file: (.from_file // "" | short), start_line, end_line, score, rule: .rule_identifier, text: (.matched_text // "" | .[0:300])}]}
```

`S/config/wheels.jq`:

```jq
# One line for each wheel: what the scan found in its license files, in its other files, and how many files it holds.
def keys_of: [scan("[A-Za-z0-9.+_-]+")] | map(select(ascii_downcase | IN("and", "or", "with") | not));
def short: sub("^[^/]+/"; "");
def all_keys: [.detected_license_expression // empty] + [.license_detections[].matches[].license_expression] + [.license_clues[]?.license_expression // empty] | map(keys_of) | add // [] | unique;
$list[0] as $list
| [.files[] | select(.type == "file") | . + {place: (.path | short)} | select(.place | startswith("archives_of_wheels/") | not)]
| group_by(.place | split("/")[0])[]
| . as $mine
| [$mine[] | select(.place | test("(^|/)([^/]*(licen[sc]e?|_mit)|copying|notice|thirdpartynotices)([.-][^/]*)?$|/licenses/"; "i")) | select(.place | test("[.](py|pyi|js|css|h|hpp|so)$") | not)] as $license_files
| {name: ($mine[0].place | split("/")[0]), files: ($mine | length), with_text: ([$mine[] | select(.detected_license_expression)] | length),
   license_files: [$license_files[] | {path: (.place | sub("^[^/]+/"; "")), terms: .detected_license_expression}],
   outside: ([$mine[] | all_keys] | add // [] | unique - $list.allowed)}
```

`S/config/wheels_table.jq` makes the rows of the table:

```jq
# The rows of the table of the 26 wheels in the note. $meta, $compiled and $new are lists with a tab between the name and the value.
def pairs: split("\n") | map(select(. != "") | split("\t") | {key: .[0], value: .[1:]}) | from_entries;
($meta | pairs) as $m | ($compiled | pairs) as $c | ($counts | pairs) as $n
| .name as $name
| ($m[$name] | [.[1], .[2]] | map(select(. != null and . != "") | rtrimstr(";")) | first) as $terms
| "| `\($name)` | \($terms) | \(.license_files | length) | \(.outside - ["unknown-license-reference"] | if length == 0 then "none" else map("`" + . + "`") | join(", ") end) | \($c[$name][0]) | \($n[$name][0]) of \(.files) |"
```

### The words of origin

```sh
cd S/unpacked/scan
LC_ALL=C comm -23 S/lists/wheel_files.txt S/lists/compiled_names.txt | grep -v -E '\.(ttf|gz|npz|png|parquet|orc|feather)$' > S/lists/files_for_the_word_search.txt
tr '\n' '\0' < S/lists/files_for_the_word_search.txt | xargs -0 env LC_ALL=C grep -a -H -n -i -E 'copied from|copy of|modified copy of|derivative|derived from|adapted from|ported from|port of|taken from|borrowed from|forked from|fork of|lifted from|based on|same as|retrieved from' | LC_ALL=C cut -c1-600 > S/lists/words_strong.txt
LC_ALL=C grep -v -i -E '(im|ex)ported from|obtain a copy of|obtaining a copy of|a copy of this software|gets a copy of|readable copy of the attribution|based on \(or derived from\)' S/lists/words_strong.txt | LC_ALL=C grep -v -i -E '/(licen[sc]e|copying|notice|thirdpartynotice)[^/:]*:[0-9]+:.*derivative work' > S/lists/words_strong_without_set_phrases.txt
```

### The browser and `ffmpeg`

```zsh
unzip -l S/browser_zip/chrome-headless-shell-linux64.zip; unzip -q S/browser_zip/chrome-headless-shell-linux64.zip -d S/browser
unzip -l S/ffmpeg_zip/ffmpeg-linux.zip; unzip -q S/ffmpeg_zip/ffmpeg-linux.zip -d S/ffmpeg
# for LICENSE.headless_shell <file> of each system, with the list of headings <list> and an empty folder <pieces>
awk '{l[NR]=$0} END{d="--------------------"; for(i=1;i<=NR-2;i++) if(l[i]==d && l[i+2]==d && l[i+1]!=d) print i"\t"l[i+1]}' <file> > <list>
cd <pieces> && csplit -s -k -n 3 -f part_ <file> $(cut -f1 <list> | tail -n +2) && cat part_* | cmp - <file>
for f in part_*; do printf '%s\t%s\n' "$(sed -n 2p $f)" "$(shasum -a 256 $f | cut -c1-64)"; done | LC_ALL=C sort
LC_ALL=C comm -3 S/lists/parts_linux_hashes.tsv S/lists/parts_macos_hashes.tsv
jq -c --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json --rawfile headings S/lists/browser_parts_linux.tsv -f S/config/browser_parts.jq T/results/browser_linux_license_parts.json > S/lists/browser_parts_with_terms.jsonl
grep -o -E '^hyph-[a-z0-9-]+\.hyb' S/scan_browser/license_parts/part_090 | LC_ALL=C sort | comm -3 - <(ls S/browser/chrome-headless-shell-linux64/hyphen-data | LC_ALL=C sort)
strings -a S/browser/chrome-headless-shell-linux64/chrome-headless-shell | grep -n -i -E 'Graeme W. Gill|scripts.sil.org'
LC_ALL=C grep -a -c 'SpiderSymbol' S/browser/chrome-headless-shell-linux64/chrome-headless-shell
strings -a S/ffmpeg/ffmpeg-linux | grep -i -E 'license|copyright|--enable|VP8 Encoder|playwright-build|glibc|GCC: '
```

`S/config/browser_parts.jq` is the filter of the note of step 2, unchanged. Its text is there.

## New files in the folder of the trial

- `T/results/`: `wheels_of_the_checks_linux`, `browser_linux_license_parts`, `browser_linux_text_files`, `npm_linux_text_files` and
  `ffmpeg_linux_text_files`, each with `.json` and `.log`, and five lines in `times.log`.
- The tool itself wrote files `.pyc` into `T/env`. No script of `T/scripts` was added or changed. The scans read the files where they lie in `S`.

In `S`: `pip_wheel/`, `pip_env/`, `wheels/`, `unpacked/`, `npm/`, `npm_cache/`, `npm_logs/`, `browser_zip/`, `browser/`, `ffmpeg_zip/`, `ffmpeg/`,
`scan_browser/`, `scan_npm/`, `scan_ffmpeg/`, `parts_macos/`, `lists/`, `config/`, `scripts/`, `logs/` and `note/`.
