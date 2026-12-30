# What the image holds on Linux

Step 4 of task 9, part A. Date: 2026-12-30. The plan is in `docs/tasks.md`.

`implementer` did this work with tools: a build, an unpacking, lists, a scan and searches.
A tool can only mark a place. Four agents of the kind `researcher` then read places that the tools
marked. What they found is under "What `researcher` read itself". They recorded, and did not judge
what follows from a license. A second pass by `implementer` brought their reads in, and put ready
libraries in the place of three small parsers.

After a review by `reviewer`, a third pass by `implementer` added what was missing and made the lists of the commands
again. It changed no finding. Its runs wrote into `S/fix_round/`, so that no older list was written over.

## Result in short

- The image of the product for Linux on x86-64 was built and read. It holds 103 packages of
  Debian, 41 packages of Python for the product, Python 3.13.18 itself, `pip` 26.2.2, the
  page, the code of the backend and the runtime of the SDK.
- **The packages of Debian in it are of 2026-12-24.** Docker took that step from its build
  cache. The base images were asked for again, and they had not changed. So this read does
  not show whether Debian has newer packages today.
- Nothing was lost in the unpacking: 10,451 entries in the archive and 10,451 on the disk.
- ScanCode Toolkit read 8,315 files in 334 seconds. No file was cut short. In one file one part
  of the tool failed.
- The tool names the same 103 packages of Debian as `dpkg-query -W`, and one more that is
  no package.
- Every package of Debian has a copyright file. For 101 of the 103 the scan found at least
  one key that the list of `AGENTS.md` does not have. 94 of them have a key of the GPL,
  the LGPL or the GFDL. **For the owner.**
- The wheel of each of the 41 packages of Python is the one that the lock file gives for
  this platform. Two packages have no license file: `microsoft-copilot-sdk` and
  `mssql-python-rs`. One package, `mssql-python-odbc`, is under terms of Microsoft.
- The page in the image is the same, byte for byte, as the page built on macOS.
- 2,934 files belong to no package. 1,039 of them are Python itself.
- The two old images, for ARM and for x86-64, hold the same packages in the same versions.
  Each copyright file and each license file that both hold is the same. The new image holds
  the same packages as the old one for x86-64.
- **The folder of the runtime of the SDK holds more than one binary**: 82 files, with
  other programs, scripts and a license file of Unicode. None of it was read but
  `LICENSE.md`. This is a gap. `researcher` found no list of its parts that GitHub publishes.
- Each place that `researcher` read has one of four cases. Case 1: a license of the list of `AGENTS.md`, or no statement of terms. Case 2: a free or
  open-source license that the list does not have. Case 3: terms that limit the use, an agreement, or terms that are no free or open-source
  license. Case 4: no license named, or not clear which terms hold.
- **`researcher` read 313 places of 17 keys** (192, 75 and 46), but for 17 in compiled files. Of the 313, 155 are under a license of
  the list or are false alarms, 65 are under a free license that the list does not have, 74 are case 3, and 19 are case 4: no license named, or
  not clear. The places of the other 113 keys were not read as a group.
- **Case 3, terms that limit the use, or an agreement:** the terms of Microsoft for the ODBC driver and for Visual Studio 2017 Tools,
  both in `mssql-python-odbc`; the license of the runtime of the SDK; OCB license 1 in `libgcrypt20`; the notices of
  OpenVision and of the University of Southern California in the four packages of Kerberos; the terms of Paul Hsieh in
  `perl-base`; and the notice that the texts of the GPL may not be changed, in `liblzma5` and `perl-base`. **For the owner.**
- **Case 3 only because no rating was found**, or no word on change: Latex2e in the five packages of e2fsprogs and in `bash`; `man2html` in
  `bash`; the wording `FSFULLRWD` in `gpgv`, `libp11-kit0` and Kerberos; the notices of the University of Michigan and of SWIG in Kerberos;
  of Digital Equipment Corporation and for `tst-printf.c` in `libc6` and `libc-bin`; and of eGenix in `platform.py` of Python. **For the owner.**
- **Notices with no case of their own from a read:** a notice of Unicode in `perl-base` that is worded as an agreement, three notices of Kerberos that tie the
  permission to the rules on export, and the "SMAIL GENERAL PUBLIC LICENSE" in `debianutils`. **For the owner.**
- **42 parts in packages of Python, in `pip` and in Python** name a source and no terms. They come from the read of the 1,262
  lines with words of origin. **For the owner.**
- Six parts for which the image names no terms or has no license file have a license of the list at their source: `mssqlodbc.so`,
  `microsoft-copilot-sdk`, OpenSSL, `libffi`, `expat` and `libmpdec`. For `libodbcinst.so.2` it is still not clear.
- The reads differ in some places. "Where the reads differ" has both readings.

## The programs

| Program | Version |
|---|---|
| Docker Desktop, with Docker Engine | 4.101.0, with 29.10.1 |
| Docker Buildx | 0.39.0 |
| ScanCode Toolkit (`scancode-toolkit-mini`) | 33.0.0 |
| uv | 0.13.10 |
| `packaging`, from the environment of the backend | 26.4 |
| `importlib.metadata`, a part of Python itself, in the same environment | Python 3.13.2 |
| `debian-inspector`, which came with ScanCode Toolkit. Apache-2.0, BSD-3-Clause and MIT, by `scancode_trial.md` | 31.1.1 |
| Vite, and Node.js on macOS | 8.3.8, and 23.9.0 |
| `jq` | 1.7.1, as macOS has it |
| `hdiutil`, `tar`, `file`, `strings`, `shasum`, `comm`, `diff`, `join` | as macOS 15.7.8 has them |

The computer has an ARM processor. Docker runs programs for x86-64 through an emulation.
Docker keeps its images in the image store of containerd: `docker info` shows the storage
driver `overlayfs` with the driver type `io.containerd.snapshotter.v1`.

In this note `W` is the folder of the repository, `S` the scratch folder of this step, `T` the
folder of the trial of ScanCode Toolkit, `I` the unpacked new image, and `O` the folder of the four
reads of `researcher`. The commands were run with the whole paths.

- `S`: `/private/tmp/claude-501/s/676557744641/scratchpad/task9_step4`
- `T`: `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`
- `I`: `S/volume/amd64-task9-f4e2631`
- `O`: `/private/tmp/claude-501/s/676557744641/scratchpad/task9_step4_read`

A restart of the computer clears `S`, `T` and `O`.

## The build

Started in `W`, at commit `f4e2631`, with a clean working tree:

```sh
docker build --pull --platform linux/amd64 --progress=plain --metadata-file S/build/build_metadata.json -t ai-agent-platform:amd64-task9-f4e2631 .
```

It ended without an error after 28 seconds. The log is `S/build/build.log`. Nothing was
pushed.

### The names of the image

| Where | Value |
|---|---|
| `containerimage.digest` in the metadata file | `sha256:7559ac70d23ebe5a2594bd0661d7ce45461f89e67b247383d677a4f2ba8dffff` |
| `.Id` of `docker image inspect` | the same value |
| `.RepoDigests` | `ai-agent-platform@` with the same value |
| "manifest list" in the build log | the same value |
| "manifest" in the build log | `sha256:3c54b1a503f81e31e0b0f506044005d084f0726c9bcf5f1f5be0825a00cdd006` |
| "config" in the build log | `sha256:dd8b086749e2b3b41105e6f9622607cd9221c59bce431b6e8ea00405b6550640` |
| "attestation manifest" in the build log | `sha256:b697b8cb17afa8a7a172d8bd7322d76f11b9f99d34416254d5a237fc70ccbe49` |

- **The metadata file has no field `containerimage.config.digest`.** The brief asked for it.
  The digest of the config above comes from the build log.
- The metadata file gives the first value the media type
  `application/vnd.oci.image.index.v1+json`. So it names an index: a list that points to the
  manifest of the image and to the attestation.
- The note of the research says nothing on what each digest names. That a second build of
  the same files would give other values for the index, because the index also points to the
  attestation, is unverified.
- `.RootFS.Layers` names the content of the layers. There are 12:

```
sha256:ec942b7e34ffedd8bc90eaa194d0b91defc1448e9ba4e797e025c7fcb0bbc7c2
sha256:ecea3dea41364b4a8177d47b1d1bc46ab789b9378e075dc441adbeebd0ff9bb6
sha256:5930ab5de823eb65b8c4e63ec4b5f74436f306e356b17099a3ead36d9275cb1b
sha256:10e88bba9d61ddb4ba083a3573b41245a29694ba7a3f320bf0ecdf0386fff554
sha256:c14a26be78a6745742f3a20472f201d69279b195691f1c4a52c574d94e81f493
sha256:e76c86ec50e5f0288cf8b113e9a929c5b8bd69ef9d9f5af23afcdc85751876dc
sha256:d6aba93a8a73a8379fe40cf0d2031f5f80e8643190f401f511c6a6bef2f2a383
sha256:1c8a888db9422f5aed42f67cc4a14363e163b344d97e3bc5e6380bf2d538607c
sha256:915734afc486bc66d8adf8b14921d2f719bdc6d496b9aee3c5809ecc076b268c
sha256:1158d1df8baaf6351678b0e06801a01bf01efd7f303170b88db65f75fe19ce5c
sha256:a9e1a71d2d920058515791c480c8b38e22040b3c377fc8a3a48ea3406a3e4aa1
sha256:5f9d69865fd13a8e88c45357a7ef7461146985c868bd4e1653ec8b856bbd8c78
```

The two old images, which were read and not changed:

| Image | Id |
|---|---|
| `ai-agent-platform:arm64-sdk-2.0.16` | `sha256:625183b88fc8acc8f0fc75dae1b6b2e763d7f6859af5fe65b09a733309c30e8d` |
| `ai-agent-platform:amd64-sdk-2.0.16` | `sha256:92297f3a2a17ee5f2719f35f23d3a95aace7ffaf0368f3e29740ad7e3322e70e` |

### What came from the cache

`--pull` asked the registry for each base image again. All four had the digest that the
cache already held:

| Image | Digest, from the build log |
|---|---|
| `docker/dockerfile:1` | `sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183` |
| `node:22-bookworm-slim` | `sha256:c88745c2d38bc82ba20d2bdfdb18423b1d2b8968dbcfc6dbae140044ed14b31e` |
| `python:3.13-slim-bookworm` | `sha256:e7eb637a371cde6969075753238611dfda78dc9eeea4b5790708ebf4f1addee7` |
| `ghcr.io/astral-sh/uv:0.13.10` | `sha256:a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f` |

| Step | `CACHED` in the log | From |
|---|---|---|
| `docker/dockerfile:1`, the image of uv | yes | the cache |
| `packages` 2/5, `apt-get` with three packages of Debian and what they need | **yes** | 2026-12-24, 21:25 (US Eastern Time), by `var/log/apt/history.log` in the image |
| `packages` 3/5, the working folder | yes | 2026-12-24 |
| `page` 2/6 to 4/6, with `npm ci` | yes | 2026-12-24 |
| `packages` 4/5 and 5/5, `uv sync` | no | today: 41 wheels, 30,773,831 bytes by the lock file |
| `runtime-package`, the release package of the runtime 1.0.129 | no | today. The log shows no size |
| `page` 5/6 and 6/6, `npm run build` | no | today |
| `stage-3` 1/4 to 4/4 | no | today |

- The first six layers of the new image equal the first six of the old image for x86-64.
  They are the base image, the packages of `apt-get` and the working folder. The other six differ.
- `docker buildx du --verbose` shows the times of the cached steps. The list is in
  `S/build/cache_after_verbose.txt`.
- **What follows.** A build on a clean computer runs `apt-get update` today and may get newer
  packages. This image cannot show that. `--no-cache` was not used, as the brief said.
- `docker build` on this computer also leaves an empty folder `root/.cache/rosetta` in the
  image for x86-64. The image for ARM does not have it. That the emulation makes it is an
  inference from its name.

## The files, brought out

For each of the three images, with no start of a container:

```sh
hdiutil create -size 12g -fs "Case-sensitive APFS" -volname image_files -type SPARSEBUNDLE S/image_files
hdiutil attach -nobrowse -mountpoint S/volume S/image_files.sparsebundle
docker create --platform linux/<cpu> ai-agent-platform:<tag>
docker export -o S/tar/<tag>.tar <container>
docker rm <container>
tar -tf S/tar/<tag>.tar | LC_ALL=C sort > S/lists/tar_<tag>.txt
mkdir -p S/volume/<tag>; tar -xf S/tar/<tag>.tar -C S/volume/<tag>
```

Two files with the names `a` and `A` were both there on the new volume, so it tells capital
letters from small ones.

| Image | Entries in the archive | Unpacked | Files | Folders | Links |
|---|---|---|---|---|---|
| new, x86-64 | 10,451 | 10,451 | 8,398 | 1,211 | 842 |
| old, x86-64 | 10,447 | 10,447 | 8,394 | 1,211 | 842 |
| old, ARM | 10,431 | 10,431 | 8,388 | 1,204 | 839 |

- `tar -t` shows two files as hard links: `usr/bin/perl5.36.0` and `usr/bin/uncompress`. They
  count as files here.
- **Every entry could be made.** The archives hold no device file. `sudo` was not used. The
  files belong to the user of the computer and not to `root`.
- `diff` of the two lists shows two lines: the name of a certificate, "NetLock Arany", has
  letters with accents, and `tar -t` writes them in another way.
- `docker create` itself puts a few entries into the files: `.dockerenv`, `dev/console`,
  `etc/hosts`, `etc/hostname` and `etc/resolv.conf`. That these come from it is my own
  knowledge, not checked.
- **The image holds no font.** `find` looked for the endings `ttf`, `otf`, `woff`, `pfa`, `pfb`
  and `pcf`.
- One archive is inside: the wheel of `pip` in `ensurepip`. See "Python itself and `pip`".

## The scan

The new script `T/scripts/scan_image.sh` is `scan_with_times.sh` with three more options:
`--system-package`, `--package` and `--ignore '*/product/copilot-runtime'`. Its text is below.

A small trial came first. It held `var/lib/dpkg`, the package `libltdl7`, the package `h11` with
its `.dist-info`, and one file in `product/copilot-runtime`. All three options work in the
smaller install: 103 packages of Debian and one of Python, `for_packages` is filled, and the
file in the ignored folder is not in the result. The index of package patterns could not be
loaded, so the tool built it again: it changed one file of its own,
`packagedcode/data/cache/package_patterns_index/index_cache`.

```sh
zsh T/scripts/scan_image.sh image_small_trial 900 S/volume/small_trial/root
zsh T/scripts/scan_image.sh image_amd64 7200 I
zsh T/scripts/scan_with_times.sh image_runtime_license 600 T/inputs/runtime_license
```

| Scan | Files | Seconds | Errors | Cut short |
|---|---|---|---|---|
| `image_small_trial` | 550 | 22 | 0 | 0 |
| `image_amd64` | 8,315 | 334 | 1 | 0 |
| `image_runtime_license` | 1 | 6 | 0 | 0 |

- **The files that are not in the result: 83.** 82 are those of the runtime, which were left
  out. The other is `product/backend/.venv/.gitignore`, which the tool skips. The tool does not
  follow the 842 links.
- **The runtime was left out.** `jq '[.files[]|select(.path|contains("copilot-runtime"))]|length'`
  gives 0.
- **The error.** `usr/share/doc/ca-certificates/examples/ca-certificates-local/debian/copyright`:
  the tool could not build a package from this example file. Its search for licenses ran and
  found none. The file belongs to `ca-certificates`.
- **No file was cut short.** The tool stops matching a file after 480 seconds here. The slowest
  file was `copilot/_generated/rpc.py` with 138 seconds. All others took under 15.
- **No connection.** Every scan ran in the sandbox `T/scripts/no_network.sb`, which refuses
  every connection. The trial of the tool tested that sandbox. It was not tested again here.
- The hashes of the files were the same before and after the scan.
- In 1,097 files the tool found a license.

`LICENSE.md` of the runtime has a scan of its own. The tool gives no name to these terms: it finds
`unknown-license-reference` and `warranty-disclaimer`. The title of the file is "GitHub Copilot
CLI License". It is an agreement of a company. It allows to install and run copies, and to pass
on unchanged copies as a part of an application under conditions. **For the owner**, who has
seen these terms before: see `docs/sources.md`.

## The packages of Debian

```sh
docker run --rm --network none --platform linux/amd64 --entrypoint dpkg-query ai-agent-platform:amd64-task9-f4e2631 -W -f='${Package}\t${Version}\t${Architecture}\n' > S/lists/debian_true.tsv
```

It gave 103 packages. The file `var/lib/dpkg/status` names the same 103.

**ScanCode Toolkit against `dpkg-query`.** The tool gives 104 packages of the type `deb`. 103 have
the same name and version. The one more is `debian`, with no version. The reason: with
`--package` the tool takes each file with the path `debian/copyright` for the record of a source
package, and `ca-certificates` brings such a file as an example. It is the file of the error above.

**Syft 1.58.0** read the image later, in part C, without the runtime of the SDK and the compiled files of the driver of Microsoft. It names the same 103 packages as `dpkg-query -W`, with the same versions and architectures. Its licenses for them
are no record: it keeps only the first word of a line `License:`. The note is `what_syft_holds_and_what_it_finds.md`. See "What part C adds".

**The copyright files.** Each package has one. For three packages the folder is a link, and
the file was read at the place that the link names: `libgcc-s1` and `libstdc++6` to
`gcc-12-base`, and `libncursesw6` to `libtinfo6`. The 103 packages have 72 different copyright files.
There is no package without a finding.

A copyright file speaks of the source package. It can name parts that are not in the
image, such as tests, and it can miss parts that are built into a program. The note of the
research says so too.

### The two cases to look at

**`libxcrypt`**, in the image as the package `libcrypt1` 1:4.4.33-2. The file is no
machine-readable one. The whole expression that the tool gives for the file:

```
lgpl-2.1-plus AND (lgpl-2.1-plus AND bsd-new AND public-domain AND bsd-zero AND bsd-simplified) AND bsd-zero AND (bsd-zero AND bsd-simplified AND public-domain AND bsd-new) AND (gpl-3.0-plus WITH autoconf-exception-3.0 AND bsd-zero AND fsf-ap AND gpl-2.0-plus WITH autoconf-simple-exception-2.0)
```

The tool also marks lines 18 to 20 as a reference, and as a clue lines 141 to 143, with the key
`free-unknown`. These lines say "Copyright holders unknown, no statement of license", for files
of the tests that "do not contribute to the installed library". The first line of terms, 22, is
the LGPL 2.1 or later. The `repo-info` page of the publisher found no license here, by the note of
the research. ScanCode Toolkit does.

**`perl-base`** 5.36.0-7+deb12u4. The whole expression:

```
(gpl-1.0-plus OR artistic-perl-1.0) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus)) AND mit AND (artistic-perl-1.0 OR gpl-1.0-plus) AND gpl-3.0-plus AND unicode AND (gpl-1.0-plus AND (gpl-1.0-plus OR artistic-perl-1.0)) AND (gpl-1.0-plus AND (gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-1.0-plus OR artistic-1.0)) AND zlib AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-1.0-plus OR artistic-1.0)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-1.0-plus OR artistic-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND artistic-2.0) AND ((gpl-2.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-2.0-plus)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND (gpl-1.0-plus OR artistic-1.0)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-2.0 OR bsd-new) AND (gpl-1.0-plus OR artistic-1.0)) AND (barr-tex AND (gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND gpl-2.0-plus WITH libtool-exception-2.0 AND artistic-1.0) AND (mit AND (gpl-1.0-plus OR artistic-perl-1.0) AND (mit OR gpl-1.0-plus OR artistic-perl-1.0)) AND (mit AND (gpl-1.0-plus OR artistic-perl-1.0) AND (mit OR artistic-perl-1.0 OR gpl-1.0-plus)) AND metamail AND (artistic-perl-1.0 AND public-domain AND (artistic-2.0 AND public-domain-disclaimer)) AND bsd-new AND (mit AND (gpl-1.0-plus OR artistic-perl-1.0)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND public-domain) AND (public-domain AND cc0-1.0) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND bsd-original AND bsd-new) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND bsd-new AND ((artistic-perl-1.0 OR gpl-1.0-plus) AND bsd-new)) AND (artistic-perl-1.0 AND artistic-1.0) AND (artistic-perl-1.0 AND public-domain) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-2.0 AND public-domain-disclaimer)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND gpl-1.0-plus AND other-copyleft) AND (artistic-perl-1.0 OR artistic-dist-1.0 OR gpl-1.0-plus) AND artistic-dist-1.0 AND (artistic-perl-1.0 AND (gpl-1.0-plus OR artistic-perl-1.0)) AND (artistic-dist-1.0 OR gpl-1.0-plus) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND mit)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND lgpl-2.1 AND gpl-1.0-plus AND gpl-2.0-plus AND gpl-2.0 AND artistic-perl-1.0 AND artistic-2.0 AND bzip2-libbzip-2010) AND (zlib AND mit AND bsd-new AND bsd-original AND unicode AND regexp AND ttwl AND gpl-1.0-plus AND other-copyleft AND public-domain) AND public-domain AND (public-domain AND gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND paul-hsieh-derivative) AND (bsd-x11 AND cc0-1.0 AND fsf-ap AND artistic-dist-1.0)
```

Line 107 of the file is "License: REGCOMP, and GPL-1+ or Artistic", the line that Syft is
reported to cut after the first word. At that line ScanCode Toolkit gives
`gpl-1.0-plus OR artistic-perl-1.0` and no key for the word `REGCOMP`. The text of these terms
stands further down, from line 2464, and the tool finds it at lines 2465 to 2477, with the key `regexp`. So
the whole terms are in the result, and none is cut.

### The keys by package

Two packages have only keys of the group `allowed`: `debconf` and `zlib1g`. This table has the
other 101. Packages with the same expression share a row. The keys are those outside the group
`allowed`. `gpl-3.0-plus` is accepted only together with the GCC exception in one expression,
and that is the case in the file of `gcc-12-base` only, for some of its parts. The whole expressions are under "The whole
terms of each package".

| Packages | Version | Keys outside the group `allowed` |
|---|---|---|
| `adduser`, `base-files`, `debian-archive-keyring`, `usr-is-merged` | 12.4+deb12u15, 2023.3+deb12u2, 3.134, 37~deb12u1 | `gpl-2.0-plus` |
| `apt`, `libapt-pkg6.0` | 2.6.2 | `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `public-domain` |
| `base-passwd` | 3.6.1 | `gpl-1.0-plus`, `gpl-2.0`, `public-domain` |
| `bash` | 5.2.15-2+b13 | `bison-exception-2.2`, `bsd-original-uc`, `gfdl-1.1-plus`, `gfdl-1.3`, `gfdl-1.3-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `historical`, `latex2e`, `other-permissive` |
| `bsdutils`, `libblkid1`, `libmount1`, `libsmartcols1`, `libuuid1`, `mount`, `util-linux`, `util-linux-extra` | 1:2.38.1-5+deb12u4, 2.38.1-5+deb12u4 | `bsd-original`, `bsd-original-uc`, `bsla`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus`, `lgpl-3.0-plus`, `public-domain`, `unknown-license-reference` |
| `ca-certificates` | 20250419~deb12u2 | `gpl-2.0-plus` |
| `coreutils` | 9.1-1 | `bsd-original-uc`, `fsf-unlimited`, `gfdl-1.1-plus`, `gfdl-1.3`, `gfdl-1.3-plus`, `gpl-3.0-plus` |
| `dash` | 0.5.12-2 | `gpl-2.0-plus`, `public-domain` |
| `debianutils` | 5.7-0.5~deb12u1 | `gpl-1.0-plus`, `gpl-2.0-plus`, `public-domain`, `smail-gpl` |
| `diffutils` | 1:3.8-4 | `autoconf-exception-3.0`, `autoconf-simple-exception`, `fsf-ap`, `fsf-unlimited`, `gfdl-1.1-plus`, `gfdl-1.3`, `gfdl-1.3-plus`, `gpl-1.0-plus`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus`, `lgpl-3.0`, `lgpl-3.0-plus`, `public-domain`, `tex-exception`, `unknown-license-reference`, `x11-xconsortium` |
| `dpkg` | 1.21.23 | `gpl-2.0`, `gpl-2.0-plus`, `other-permissive`, `public-domain`, `unknown-license-reference` |
| `e2fsprogs`, `libcom-err2`, `libext2fs2`, `libss2`, `logsave` | 1.47.0-2+b2 | `bsd-3-clause-tso`, `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `kazlib`, `latex2e`, `lgpl-2.0`, `lgpl-2.0-plus`, `mit-with-modification-obligations`, `other-copyleft`, `tex-exception`, `unknown-license-reference` |
| `findutils` | 4.9.0-4 | `autoconf-simple-exception`, `autoconf-simple-exception-2.0`, `bison-exception-2.2`, `fsf-ap`, `fsf-unlimited`, `generic-exception`, `gfdl-1.3-plus`, `gpl-1.0-plus`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-2.0`, `lgpl-2.0-plus`, `lgpl-2.1`, `lgpl-2.1-plus`, `lgpl-3.0`, `lgpl-3.0-plus`, `public-domain`, `unknown-license-reference`, `x11-xconsortium` |
| `gcc-12-base`, `libgcc-s1`, `libstdc++6` | 12.2.0-14+deb12u1 | `amd-historical`, `artistic-perl-1.0`, `bsd-original-uc`, `bsla`, `bsla-no-advert`, `cygwin-exception-lgpl-3.0-plus`, `d-zlib`, `flex-2.5`, `gcc-exception-3.1`, `gfdl-1.2`, `gfdl-1.3-plus`, `gnu-emacs-gpl-1988`, `gpl-1.0`, `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `hp-1986`, `hs-regexp`, `intel-osl-1993`, `lgpl-2.0`, `lgpl-2.0-plus`, `lgpl-2.1`, `lgpl-2.1-plus`, `lgpl-3.0`, `lgpl-3.0-plus`, `newlib-historical`, `nilsson-historical`, `other-copyleft`, `other-permissive`, `public-domain`, `sunpro`, `unicode`, `unknown-license-reference`, `uoi-ncsa`, `x11-hanson`, `x11-lucent` |
| `gpgv` | 2.2.40-1.1+deb12u2 | `fsf-unlimited-no-warranty`, `gpl-3.0-plus`, `ietf`, `lgpl-2.1-plus`, `lgpl-3.0-plus`, `other-permissive` |
| `grep` | 3.8-5 | `gpl-1.0-plus`, `gpl-3.0-plus` |
| `gzip` | 1.12-1 | `gfdl-1.3-plus`, `gpl-3.0-plus`, `latex2e` |
| `hostname`, `netbase` | 3.23+nmu1, 6.4 | `gpl-2.0` |
| `init-system-helpers` | 1.65.2+deb12u1 | `gpl-2.0-plus` |
| `libacl1` | 2.3.1-3 | `gpl-2.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus` |
| `libattr1` | 1:2.5.1-4 | `gpl-2.0`, `gpl-2.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus` |
| `libaudit-common`, `libaudit1` | 1:3.0.9-1 | `gpl-2.0`, `lgpl-2.1` |
| `libbz2-1.0` | 1.0.8-5+b1 | `bzip2-libbzip-2010`, `gpl-1.0-plus`, `gpl-2.0` |
| `libc-bin`, `libc6` | 2.36-9+deb12u15 | `carnegie-mellon-contributors`, `gpl-2.0-plus`, `historical`, `hs-regexp`, `ietf`, `inner-net-2.0`, `lgpl-2.0-plus`, `lgpl-2.1-plus`, `other-permissive`, `pcre`, `punycode`, `sunpro`, `unknown-license-reference` |
| `libcap-ng0` | 0.8.3-1+b3 | `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `lgpl-2.1-plus` |
| `libcap2` | 1:2.66-4+deb12u3+b1 | `gpl-2.0`, `gpl-2.0-plus` |
| `libcrypt1` | 1:4.4.33-2 | `autoconf-exception-3.0`, `autoconf-simple-exception-2.0`, `free-unknown`, `fsf-ap`, `gpl-2.0-plus`, `gpl-3.0-plus`, `lgpl-2.1-plus`, `public-domain`, `unknown-license-reference` |
| `libdb5.3` | 5.3.28+dfsg2-1 | `artistic-1.0`, `artistic-perl-1.0`, `gpl-1.0-plus`, `gpl-3.0`, `mit-old-style-no-advert`, `ms-pl`, `newlib-historical`, `sleepycat`, `tcl`, `unknown-license-reference`, `warranty-disclaimer`, `x11-xconsortium` |
| `libdebconfclient0` | 0.270 | `bsd-unmodified`, `gpl-2.0-plus`, `public-domain`, `unknown-license-reference` |
| `libffi8` | 3.4.4-1 | `cc-pd`, `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-2.0`, `lgpl-2.1`, `lgpl-2.1-plus`, `lgpl-3.0-plus`, `mpl-1.1`, `public-domain`, `x11-xconsortium` |
| `libgcrypt20` | 1.10.1-3+deb12u1 | `fsf-unlimited-no-warranty`, `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus`, `ocb-open-source-2013`, `other-copyleft`, `other-permissive`, `public-domain`, `x11-xconsortium` |
| `libgdbm6` | 1.23-3 | `gfdl-1.3-plus`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus` |
| `libgmp10` | 2:6.2.1+dfsg1-1.1 | `bison-exception-2.2`, `gfdl-1.1-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0-plus`, `lgpl-3.0`, `lgpl-3.0-plus` |
| `libgnutls30` | 3.7.9-2+deb12u7 | `gfdl-1.1-plus`, `gfdl-1.3`, `gfdl-1.3-plus`, `gpl-1.0-plus`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus`, `lgpl-3.0`, `lgpl-3.0-plus`, `public-domain`, `unknown-license-reference` |
| `libgpg-error0` | 1.46-1 | `fsf-unlimited-no-warranty`, `g10-permissive`, `gpl-3.0-plus`, `lgpl-2.1-plus` |
| `libgssapi-krb5-2`, `libk5crypto3`, `libkrb5-3`, `libkrb5support0` | 1.20.1-2+deb12u5 | `brian-gladman`, `bsd-2-clause-first-lines`, `bsd-original`, `bsd-original-uc`, `cc-by-sa-3.0`, `cmu-uc`, `fsf-unlimited-no-warranty`, `generic-export-compliance`, `gpl-2.0-plus`, `hpnd-export-us-acknowledgement`, `michigan-disclaimer`, `mit-no-advert-export-control`, `mit-old-style`, `mit-with-modification-obligations`, `nrl-permission`, `openldap-2.8`, `openvision`, `other-permissive`, `proprietary-license`, `rsa-1990`, `rsa-md4`, `rsa-md5`, `unknown-license-reference` |
| `libhogweed6`, `libnettle8` | 3.8.1-2 | `autoconf-exception-3.0`, `autoconf-simple-exception-2.0`, `fsfap-no-warranty-disclaimer`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0-plus`, `lgpl-2.0`, `lgpl-2.0-plus`, `lgpl-3.0-plus`, `other-permissive`, `public-domain`, `tex-exception` |
| `libidn2-0` | 2.3.3-1+b1 | `gpl-2.0-plus`, `gpl-3.0-plus`, `lgpl-3.0-plus`, `unicode` |
| `libkeyutils1` | 1.6.3-2 | `gpl-2.0-plus`, `lgpl-2.0-plus` |
| `libltdl7` | 2.4.7-7~deb12u1 | `autoconf-simple-exception-2.0`, `gfdl-1.2-plus`, `gfdl-1.3-plus`, `gpl-2.0`, `gpl-2.0-plus` |
| `liblz4-1` | 1.9.4-1 | `gpl-2.0-plus` |
| `liblzma5` | 5.4.1-1+deb12u2 | `autoconf-exception-2.0`, `autoconf-macro-exception`, `fsf-ap`, `fsf-unlimited`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-2.0`, `lgpl-2.0-plus`, `lgpl-2.1`, `lgpl-2.1-plus`, `other-copyleft`, `other-permissive`, `public-domain`, `public-domain-disclaimer`, `unknown` |
| `libmd0` | 1.0.4-2 | `beerware`, `public-domain` |
| `libncursesw6`, `libtinfo6`, `ncurses-base`, `ncurses-bin` | 6.4-4 | `x11-fsf`, `x11-xconsortium` |
| `libp11-kit0` | 0.24.1-2 | `fsf-unlimited-no-warranty`, `ibm-dhcp`, `lgpl-2.1-plus`, `other-permissive` |
| `libpam-modules`, `libpam-modules-bin`, `libpam-runtime`, `libpam0g` | 1.5.2-6+deb12u3 | `beerware`, `bison-exception-2.2`, `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-2.0`, `lgpl-2.0-plus`, `public-domain` |
| `libpcre2-8-0` | 10.42-1+deb12u2 | `pcre2-exception`, `public-domain`, `x11-xconsortium` |
| `libreadline8`, `readline-common` | 8.2-1.3 | `gfdl-1.1-plus`, `gfdl-1.3-plus`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus`, `markus-kuhn-license` |
| `libseccomp2` | 2.5.4-1+deb12u1 | `lgpl-2.1` |
| `libselinux1` | 3.4-1+b6 | `gpl-2.0`, `lgpl-2.1-plus`, `selinux-nsa-declaration-1.0` |
| `libsemanage-common`, `libsemanage2` | 3.4-1, 3.4-1+b5 | `gpl-2.0`, `lgpl-2.1-plus` |
| `libsepol2` | 3.4-2.1 | `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `lgpl-2.1-plus`, `other-copyleft` |
| `libsqlite3-0` | 3.40.1-2+deb12u2 | `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `public-domain` |
| `libssl3`, `openssl` | 3.0.22-1~deb12u2 | `artistic-perl-1.0`, `gpl-1.0-plus`, `openssl-ssleay` |
| `libsystemd0`, `libudev1` | 252.39-1~deb12u2 | `gpl-2.0`, `gpl-2.0-plus`, `lgpl-2.1-plus`, `linux-syscall-exception-gpl`, `public-domain`, `public-domain-disclaimer` |
| `libtasn1-6` | 4.19.0-2+deb12u1 | `gfdl-1.3`, `gfdl-1.3-plus`, `gpl-3.0-plus`, `lgpl-2.1-plus` |
| `libunistring2` | 1.0-2 | `autoconf-simple-exception-2.0`, `fsf-unlimited`, `gfdl-1.2-plus`, `gpl-1.0-plus`, `gpl-2.0-plus`, `gpl-3.0-plus`, `lgpl-3.0-plus`, `x11-xconsortium` |
| `libxxhash0` | 0.8.1-1 | `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus` |
| `libzstd1` | 1.5.4+dfsg2-5+deb12u1 | `gpl-2.0` |
| `login`, `passwd` | 1:4.13.1+dfsg1-0+deb12u1 | `bsd-original`, `gpl-1.0`, `gpl-1.0-plus`, `gpl-2.0-plus`, `public-domain`, `unknown-license-reference` |
| `mawk` | 1.3.4.20200120-3.1 | `cc-by-3.0`, `gpl-2.0`, `public-domain`, `x11-xconsortium` |
| `perl-base` | 5.36.0-7+deb12u4 | `artistic-1.0`, `artistic-2.0`, `artistic-dist-1.0`, `artistic-perl-1.0`, `barr-tex`, `bison-exception-2.2`, `bsd-original`, `bsd-x11`, `bzip2-libbzip-2010`, `fsf-ap`, `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0-plus`, `lgpl-2.1`, `libtool-exception-2.0`, `metamail`, `other-copyleft`, `paul-hsieh-derivative`, `public-domain`, `public-domain-disclaimer`, `regexp`, `ttwl`, `unicode`, `unknown-license-reference` |
| `sed` | 4.9-1+deb12u1 | `boost-1.0`, `bsd-original-uc`, `gfdl-1.3`, `gfdl-1.3-plus`, `gpl-3.0-plus`, `pcre`, `public-domain`, `x11-xconsortium` |
| `sysvinit-utils` | 3.06-4 | `gpl-1.0-plus`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0` |
| `tar` | 1.34+dfsg-1.2+deb12u1 | `bison-exception-2.2`, `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `gpl-3.0-plus`, `lgpl-3.0-plus` |
| `tzdata` | 2026f-0+deb12u1 | `public-domain` |

### The whole terms of each package

The license expression of the copyright file of each of the 103 packages, whole, as ScanCode Toolkit 33.0.0 gives it. The names are the keys of
the tool. An expression says what the tool found in the file. It is no judgment, and it is on the source package, as said above. The rows come from this command:

```sh
jq -r '"| `\(.name)` | \(.version) | \(.expression) |"' S/lists/debian_packages.jsonl
```

| Package | Version | The whole expression |
|---|---|---|
| `adduser` | 3.134 | gpl-2.0-plus |
| `apt` | 2.6.2 | public-domain AND (gpl-1.0-plus AND gpl-2.0-plus AND gpl-2.0) AND (gpl-2.0 AND gpl-1.0-plus) AND (gpl-2.0-plus AND gpl-2.0 AND gpl-1.0-plus) AND bsd-new AND (mit AND gpl-2.0 AND (gpl-2.0 OR gpl-3.0) AND gpl-2.0-plus) |
| `base-files` | 12.4+deb12u15 | gpl-2.0-plus |
| `base-passwd` | 3.6.1 | gpl-2.0 AND public-domain AND (gpl-2.0 AND gpl-1.0-plus) |
| `bash` | 5.2.15-2+b13 | gpl-3.0-plus AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND gpl-3.0) AND gpl-2.0-plus AND (gpl-2.0-plus AND gpl-2.0) AND (gfdl-1.3 AND gfdl-1.3-plus AND gfdl-1.1-plus) AND (latex2e AND other-permissive) AND (bsd-original-uc AND bsd-new AND mit AND historical AND other-permissive) |
| `bsdutils` | 1:2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `ca-certificates` | 20250419~deb12u2 | gpl-2.0-plus AND mpl-2.0 |
| `coreutils` | 9.1-1 | gpl-3.0-plus AND (gpl-3.0-plus AND bsd-original-uc AND bsd-new) AND (gpl-3.0-plus AND isc AND fsf-unlimited) AND (gpl-3.0-plus AND gfdl-1.3 AND gfdl-1.3-plus AND gfdl-1.1-plus) |
| `dash` | 0.5.12-2 | (bsd-new AND public-domain) AND gpl-2.0-plus AND (bsd-new AND gpl-2.0-plus) |
| `debconf` | 1.5.82 | bsd-simplified |
| `debian-archive-keyring` | 2023.3+deb12u2 | gpl-2.0-plus |
| `debianutils` | 5.7-0.5~deb12u1 | gpl-2.0-plus AND (gpl-2.0-plus AND (gpl-2.0-plus AND public-domain) AND public-domain AND smail-gpl AND gpl-1.0-plus) |
| `diffutils` | 1:3.8-4 | gpl-3.0-plus AND (fsf-unlimited AND gpl-3.0-plus) AND lgpl-2.0-plus AND lgpl-2.1-plus AND (gpl-3.0-plus AND autoconf-exception-3.0 AND gpl-3.0-plus WITH autoconf-simple-exception AND gpl-3.0-plus WITH tex-exception AND (gpl-2.0-plus AND gpl-3.0)) AND gpl-2.0-plus AND (gpl-1.0-plus AND gpl-2.0-plus AND x11-xconsortium AND fsf-ap) AND gfdl-1.3 AND (lgpl-3.0-plus AND gpl-2.0-plus) AND (lgpl-3.0-plus AND gpl-2.0-plus AND (lgpl-3.0-plus OR gpl-2.0-plus) AND unknown-license-reference) AND (lgpl-3.0 AND public-domain AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND gpl-3.0-plus AND gpl-2.0-plus AND (gpl-2.0-plus AND gpl-3.0) AND fsf-unlimited AND gfdl-1.3 AND gfdl-1.3-plus AND gfdl-1.1-plus) |
| `dpkg` | 1.21.23 | gpl-2.0-plus AND gpl-2.0 AND bsd-simplified AND public-domain AND (other-permissive AND public-domain AND gpl-2.0-plus AND gpl-2.0 AND bsd-simplified) |
| `e2fsprogs` | 1.47.0-2+b2 | (gpl-2.0 AND gpl-2.0-plus) AND gpl-2.0 AND (lgpl-2.0 AND gpl-1.0-plus AND lgpl-2.0-plus) AND lgpl-2.0 AND (gpl-2.0 AND bsd-new) AND apache-2.0 AND (lgpl-2.0 AND gpl-2.0) AND (gpl-2.0 AND lgpl-2.0) AND (gpl-2.0 AND apache-2.0 AND isc AND (isc OR gpl-2.0-plus)) AND (gpl-1.0-plus AND mit-with-modification-obligations) AND kazlib AND latex2e AND other-copyleft AND (gpl-2.0-plus AND gpl-2.0-plus WITH tex-exception AND apache-2.0 AND bsd-new AND bsd-3-clause-tso AND gpl-2.0 AND (gpl-2.0-plus AND gpl-3.0) AND lgpl-2.0) |
| `findutils` | 4.9.0-4 | gfdl-1.3-plus AND (gpl-3.0-plus AND unknown-license-reference AND fsf-ap AND gfdl-1.3-plus) AND (gpl-3.0-plus AND gpl-3.0-plus WITH autoconf-simple-exception AND fsf-unlimited) AND (gpl-2.0-plus AND gpl-2.0-plus WITH autoconf-simple-exception-2.0 AND x11-xconsortium AND public-domain) AND (gpl-2.0-plus AND gfdl-1.3-plus AND gpl-3.0-plus AND gpl-1.0-plus) AND (generic-exception AND gpl-1.0-plus) AND lgpl-2.1-plus AND gpl-3.0-plus AND (lgpl-2.0-plus AND public-domain) AND lgpl-3.0-plus AND (gpl-3.0-plus AND unknown-license-reference AND lgpl-2.1-plus) AND (bsd-new AND gpl-3.0-plus) AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND lgpl-3.0 AND lgpl-3.0-plus) AND (lgpl-3.0 AND fsf-unlimited) AND fsf-unlimited AND (gpl-3.0-plus AND unknown-license-reference AND fsf-unlimited) AND lgpl-2.0-plus AND (lgpl-3.0-plus AND lgpl-2.1-plus AND isc) AND (lgpl-3.0-plus AND gpl-2.0-plus AND gpl-3.0-plus) AND (gpl-3.0-plus AND fsf-unlimited AND bsd-new AND gfdl-1.3-plus AND gpl-2.0-plus AND isc AND lgpl-2.0-plus AND gpl-3.0 AND lgpl-2.0 AND lgpl-2.1-plus AND lgpl-2.1 AND lgpl-3.0 AND lgpl-3.0-plus) |
| `gcc-12-base` | 12.2.0-14+deb12u1 | gpl-3.0-plus WITH gcc-exception-3.1 AND bsd-new AND (uoi-ncsa AND mit) AND (mit AND gfdl-1.2 AND gcc-exception-3.1) AND lgpl-2.0-plus AND lgpl-2.1-plus AND sunpro AND gpl-2.0-plus AND (artistic-perl-1.0 OR gpl-1.0) AND zlib AND d-zlib AND gpl-3.0-plus AND gfdl-1.3-plus AND (lgpl-2.1-plus WITH gcc-exception-3.1 AND gpl-3.0-plus WITH gcc-exception-3.1) AND ((gpl-3.0 AND lgpl-2.1 AND lgpl-3.0) AND (lgpl-2.0 AND gpl-3.0) AND gpl-3.0-plus AND gnu-emacs-gpl-1988 AND (gpl-3.0 AND lgpl-2.1) AND (gpl-2.0-plus AND gpl-3.0-plus)) AND lgpl-2.1-plus WITH gcc-exception-3.1 AND (lgpl-2.0-plus AND gpl-1.0-plus) AND bsla-no-advert AND bsla AND bsd-original-uc AND flex-2.5 AND (gpl-3.0 AND gpl-2.0 AND lgpl-3.0-plus WITH cygwin-exception-lgpl-3.0-plus AND other-copyleft AND other-permissive) AND x11-lucent AND amd-historical AND hp-1986 AND nilsson-historical AND newlib-historical AND bsd-simplified AND x11-hanson AND (lgpl-2.1-plus AND lgpl-2.0-plus) AND intel-osl-1993 AND hs-regexp AND (unicode AND lgpl-2.1-plus) |
| `gpgv` | 2.2.40-1.1+deb12u2 | gpl-3.0-plus AND (gpl-3.0-plus AND other-permissive) AND (other-permissive AND lgpl-2.1-plus) AND mit AND (gpl-3.0-plus AND bsd-new) AND (lgpl-3.0-plus AND gpl-3.0-plus) AND (gpl-3.0-plus AND other-permissive AND cc0-1.0 AND bsd-new AND fsf-unlimited-no-warranty) AND (ietf AND gpl-3.0-plus AND lgpl-3.0-plus AND lgpl-2.1-plus AND bsd-new AND mit AND cc0-1.0) |
| `grep` | 3.8-5 | (gpl-1.0-plus AND gpl-3.0-plus) AND gpl-3.0-plus |
| `gzip` | 1.12-1 | gpl-3.0-plus AND gfdl-1.3-plus AND (gpl-3.0-plus AND gfdl-1.3-plus AND latex2e) |
| `hostname` | 3.23+nmu1 | gpl-2.0 |
| `init-system-helpers` | 1.65.2+deb12u1 | bsd-new AND gpl-2.0-plus AND (gpl-2.0-plus AND bsd-new) |
| `libacl1` | 2.3.1-3 | gpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) |
| `libapt-pkg6.0` | 2.6.2 | public-domain AND (gpl-1.0-plus AND gpl-2.0-plus AND gpl-2.0) AND (gpl-2.0 AND gpl-1.0-plus) AND (gpl-2.0-plus AND gpl-2.0 AND gpl-1.0-plus) AND bsd-new AND (mit AND gpl-2.0 AND (gpl-2.0 OR gpl-3.0) AND gpl-2.0-plus) |
| `libattr1` | 1:2.5.1-4 | (gpl-2.0-plus AND gpl-2.0) AND (lgpl-2.0-plus AND lgpl-2.1-plus) |
| `libaudit-common` | 1:3.0.9-1 | (gpl-2.0 AND lgpl-2.1) AND gpl-2.0 |
| `libaudit1` | 1:3.0.9-1 | (gpl-2.0 AND lgpl-2.1) AND gpl-2.0 |
| `libblkid1` | 2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `libbz2-1.0` | 1.0.8-5+b1 | (bsd-new AND bzip2-libbzip-2010) AND (gpl-1.0-plus AND gpl-2.0) |
| `libc-bin` | 2.36-9+deb12u15 | lgpl-2.1-plus AND (gpl-2.0-plus AND bsd-new) AND bsd-new AND historical AND isc AND (bsd-new AND carnegie-mellon-contributors) AND (bsd-new AND inner-net-2.0) AND (lgpl-2.1-plus AND lgpl-2.0-plus) AND (punycode AND ietf) AND other-permissive AND hs-regexp AND pcre AND sunpro |
| `libc6` | 2.36-9+deb12u15 | lgpl-2.1-plus AND (gpl-2.0-plus AND bsd-new) AND bsd-new AND historical AND isc AND (bsd-new AND carnegie-mellon-contributors) AND (bsd-new AND inner-net-2.0) AND (lgpl-2.1-plus AND lgpl-2.0-plus) AND (punycode AND ietf) AND other-permissive AND hs-regexp AND pcre AND sunpro |
| `libcap-ng0` | 0.8.3-1+b3 | lgpl-2.1-plus AND gpl-2.0-plus AND (gpl-3.0 AND lgpl-2.1-plus AND gpl-2.0-plus AND gpl-2.0) |
| `libcap2` | 1:2.66-4+deb12u3+b1 | (bsd-new AND gpl-2.0) AND (bsd-new AND gpl-2.0-plus) AND (bsd-new AND gpl-2.0-plus AND gpl-2.0) |
| `libcom-err2` | 1.47.0-2+b2 | (gpl-2.0 AND gpl-2.0-plus) AND gpl-2.0 AND (lgpl-2.0 AND gpl-1.0-plus AND lgpl-2.0-plus) AND lgpl-2.0 AND (gpl-2.0 AND bsd-new) AND apache-2.0 AND (lgpl-2.0 AND gpl-2.0) AND (gpl-2.0 AND lgpl-2.0) AND (gpl-2.0 AND apache-2.0 AND isc AND (isc OR gpl-2.0-plus)) AND (gpl-1.0-plus AND mit-with-modification-obligations) AND kazlib AND latex2e AND other-copyleft AND (gpl-2.0-plus AND gpl-2.0-plus WITH tex-exception AND apache-2.0 AND bsd-new AND bsd-3-clause-tso AND gpl-2.0 AND (gpl-2.0-plus AND gpl-3.0) AND lgpl-2.0) |
| `libcrypt1` | 1:4.4.33-2 | lgpl-2.1-plus AND (lgpl-2.1-plus AND bsd-new AND public-domain AND bsd-zero AND bsd-simplified) AND bsd-zero AND (bsd-zero AND bsd-simplified AND public-domain AND bsd-new) AND (gpl-3.0-plus WITH autoconf-exception-3.0 AND bsd-zero AND fsf-ap AND gpl-2.0-plus WITH autoconf-simple-exception-2.0) |
| `libdb5.3` | 5.3.28+dfsg2-1 | unknown-license-reference AND (sleepycat AND bsd-new) AND (bsd-new AND ms-pl AND (artistic-perl-1.0 OR gpl-1.0-plus) AND gpl-1.0-plus AND artistic-perl-1.0 AND x11-xconsortium) AND (mit AND mit-old-style-no-advert) AND tcl AND (newlib-historical AND warranty-disclaimer) AND (bsd-new AND gpl-3.0 AND zlib) AND (artistic-perl-1.0 AND bsd-new AND artistic-1.0) AND (artistic-perl-1.0 AND bsd-new AND gpl-1.0-plus) |
| `libdebconfclient0` | 0.270 | (public-domain AND bsd-simplified) AND gpl-2.0-plus AND (gpl-2.0-plus AND bsd-simplified AND bsd-unmodified) |
| `libext2fs2` | 1.47.0-2+b2 | (gpl-2.0 AND gpl-2.0-plus) AND gpl-2.0 AND (lgpl-2.0 AND gpl-1.0-plus AND lgpl-2.0-plus) AND lgpl-2.0 AND (gpl-2.0 AND bsd-new) AND apache-2.0 AND (lgpl-2.0 AND gpl-2.0) AND (gpl-2.0 AND lgpl-2.0) AND (gpl-2.0 AND apache-2.0 AND isc AND (isc OR gpl-2.0-plus)) AND (gpl-1.0-plus AND mit-with-modification-obligations) AND kazlib AND latex2e AND other-copyleft AND (gpl-2.0-plus AND gpl-2.0-plus WITH tex-exception AND apache-2.0 AND bsd-new AND bsd-3-clause-tso AND gpl-2.0 AND (gpl-2.0-plus AND gpl-3.0) AND lgpl-2.0) |
| `libffi8` | 3.4.4-1 | mit AND (mit AND x11-xconsortium AND public-domain AND gpl-2.0-plus) AND gpl-3.0-plus AND (mpl-1.1 AND gpl-2.0-plus AND (mpl-1.1 OR gpl-2.0-plus OR lgpl-2.1-plus) AND (mpl-1.1 OR gpl-2.0 OR lgpl-2.0) AND lgpl-2.1 AND public-domain AND cc-pd) AND (gpl-3.0-plus AND gpl-2.0-plus AND gpl-1.0-plus AND mit AND (lgpl-3.0-plus OR gpl-2.0-plus) AND gpl-3.0) |
| `libgcc-s1` | 12.2.0-14+deb12u1 | gpl-3.0-plus WITH gcc-exception-3.1 AND bsd-new AND (uoi-ncsa AND mit) AND (mit AND gfdl-1.2 AND gcc-exception-3.1) AND lgpl-2.0-plus AND lgpl-2.1-plus AND sunpro AND gpl-2.0-plus AND (artistic-perl-1.0 OR gpl-1.0) AND zlib AND d-zlib AND gpl-3.0-plus AND gfdl-1.3-plus AND (lgpl-2.1-plus WITH gcc-exception-3.1 AND gpl-3.0-plus WITH gcc-exception-3.1) AND ((gpl-3.0 AND lgpl-2.1 AND lgpl-3.0) AND (lgpl-2.0 AND gpl-3.0) AND gpl-3.0-plus AND gnu-emacs-gpl-1988 AND (gpl-3.0 AND lgpl-2.1) AND (gpl-2.0-plus AND gpl-3.0-plus)) AND lgpl-2.1-plus WITH gcc-exception-3.1 AND (lgpl-2.0-plus AND gpl-1.0-plus) AND bsla-no-advert AND bsla AND bsd-original-uc AND flex-2.5 AND (gpl-3.0 AND gpl-2.0 AND lgpl-3.0-plus WITH cygwin-exception-lgpl-3.0-plus AND other-copyleft AND other-permissive) AND x11-lucent AND amd-historical AND hp-1986 AND nilsson-historical AND newlib-historical AND bsd-simplified AND x11-hanson AND (lgpl-2.1-plus AND lgpl-2.0-plus) AND intel-osl-1993 AND hs-regexp AND (unicode AND lgpl-2.1-plus) |
| `libgcrypt20` | 1.10.1-3+deb12u1 | (lgpl-2.1-plus AND gpl-2.0-plus) AND (gpl-2.0-plus AND other-permissive AND public-domain AND fsf-unlimited-no-warranty AND (lgpl-2.1-plus AND gpl-2.0-plus) AND (lgpl-2.0-plus AND gpl-1.0-plus)) AND (lgpl-2.0-plus AND lgpl-2.1-plus AND gpl-1.0-plus) AND gpl-2.0-plus AND (other-permissive AND other-copyleft) AND bsd-new AND (bsd-new OR gpl-2.0) AND (bsd-new OR gpl-1.0-plus) AND x11-xconsortium AND (public-domain AND ocb-open-source-2013) AND ocb-open-source-2013 AND gpl-2.0 |
| `libgdbm6` | 1.23-3 | (gpl-3.0-plus AND gpl-2.0-plus) AND (gpl-3.0-plus AND gfdl-1.3-plus AND gpl-3.0 AND gpl-2.0-plus) |
| `libgmp10` | 2:6.2.1+dfsg1-1.1 | gfdl-1.1-plus AND (gpl-2.0-plus AND lgpl-3.0-plus AND (lgpl-3.0-plus OR gpl-2.0-plus)) AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND gpl-2.0-plus AND gpl-2.0 AND lgpl-3.0-plus AND lgpl-3.0) |
| `libgnutls30` | 3.7.9-2+deb12u7 | (lgpl-2.1-plus AND gpl-3.0-plus AND (lgpl-3.0-plus AND gpl-2.0-plus)) AND lgpl-2.1-plus AND (gpl-3.0-plus AND gfdl-1.1-plus) AND gfdl-1.3-plus AND (lgpl-2.0-plus AND lgpl-3.0 AND gpl-1.0-plus AND gpl-3.0 AND gfdl-1.3) AND (lgpl-2.1-plus AND (lgpl-3.0-plus OR gpl-2.0-plus)) AND (lgpl-2.0-plus AND gpl-3.0) AND (bsd-new OR gpl-1.0-plus) AND bsd-simplified AND public-domain AND isc AND cc0-1.0 AND mit AND apache-2.0 AND (lgpl-3.0-plus AND gpl-2.0-plus) AND (mit AND lgpl-2.1-plus) AND (lgpl-2.1-plus AND (lgpl-3.0-plus AND gpl-2.0-plus)) AND ((lgpl-3.0-plus AND gpl-2.0-plus) AND mit) AND (lgpl-2.1-plus AND (lgpl-3.0-plus AND gpl-2.0-plus) AND (lgpl-3.0-plus OR gpl-2.0-plus)) AND gpl-3.0-plus AND (gpl-3.0-plus AND lgpl-2.1-plus) AND bsd-new |
| `libgpg-error0` | 1.46-1 | lgpl-2.1-plus AND (lgpl-2.1-plus AND bsd-new) AND (lgpl-2.1-plus AND g10-permissive) AND g10-permissive AND (gpl-3.0-plus AND g10-permissive AND fsf-unlimited-no-warranty AND lgpl-2.1-plus AND bsd-new) |
| `libgssapi-krb5-2` | 1.20.1-2+deb12u5 | (bsd-simplified AND generic-export-compliance AND cc-by-sa-3.0) AND proprietary-license AND openvision AND mit-no-advert-export-control AND brian-gladman AND bsd-new AND mit AND bsd-simplified AND michigan-disclaimer AND fsf-unlimited-no-warranty AND openldap-2.8 AND bsd-2-clause-first-lines AND cmu-uc AND nrl-permission AND mit-old-style AND (bsd-simplified AND hpnd-export-us-acknowledgement) AND bsd-original-uc AND bsd-original AND isc AND other-permissive AND rsa-md4 AND rsa-md5 AND rsa-1990 AND mit-with-modification-obligations AND (bsd-simplified OR gpl-2.0-plus) AND unknown-license-reference |
| `libhogweed6` | 3.8.1-2 | (lgpl-3.0-plus AND gpl-2.0-plus AND ((gpl-2.0-plus OR gpl-3.0-plus) AND other-permissive AND public-domain)) AND lgpl-2.0 AND lgpl-2.0-plus AND (lgpl-3.0-plus AND gpl-2.0-plus) AND (lgpl-3.0-plus AND gpl-2.0-plus AND lgpl-2.0-plus) AND mit AND (lgpl-3.0-plus AND gpl-2.0-plus AND gpl-3.0-plus AND gpl-3.0-plus WITH tex-exception) AND (lgpl-3.0-plus AND gpl-2.0-plus AND gpl-2.0-plus WITH autoconf-simple-exception-2.0 AND gpl-3.0-plus AND autoconf-exception-3.0) AND public-domain AND gpl-2.0 AND (fsfap-no-warranty-disclaimer AND lgpl-3.0-plus AND gpl-2.0-plus AND mit) |
| `libidn2-0` | 2.3.3-1+b1 | (gpl-3.0-plus AND lgpl-3.0-plus AND gpl-2.0-plus) AND (gpl-3.0-plus AND unicode AND gpl-2.0-plus AND lgpl-3.0-plus) |
| `libk5crypto3` | 1.20.1-2+deb12u5 | (bsd-simplified AND generic-export-compliance AND cc-by-sa-3.0) AND proprietary-license AND openvision AND mit-no-advert-export-control AND brian-gladman AND bsd-new AND mit AND bsd-simplified AND michigan-disclaimer AND fsf-unlimited-no-warranty AND openldap-2.8 AND bsd-2-clause-first-lines AND cmu-uc AND nrl-permission AND mit-old-style AND (bsd-simplified AND hpnd-export-us-acknowledgement) AND bsd-original-uc AND bsd-original AND isc AND other-permissive AND rsa-md4 AND rsa-md5 AND rsa-1990 AND mit-with-modification-obligations AND (bsd-simplified OR gpl-2.0-plus) AND unknown-license-reference |
| `libkeyutils1` | 1.6.3-2 | (gpl-2.0-plus AND lgpl-2.0-plus) AND (lgpl-2.0-plus AND gpl-2.0-plus) |
| `libkrb5-3` | 1.20.1-2+deb12u5 | (bsd-simplified AND generic-export-compliance AND cc-by-sa-3.0) AND proprietary-license AND openvision AND mit-no-advert-export-control AND brian-gladman AND bsd-new AND mit AND bsd-simplified AND michigan-disclaimer AND fsf-unlimited-no-warranty AND openldap-2.8 AND bsd-2-clause-first-lines AND cmu-uc AND nrl-permission AND mit-old-style AND (bsd-simplified AND hpnd-export-us-acknowledgement) AND bsd-original-uc AND bsd-original AND isc AND other-permissive AND rsa-md4 AND rsa-md5 AND rsa-1990 AND mit-with-modification-obligations AND (bsd-simplified OR gpl-2.0-plus) AND unknown-license-reference |
| `libkrb5support0` | 1.20.1-2+deb12u5 | (bsd-simplified AND generic-export-compliance AND cc-by-sa-3.0) AND proprietary-license AND openvision AND mit-no-advert-export-control AND brian-gladman AND bsd-new AND mit AND bsd-simplified AND michigan-disclaimer AND fsf-unlimited-no-warranty AND openldap-2.8 AND bsd-2-clause-first-lines AND cmu-uc AND nrl-permission AND mit-old-style AND (bsd-simplified AND hpnd-export-us-acknowledgement) AND bsd-original-uc AND bsd-original AND isc AND other-permissive AND rsa-md4 AND rsa-md5 AND rsa-1990 AND mit-with-modification-obligations AND (bsd-simplified OR gpl-2.0-plus) AND unknown-license-reference |
| `libltdl7` | 2.4.7-7~deb12u1 | (gpl-2.0-plus AND gfdl-1.3-plus) AND (gpl-2.0-plus AND autoconf-simple-exception-2.0 AND gpl-2.0 AND gfdl-1.3-plus AND gfdl-1.2-plus) |
| `liblz4-1` | 1.9.4-1 | bsd-simplified AND gpl-2.0-plus AND (gpl-2.0-plus AND bsd-simplified) AND (bsd-simplified AND gpl-2.0-plus) |
| `liblzma5` | 5.4.1-1+deb12u2 | public-domain AND (public-domain AND lgpl-2.1-plus AND gpl-2.0-plus AND (public-domain AND gpl-2.0-plus AND gpl-3.0-plus)) AND ((other-permissive AND other-copyleft) AND public-domain-disclaimer AND (lgpl-2.1 AND gpl-2.0 AND gpl-3.0) AND public-domain) AND gpl-2.0-plus AND lgpl-2.1-plus AND other-permissive AND gpl-2.0 AND (unknown AND public-domain) AND fsf-unlimited AND (autoconf-exception-2.0 AND gpl-2.0) AND (lgpl-2.1-plus AND lgpl-2.0-plus AND lgpl-2.0 AND lgpl-2.1) AND (gpl-2.0 AND gpl-3.0 AND lgpl-2.1 AND other-copyleft AND public-domain AND lgpl-2.1-plus AND gpl-2.0-plus AND gpl-3.0-plus WITH autoconf-macro-exception AND other-permissive AND fsf-unlimited AND fsf-ap) |
| `libmd0` | 1.0.4-2 | bsd-new AND bsd-simplified AND isc AND beerware AND public-domain |
| `libmount1` | 2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `libncursesw6` | 6.4-4 | mit AND x11-xconsortium AND bsd-new AND x11-fsf |
| `libnettle8` | 3.8.1-2 | (lgpl-3.0-plus AND gpl-2.0-plus AND ((gpl-2.0-plus OR gpl-3.0-plus) AND other-permissive AND public-domain)) AND lgpl-2.0 AND lgpl-2.0-plus AND (lgpl-3.0-plus AND gpl-2.0-plus) AND (lgpl-3.0-plus AND gpl-2.0-plus AND lgpl-2.0-plus) AND mit AND (lgpl-3.0-plus AND gpl-2.0-plus AND gpl-3.0-plus AND gpl-3.0-plus WITH tex-exception) AND (lgpl-3.0-plus AND gpl-2.0-plus AND gpl-2.0-plus WITH autoconf-simple-exception-2.0 AND gpl-3.0-plus AND autoconf-exception-3.0) AND public-domain AND gpl-2.0 AND (fsfap-no-warranty-disclaimer AND lgpl-3.0-plus AND gpl-2.0-plus AND mit) |
| `libp11-kit0` | 0.24.1-2 | bsd-new AND (other-permissive AND fsf-unlimited-no-warranty AND bsd-new) AND mit AND isc AND ibm-dhcp AND (bsd-new AND lgpl-2.1-plus AND apache-2.0) |
| `libpam-modules` | 1.5.2-6+deb12u3 | (bsd-new AND gpl-1.0-plus AND (bsd-new OR lgpl-2.0-plus) AND gpl-2.0) AND (gpl-2.0-plus AND gpl-2.0 AND gpl-3.0 AND gpl-1.0-plus) AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND gpl-3.0) AND bsd-new AND (lgpl-2.0-plus AND lgpl-2.0) AND public-domain AND beerware |
| `libpam-modules-bin` | 1.5.2-6+deb12u3 | (bsd-new AND gpl-1.0-plus AND (bsd-new OR lgpl-2.0-plus) AND gpl-2.0) AND (gpl-2.0-plus AND gpl-2.0 AND gpl-3.0 AND gpl-1.0-plus) AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND gpl-3.0) AND bsd-new AND (lgpl-2.0-plus AND lgpl-2.0) AND public-domain AND beerware |
| `libpam-runtime` | 1.5.2-6+deb12u3 | (bsd-new AND gpl-1.0-plus AND (bsd-new OR lgpl-2.0-plus) AND gpl-2.0) AND (gpl-2.0-plus AND gpl-2.0 AND gpl-3.0 AND gpl-1.0-plus) AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND gpl-3.0) AND bsd-new AND (lgpl-2.0-plus AND lgpl-2.0) AND public-domain AND beerware |
| `libpam0g` | 1.5.2-6+deb12u3 | (bsd-new AND gpl-1.0-plus AND (bsd-new OR lgpl-2.0-plus) AND gpl-2.0) AND (gpl-2.0-plus AND gpl-2.0 AND gpl-3.0 AND gpl-1.0-plus) AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND gpl-3.0) AND bsd-new AND (lgpl-2.0-plus AND lgpl-2.0) AND public-domain AND beerware |
| `libpcre2-8-0` | 10.42-1+deb12u2 | bsd-new AND pcre2-exception AND x11-xconsortium AND public-domain AND bsd-simplified |
| `libreadline8` | 8.2-1.3 | gpl-3.0-plus AND (gpl-2.0-plus AND (gpl-2.0-plus AND gpl-3.0) AND lgpl-2.0-plus AND lgpl-2.1-plus) AND (gfdl-1.3-plus AND gfdl-1.1-plus AND isc AND markus-kuhn-license) AND ((gpl-2.0-plus AND gpl-3.0) AND gpl-3.0) |
| `libseccomp2` | 2.5.4-1+deb12u1 | lgpl-2.1 |
| `libselinux1` | 3.4-1+b6 | selinux-nsa-declaration-1.0 AND gpl-2.0 AND lgpl-2.1-plus |
| `libsemanage-common` | 3.4-1 | lgpl-2.1-plus AND gpl-2.0 |
| `libsemanage2` | 3.4-1+b5 | lgpl-2.1-plus AND gpl-2.0 |
| `libsepol2` | 3.4-2.1 | (lgpl-2.1-plus AND gpl-2.0 AND zlib) AND (gpl-2.0 AND gpl-1.0-plus AND other-copyleft) AND (gpl-2.0-plus AND gpl-2.0) |
| `libsmartcols1` | 2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `libsqlite3-0` | 3.40.1-2+deb12u2 | public-domain AND (gpl-2.0-plus AND (gpl-2.0 OR gpl-3.0) AND public-domain) |
| `libss2` | 1.47.0-2+b2 | (gpl-2.0 AND gpl-2.0-plus) AND gpl-2.0 AND (lgpl-2.0 AND gpl-1.0-plus AND lgpl-2.0-plus) AND lgpl-2.0 AND (gpl-2.0 AND bsd-new) AND apache-2.0 AND (lgpl-2.0 AND gpl-2.0) AND (gpl-2.0 AND lgpl-2.0) AND (gpl-2.0 AND apache-2.0 AND isc AND (isc OR gpl-2.0-plus)) AND (gpl-1.0-plus AND mit-with-modification-obligations) AND kazlib AND latex2e AND other-copyleft AND (gpl-2.0-plus AND gpl-2.0-plus WITH tex-exception AND apache-2.0 AND bsd-new AND bsd-3-clause-tso AND gpl-2.0 AND (gpl-2.0-plus AND gpl-3.0) AND lgpl-2.0) |
| `libssl3` | 3.0.22-1~deb12u2 | apache-2.0 AND openssl-ssleay AND (artistic-perl-1.0 OR gpl-1.0-plus) AND gpl-1.0-plus AND artistic-perl-1.0 |
| `libstdc++6` | 12.2.0-14+deb12u1 | gpl-3.0-plus WITH gcc-exception-3.1 AND bsd-new AND (uoi-ncsa AND mit) AND (mit AND gfdl-1.2 AND gcc-exception-3.1) AND lgpl-2.0-plus AND lgpl-2.1-plus AND sunpro AND gpl-2.0-plus AND (artistic-perl-1.0 OR gpl-1.0) AND zlib AND d-zlib AND gpl-3.0-plus AND gfdl-1.3-plus AND (lgpl-2.1-plus WITH gcc-exception-3.1 AND gpl-3.0-plus WITH gcc-exception-3.1) AND ((gpl-3.0 AND lgpl-2.1 AND lgpl-3.0) AND (lgpl-2.0 AND gpl-3.0) AND gpl-3.0-plus AND gnu-emacs-gpl-1988 AND (gpl-3.0 AND lgpl-2.1) AND (gpl-2.0-plus AND gpl-3.0-plus)) AND lgpl-2.1-plus WITH gcc-exception-3.1 AND (lgpl-2.0-plus AND gpl-1.0-plus) AND bsla-no-advert AND bsla AND bsd-original-uc AND flex-2.5 AND (gpl-3.0 AND gpl-2.0 AND lgpl-3.0-plus WITH cygwin-exception-lgpl-3.0-plus AND other-copyleft AND other-permissive) AND x11-lucent AND amd-historical AND hp-1986 AND nilsson-historical AND newlib-historical AND bsd-simplified AND x11-hanson AND (lgpl-2.1-plus AND lgpl-2.0-plus) AND intel-osl-1993 AND hs-regexp AND (unicode AND lgpl-2.1-plus) |
| `libsystemd0` | 252.39-1~deb12u2 | lgpl-2.1-plus AND cc0-1.0 AND (gpl-2.0 AND linux-syscall-exception-gpl AND mit) AND (public-domain AND public-domain-disclaimer) AND gpl-2.0-plus AND (lgpl-2.1-plus AND mit AND gpl-2.0 AND linux-syscall-exception-gpl AND gpl-2.0 WITH linux-syscall-exception-gpl AND gpl-2.0-plus AND cc0-1.0) |
| `libtasn1-6` | 4.19.0-2+deb12u1 | (lgpl-2.1-plus AND gpl-3.0-plus) AND lgpl-2.1-plus AND ((gpl-3.0-plus AND gfdl-1.3-plus) AND gfdl-1.3) |
| `libtinfo6` | 6.4-4 | mit AND x11-xconsortium AND bsd-new AND x11-fsf |
| `libudev1` | 252.39-1~deb12u2 | lgpl-2.1-plus AND cc0-1.0 AND (gpl-2.0 AND linux-syscall-exception-gpl AND mit) AND (public-domain AND public-domain-disclaimer) AND gpl-2.0-plus AND (lgpl-2.1-plus AND mit AND gpl-2.0 AND linux-syscall-exception-gpl AND gpl-2.0 WITH linux-syscall-exception-gpl AND gpl-2.0-plus AND cc0-1.0) |
| `libunistring2` | 1.0-2 | (lgpl-3.0-plus AND gpl-2.0-plus) AND (fsf-unlimited AND gpl-3.0-plus AND gfdl-1.2-plus AND gpl-2.0-plus) AND (gpl-2.0-plus AND gpl-1.0-plus WITH autoconf-simple-exception-2.0) AND (gpl-2.0-plus AND x11-xconsortium AND mit) AND (gpl-3.0-plus AND lgpl-3.0-plus AND gpl-2.0-plus AND gfdl-1.2-plus AND mit AND x11-xconsortium) |
| `libuuid1` | 2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `libxxhash0` | 0.8.1-1 | (bsd-new AND gpl-1.0-plus AND bsd-simplified AND gpl-2.0) AND (gpl-2.0 AND bsd-simplified AND gpl-2.0-plus) |
| `libzstd1` | 1.5.4+dfsg2-5+deb12u1 | (bsd-new AND gpl-2.0) AND (zlib AND mit AND bsd-new AND gpl-2.0) AND (mit AND gpl-2.0 AND bsd-new) |
| `login` | 1:4.13.1+dfsg1-0+deb12u1 | bsd-original AND bsd-new AND gpl-1.0 AND gpl-2.0-plus AND (gpl-2.0-plus AND bsd-new) AND (gpl-2.0-plus AND public-domain) AND (public-domain AND gpl-2.0-plus) AND (gpl-2.0-plus AND bsd-new AND gpl-1.0-plus AND gpl-1.0) |
| `logsave` | 1.47.0-2+b2 | (gpl-2.0 AND gpl-2.0-plus) AND gpl-2.0 AND (lgpl-2.0 AND gpl-1.0-plus AND lgpl-2.0-plus) AND lgpl-2.0 AND (gpl-2.0 AND bsd-new) AND apache-2.0 AND (lgpl-2.0 AND gpl-2.0) AND (gpl-2.0 AND lgpl-2.0) AND (gpl-2.0 AND apache-2.0 AND isc AND (isc OR gpl-2.0-plus)) AND (gpl-1.0-plus AND mit-with-modification-obligations) AND kazlib AND latex2e AND other-copyleft AND (gpl-2.0-plus AND gpl-2.0-plus WITH tex-exception AND apache-2.0 AND bsd-new AND bsd-3-clause-tso AND gpl-2.0 AND (gpl-2.0-plus AND gpl-3.0) AND lgpl-2.0) |
| `mawk` | 1.3.4.20200120-3.1 | gpl-2.0 AND (gpl-2.0 AND x11-xconsortium AND public-domain AND cc-by-3.0) |
| `mount` | 2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `ncurses-base` | 6.4-4 | mit AND x11-xconsortium AND bsd-new AND x11-fsf |
| `ncurses-bin` | 6.4-4 | mit AND x11-xconsortium AND bsd-new AND x11-fsf |
| `netbase` | 6.4 | gpl-2.0 |
| `openssl` | 3.0.22-1~deb12u2 | apache-2.0 AND openssl-ssleay AND (artistic-perl-1.0 OR gpl-1.0-plus) AND gpl-1.0-plus AND artistic-perl-1.0 |
| `passwd` | 1:4.13.1+dfsg1-0+deb12u1 | bsd-original AND bsd-new AND gpl-1.0 AND gpl-2.0-plus AND (gpl-2.0-plus AND bsd-new) AND (gpl-2.0-plus AND public-domain) AND (public-domain AND gpl-2.0-plus) AND (gpl-2.0-plus AND bsd-new AND gpl-1.0-plus AND gpl-1.0) |
| `perl-base` | 5.36.0-7+deb12u4 | (gpl-1.0-plus OR artistic-perl-1.0) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus)) AND mit AND (artistic-perl-1.0 OR gpl-1.0-plus) AND gpl-3.0-plus AND unicode AND (gpl-1.0-plus AND (gpl-1.0-plus OR artistic-perl-1.0)) AND (gpl-1.0-plus AND (gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-1.0-plus OR artistic-1.0)) AND zlib AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-1.0-plus OR artistic-1.0)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-1.0-plus OR artistic-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND artistic-2.0) AND ((gpl-2.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-2.0-plus)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND (gpl-1.0-plus OR artistic-1.0)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (gpl-2.0 OR bsd-new) AND (gpl-1.0-plus OR artistic-1.0)) AND (barr-tex AND (gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND gpl-2.0-plus WITH libtool-exception-2.0 AND artistic-1.0) AND (mit AND (gpl-1.0-plus OR artistic-perl-1.0) AND (mit OR gpl-1.0-plus OR artistic-perl-1.0)) AND (mit AND (gpl-1.0-plus OR artistic-perl-1.0) AND (mit OR artistic-perl-1.0 OR gpl-1.0-plus)) AND metamail AND (artistic-perl-1.0 AND public-domain AND (artistic-2.0 AND public-domain-disclaimer)) AND bsd-new AND (mit AND (gpl-1.0-plus OR artistic-perl-1.0)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND public-domain) AND (public-domain AND cc0-1.0) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND bsd-original AND bsd-new) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND bsd-new AND ((artistic-perl-1.0 OR gpl-1.0-plus) AND bsd-new)) AND (artistic-perl-1.0 AND artistic-1.0) AND (artistic-perl-1.0 AND public-domain) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-2.0 AND public-domain-disclaimer)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND gpl-1.0-plus AND other-copyleft) AND (artistic-perl-1.0 OR artistic-dist-1.0 OR gpl-1.0-plus) AND artistic-dist-1.0 AND (artistic-perl-1.0 AND (gpl-1.0-plus OR artistic-perl-1.0)) AND (artistic-dist-1.0 OR gpl-1.0-plus) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND mit)) AND ((gpl-1.0-plus OR artistic-perl-1.0) AND (artistic-perl-1.0 OR gpl-1.0-plus) AND lgpl-2.1 AND gpl-1.0-plus AND gpl-2.0-plus AND gpl-2.0 AND artistic-perl-1.0 AND artistic-2.0 AND bzip2-libbzip-2010) AND (zlib AND mit AND bsd-new AND bsd-original AND unicode AND regexp AND ttwl AND gpl-1.0-plus AND other-copyleft AND public-domain) AND public-domain AND (public-domain AND gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND paul-hsieh-derivative) AND (bsd-x11 AND cc0-1.0 AND fsf-ap AND artistic-dist-1.0) |
| `readline-common` | 8.2-1.3 | gpl-3.0-plus AND (gpl-2.0-plus AND (gpl-2.0-plus AND gpl-3.0) AND lgpl-2.0-plus AND lgpl-2.1-plus) AND (gfdl-1.3-plus AND gfdl-1.1-plus AND isc AND markus-kuhn-license) AND ((gpl-2.0-plus AND gpl-3.0) AND gpl-3.0) |
| `sed` | 4.9-1+deb12u1 | (gpl-3.0-plus AND x11-xconsortium AND public-domain AND gfdl-1.3-plus AND gfdl-1.3) AND (gpl-3.0-plus AND isc) AND (bsd-original-uc AND bsd-simplified) AND (bsd-new AND boost-1.0) AND pcre |
| `sysvinit-utils` | 3.06-4 | gpl-2.0-plus AND (gpl-2.0-plus AND gpl-3.0) AND (gpl-2.0 AND gpl-2.0-plus AND gpl-1.0-plus AND gpl-3.0) |
| `tar` | 1.34+dfsg-1.2+deb12u1 | (gpl-3.0-plus AND gpl-3.0) AND (gpl-3.0-plus AND gpl-3.0-plus WITH bison-exception-2.2 AND (gpl-2.0-plus AND gpl-3.0)) AND lgpl-3.0-plus AND (gpl-2.0-plus AND gpl-2.0) |
| `tzdata` | 2026f-0+deb12u1 | public-domain |
| `usr-is-merged` | 37~deb12u1 | gpl-2.0-plus |
| `util-linux` | 2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `util-linux-extra` | 2.38.1-5+deb12u4 | (gpl-2.0-plus AND gpl-2.0) AND gpl-2.0 AND (gpl-3.0-plus AND gpl-2.0) AND public-domain AND (bsd-original AND mit AND bsd-new) AND bsd-new AND (bsd-new AND lgpl-2.0-plus) AND lgpl-2.0-plus AND (lgpl-2.0-plus AND lgpl-2.1-plus) AND lgpl-2.1-plus AND (lgpl-2.1-plus AND lgpl-3.0-plus) AND gpl-2.0-plus AND (gpl-2.0-plus AND public-domain AND gpl-2.0 AND gpl-3.0-plus AND bsd-new AND bsd-original AND bsd-original-uc AND bsla AND lgpl-2.0-plus AND lgpl-2.1-plus AND lgpl-3.0-plus AND mit) |
| `zlib1g` | 1:1.2.13.dfsg-1+deb12u1 | zlib |

## The packages of Python

Folders with `.dist-info`: 41 in `product/backend/.venv/lib/python3.13/site-packages`, and one,
`pip`, in `usr/local/lib/python3.13/site-packages`. There is no other place.

**The wheel of each package.** `S/scripts/every_wheel_with_pylock.py` is a copy of `wheel_sizes_with_pylock.py`, the script of the
session of the night. The note `what_the_question_of_step_3_rests_on.md` has the whole text of that script, under "The sizes of the wheels". One line differs, so
that the copy prints every wheel:

```diff
83c83
<     for file, size in sorted(different.items(), key=lambda item: -item[1]):
---
>     for file, size in sorted(wheels.items()):
```

```sh
uv run --no-sync --project W/backend python S/scripts/every_wheel_with_pylock.py W/backend linux-x86-64-glibc-2.36 no-dev list > S/lists/wheels_selected.txt
```

It gave 41 wheels. `parse_wheel_filename` of the library `packaging` read the tags in their names. They
were held against the lines `Tag:` in the file
`WHEEL` of each package: 47 lines on both sides, and `diff` shows none. So each installed
package comes from the wheel that the lock file gives for this platform.

"Metadata" is the field `License-Expression`, or `License`, or the classifier. "License files"
gives what the scan found, with the keys of the tool. "Compiled" counts the compiled
files, and "Parts" the lists of parts in the folder `sboms`.

| Package | Version | Wheel | Metadata | License files | Compiled | Parts |
|---|---|---|---|---|---|---|
| `annotated-doc` | 0.0.7 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `annotated-types` | 0.8.0 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `anyio` | 4.16.0 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `argon2-cffi-bindings` | 26.2.0 | `cp310-abi3-manylinux_2_26_x86_64.manylinux_2_28_x86_64` | MIT | `LICENSE`: mit | 1 | 0 |
| `argon2-cffi` | 25.1.0 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `azure-core` | 1.41.0 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `azure-identity` | 1.27.1 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `certifi` | 2026.11.20 | `py3-none-any` | MPL-2.0 | `LICENSE`: mpl-2.0 | 0 | 0 |
| `cffi` | 2.1.1 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64` | MIT-0 | `LICENSE`: mit-0 | 1 | 0 |
| `charset-normalizer` | 3.5.3 | `cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64` | MIT | `LICENSE`: mit | 2 | 0 |
| `click` | 8.5.1 | `py3-none-any` | BSD-3-Clause | `LICENSE.txt`: bsd-new | 0 | 0 |
| `cryptography` | 50.0.2 | `cp311-abi3-manylinux_2_34_x86_64` | Apache-2.0 OR BSD-3-Clause | `LICENSE`: bsd-new OR apache-2.0; `LICENSE.APACHE`: apache-2.0; `LICENSE.BSD`: bsd-new | 1 | 2 |
| `fastapi` | 0.165.0 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `h11` | 0.16.0 | `py3-none-any` | MIT | `LICENSE.txt`: mit | 0 | 0 |
| `httpcore` | 1.0.9 | `py3-none-any` | BSD-3-Clause | `LICENSE.md`: bsd-new | 0 | 0 |
| `httpx` | 0.28.1 | `py3-none-any` | BSD-3-Clause | `LICENSE.md`: bsd-new | 0 | 0 |
| `idna` | 3.20 | `py3-none-any` | BSD-3-Clause | `LICENSE.md`: bsd-new | 0 | 0 |
| `microsoft-copilot-sdk` | 2.0.16 | `py3-none-any` | MIT | **none** | 0 | 0 |
| `msal-extensions` | 1.3.1 | `py3-none-any` | MIT License | `LICENSE`: mit | 0 | 0 |
| `msal` | 1.39.0 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `mssql-python-odbc` | 18.6.2.2 | `py3-none-manylinux_2_28_x86_64` | Other/Proprietary License | terms of Microsoft, see below | 9 | 0 |
| `mssql-python-rs` | 0.5.0 | `cp310-abi3-manylinux_2_34_x86_64` | MIT | **none** | 2 | 1 |
| `mssql-python` | 1.19.0 | `cp313-cp313-manylinux_2_28_x86_64` | none named | `LICENSE`: mit AND proprietary-license | 4 | 0 |
| `opentelemetry-api` | 1.45.2 | `py3-none-any` | Apache-2.0 | `LICENSE`: apache-2.0 | 0 | 0 |
| `pwdlib` | 0.4.2 | `py3-none-any` | MIT License | `LICENSE`: mit | 0 | 0 |
| `pycparser` | 3.12 | `py3-none-any` | BSD-3-Clause | `LICENSE`: bsd-new | 0 | 0 |
| `pydantic-settings` | 2.16.3 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `pydantic_core` | 2.50.5 | `cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64` | MIT | `LICENSE`: mit | 1 | 1 |
| `pydantic` | 2.14.4 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `PyJWT` | 2.15.1 | `py3-none-any` | MIT | `AUTHORS.rst`: no text found; `LICENSE`: mit | 0 | 0 |
| `python-dateutil` | 4.0.0 | `py3-none-any` | BSD-3-Clause | `AUTHORS.md`: (bsd-new AND unknown-license-reference AND apache-2.0) AND (unknown-license-reference AND (apache-2.0 AND vim)); `LICENSE`: apache-2.0 AND (bsd-new AND apache-2.0) | 0 | 0 |
| `python-dotenv` | 1.2.4 | `py3-none-any` | BSD-3-Clause | `LICENSE`: bsd-new | 0 | 0 |
| `python-multipart` | 0.0.34 | `py3-none-any` | Apache-2.0 | `LICENSE.txt`: apache-2.0 | 0 | 0 |
| `requests` | 2.34.2 | `py3-none-any` | Apache-2.0 | `LICENSE`: apache-2.0; `NOTICE`: no text found | 0 | 0 |
| `secure` | 2.0.2 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `starlette` | 1.10.0 | `py3-none-any` | BSD-3-Clause | `LICENSE.md`: bsd-new | 0 | 0 |
| `typing-inspection` | 0.4.5 | `py3-none-any` | MIT | `LICENSE`: mit | 0 | 0 |
| `typing_extensions` | 4.16.0 | `py3-none-any` | PSF-2.0 | `LICENSE`: python AND gpl-1.0-plus AND (python AND bsd-new) AND (python AND bsd-new AND bsd-zero) | 0 | 0 |
| `tzdata` | 2026.6 | `py2.py3-none-any` | Apache-2.0 | `LICENSE`: apache-2.0; `LICENSE_APACHE`: apache-2.0 | 0 | 0 |
| `urllib3` | 2.8.0 | `py3-none-any` | MIT | `LICENSE.txt`: mit | 0 | 0 |
| `uvicorn` | 0.54.0 | `py3-none-any` | BSD-3-Clause | `LICENSE.md`: bsd-new | 0 | 0 |

No package has a folder `<name>.libs`.

### The packages that are not plain

- **`mssql-python-odbc`. For the owner.** Its metadata says "Other/Proprietary License". Five files
  hold terms of Microsoft: the terms of the ODBC Driver 18 four times, and the terms of "Visual
  Studio 2017 Tools, Add-ons and Extensions" one time. The keys of the tool for them, such as
  `ms-edge-devtools-2022`, are names of similar texts and not the right ones. The first section
  of the driver's terms allows to install and use copies "to develop and test your applications".
  The copy in `.dist-info` and the three copies in `libs/` differ in one line: the first gives an
  address for the list REDIST. The file `libs/LICENSING` speaks only of files for Windows, and
  those are not in this wheel. The owner agreed to the terms of the driver on 2026-12-06: see
  `docs/sources.md`.
  Section 4 of the terms also says what the taker may not do. By 4 b: "reverse engineer, decompile or disassemble the software". By 4 e: share, publish, distribute or lend it,
  but for the code that may be passed on; offer it "as a stand-alone hosted solution for others to use"; or transfer it or the agreement to a third party. `researcher` recorded 4 b and the first part of 4 e, `reviewer` read 4 b, and `implementer` read section 4 after that. The second read of `reviewer` named the last two parts of 4 e, and the main agent read them on 2026-12-30, in line 50 of the file `MICROSOFT_ODBC_DRIVER_FOR_SQL_SERVER_LICENSE.txt` in the folder `.dist-info` of the package.
- **`secure`. For the owner.** 12 files in `secure/headers/` say that a text of the MDN Web Docs in
  them is under CC-BY-SA 2.5.
- **`typing_extensions`.** Its license file holds the whole stack of the terms of Python, with the
  older agreements of BeOpen, CNRI and CWI.
- **`uvicorn/_compat.py`** and **`urllib3/util/ssl_match_hostname.py`** say that code in them comes from
  Python and is under the license of the PSF.
- **`tzdata`.** Six tables say that they are in the public domain.
- **`microsoft-copilot-sdk`.** No license file. The scan found no license in any of its files. Its
  `METADATA` has the line "License-Expression: MIT", and the tool gives nothing for it. **So ScanCode
  Toolkit 33.0.0 missed this field here.** The column "Metadata" does not rest on the tool: it was taken
  from the files with `grep`.
- **`cffi`.** `strings` shows inner names of `libffi`, such as `ffi_call_unix64`, in `_cffi_backend`. So `libffi` is
  built in, by inference. The license file of `cffi` does not name it. **For the owner.**
- **`requests/utils.py`** says three times "From mitsuhiko/werkzeug (used with permission)", at
  lines 407, 439 and 474. The copy in `pip` says the same.

### The libraries with no license file

The task began with four libraries in the install for macOS. In the wheels for Linux it is again
four files:

| File | Package | What the files say |
|---|---|---|
| `mssql_python_odbc/libs/linux/debian_ubuntu/x86_64/lib/libodbcinst.so.2` | `mssql-python-odbc` | The terms of the ODBC driver lie next to it and do not name it. The readme speaks of "supporting runtime libraries". `strings` shows `odbcinst.ini` and `libltdl.so.7` |
| the same in `rhel` | the same | the same, and `libodbcinst.so.2.0.0-2.3.11-1.rh.x86_64.debug` |
| the same in `suse` | the same | the same, and `/etc/unixODBC` |
| `mssql_py_core/libs/linux/glibc/x86_64/lib/mssqlodbc.so` | `mssql-python-rs` | The metadata names MIT for the package. No license file. The list of parts of the package does not say which file it is for |

- That `libodbcinst` is a part of unixODBC, under the LGPL, is my own knowledge. No file in the
  image names terms for it. **For the owner.**
- `libodbc` and `libltdl`, which the package for macOS bundles, are not in the wheel for Linux.
  `libltdl` comes from Debian here, as the package `libltdl7`.
- `libmsodbcsql-18.6.so.2.1` and `msodbcsqlr18.rll`, three copies each, are the driver itself.
  `file` and `strings` looked at the compiled files of the wheels. No file was taken apart.

### The lists of parts

| List | Parts | Terms that are not only MIT, Apache-2.0 or BSD, or a choice with one of them |
|---|---|---|
| `cryptography`: `cryptography-rust.cyclonedx.json` | 39 | `target-lexicon`: Apache-2.0 with the LLVM exception. `unicode-ident`: with Unicode-3.0 |
| `cryptography`: `sbom.json` | 1 | OpenSSL 4.0.3, with no terms named |
| `pydantic_core`: `pydantic-core.cyclonedx.json` | 101 | 19 parts under Unicode-3.0. `unicode-ident`: with Unicode-DFS-2016. `target-lexicon`: Apache-2.0 with the LLVM exception. `foldhash`: Zlib |
| `mssql-python-rs`: `mssql-py-core.cyclonedx.json` | 250 | `tiny-keccak`: CC0-1.0. `target-lexicon`: Apache-2.0 with the LLVM exception. `unicode-ident`: with Unicode-3.0 |

- Choices with a license that the list does not have: `r-efi` (LGPL-2.1-or-later), `self_cell`
  (GPL-2.0-only) and `ryu` (BSL-1.0). Each also offers Apache-2.0.
- **OpenSSL is built into `cryptography`**: `strings` shows "OpenSSL 4.0.3 29 Sep 2026" in
  `_rust.abi3.so`. No file of the package names terms for it. **For the owner.**
- The scan did not see all of this. It names `unicode-dfs-2016` and not `unicode-v3`, for which
  the lists have 21 entries. `jq` read the lists whole.

## Python itself and `pip`

**Python 3.13.18** is built from source in the base image, and no record of a package names
it. `usr/local/lib/python3.13/LICENSE.txt` has 277 lines: the license of the PSF, and the older
agreements of BeOpen, CNRI and CWI. The key of the tool for this stack is `python`. The table
of the list has `psf-2.0` and `cnri-python-1.6`, and not `python`, so each such file is a finding.

104 files of Python have a finding:

- 49 with `python`, most from a line such as "Licensed to PSF under a Contributor Agreement".
  Files of `pip` are not in this number.
- 14 files of `_pyrepl` with `cmu-uc`, one with `other-permissive` and one with `x11-keith-packard`.
  All have a notice of Michael Hudson-Doyle or others that allows use for any purpose.
- `platform.py` (eGenix.com), `trace.py`, `http/cookies.py`, three files of `logging`, and six
  files with a notice of Secret Labs have texts of their own.
- `urllib/robotparser.py` offers a choice: GPL version 2, or the license of the PSF for Python 2.2.
- 20 files with `warranty-disclaimer`, most from a line in `encodings/`.
- `_pydatetime.py` 1206, `encodings/hp_roman8.py` 8 and `unittest/__init__.py` 3 say "used with permission".

**Parts built into Python, with no terms in the image.** `strings` shows `expat_2.9.0` in
`pyexpat` and the names of files of `libmpdec` in `_decimal`. `LICENSE.txt` names neither.
There may be more such parts: nobody looked for a full list. **For the owner.**

**`pip` 26.2.2** is there two times: installed, and as a wheel in `ensurepip/_bundled/`. The wheel
was unpacked and held against the installed files by their hashes. The installed copy has two more
files, `INSTALLER` and `REQUESTED`, another `RECORD`, and lacks two test files of `certifi`. All other files are the
same. So the wheel was not scanned.

The copies of other packages in `pip/_vendor`, with the versions of `vendor.txt`. Each has a
license file:

| Package | Version | Terms by the scan of the license file | Terms in other files |
|---|---|---|---|
| `CacheControl` | 0.14.4 | Apache-2.0 | |
| `certifi` | 2026.10.19 | MPL-2.0 | |
| `distlib` | 0.4.2 | `python` | `python` |
| `distro` | 1.9.0 | Apache-2.0 | |
| `idna` | 3.18 | BSD-3-Clause | |
| `msgpack` | 1.1.2 | Apache-2.0 | |
| `packaging` | 26.2 | Apache-2.0 and BSD-2-Clause | BSD-3-Clause or Apache-2.0 |
| `pkg_resources`, of `setuptools` | 70.3.0 | MIT | |
| `platformdirs` | 4.10.0 | MIT | |
| `pygments` | 2.20.0 | BSD-2-Clause | BSD-3-Clause |
| `pyproject-hooks` | 1.2.0 | MIT | |
| `requests` | 2.34.2 | Apache-2.0 | |
| `resolvelib` | 1.2.1 | ISC | |
| `rich` | 14.2.0 | MIT | |
| `tomli` | 2.4.1 | MIT | `python`: four files say "Licensed to PSF" |
| `tomli-w` | 1.2.0 | MIT | |
| `truststore` | 0.10.4 | MIT | |
| `urllib3` | 2.7.0 | MIT | `python` in `ssl_match_hostname.py` |

`distlib` also holds six programs for Windows (`t32.exe`, `t64.exe`, `w64-arm.exe` and others). No
file names terms for them apart from those of `distlib`.

## The page

Built on macOS from the same commit, in the way of the note of step 1:

```sh
W/frontend/node_modules/.bin/vite build W/frontend --outDir S/page/macos
diff -r I/product/page S/page/macos
```

`diff` shows nothing, and `shasum -a 256` gives the same three hashes on both sides. They are also
the hashes of the note of step 1:

| File | SHA-256 |
|---|---|
| `index.html` | `d93df5411ba10ea2118865f647e8fbc4889af27d8eba4bfb400bb334327106da` |
| `assets/index-QKemsWiJ.js` | `910cb5a059b1b0edcf7acfe46e4070794f44a3e462edad1f9dfe8f895e89947b` |
| `assets/index-DaJv5Vau.css` | `ccbe57bd9bfa7cc8a1bbeb86ed56db2731ba8308440693a2e21f21b447647b36` |

The stage `page` of the `Dockerfile` runs on the CPU of the computer that builds. So this page was
built on Linux on ARM, and not on x86-64. On GitHub or on another computer it can be x86-64.
So what step 1 says of the page holds for this image.

## The files that no package owns

`for_packages` is filled, but it is not enough. It is empty in 2,948 files, and 338 of these are
in the lists of `dpkg`. Two reasons:

- 264 are named as `/lib/...`, `/bin/...` or `/sbin/...` in the lists of `dpkg` and lie under `/usr`. The
  tool compares the paths as they are, and does not follow the links.
- 74 are settings, such as `/etc/pam.d/login`. By its code, `packagedcode/debian.py`, the tool takes each
  line of a list for a hash and a path. A line of a file `.list` has only the path, so the tool gets
  no path from it. It then knows only the files in `.md5sums`, and those leave out the
  settings.

So the records were taken: the files `var/lib/dpkg/info/*.list`, brought to the form with `/usr`, and the
files `RECORD` of the 42 packages of Python, which `importlib.metadata` of Python reads. `comm` held them against the list of all 8,398 files. **2,934
files are in no record.**

The first pass read the files `RECORD` with `sed`. The list of the 2,934 files is the same, byte for byte. One thing
differs: `sed` gave all 2,915 names that the records hold, and `importlib.metadata` gives only the 2,507 whose file is
there. The 408 others are all of `pip`: 406 files `.pyc` and the two test files of `certifi`.

The groups:

| Group | Files | What it is |
|---|---|---|
| `usr/local`, without compiled Python | 1,039 | Python itself, with its own readme in `site-packages`, and the wheel of `pip` |
| `product/backend/.venv`, `.pyc` | 1,010 | Compiled at the build, because `UV_COMPILE_BYTECODE=1`. No `RECORD` names them |
| `var/lib/dpkg` | 515 | The records of `dpkg` |
| `usr/local`, `.pyc` | 161 | Compiled files of Python itself |
| `product/copilot-runtime` | 82 | The runtime of the SDK, not read. See below |
| `var`, all other | 36 | Records of `apt`, `debconf`, `systemd` and PAM, and logs |
| `etc` | 41 | Settings that were written when packages were installed or when the image was built: users, groups, the bundle of certificates and others |
| `product/backend/app` | 18 | The code of the product |
| `product/backend/.venv`, all other | 14 | What uv writes: the scripts `activate`, `pyvenv.cfg`, a lock |
| `product/backend`, `product/page` | 6 | The lock file and two settings of the backend, and the page |
| `root`, `home/product` | 7 | Settings of the shell, and two small files that the build of Python left |
| `tmp`, `dev`, `usr/sbin/policy-rc.d`, `.dockerenv` | 4 | A lock of uv, and files of Docker and of the base image |

One file is counted here and belongs to a package: the certificate "NetLock Arany" of
`ca-certificates`. macOS writes the accents of its name in another way. With it the sum is
2,934.

**The findings in these files: 113.** 104 are in Python itself, as above. The others: the
license names in the records of `dpkg` (7), `etc/motd`, where the tool sees the WTFPL in a
sentence with a score of 15, and one `.pyc` file of `requests`. The full list is
`S/lists/findings_of_no_package.tsv`.

**Files that the tool could not read, in these groups:**

- 82 compiled files of Python: 78 modules in `lib-dynload`, `libpython3.13.so.1.0`, `libpython3.so`,
  `bin/python3.13` and `config-3.13-x86_64-linux-gnu/python.o`. The tool looks at the
  text inside such a file and sees little. The names of the 78 are below.
- 1,171 files `.pyc`. The tool finds a text of a license in 31 of them.
- 14 pictures of `idlelib`, the wheel of `pip`, `var/log/apt/eipp.log.xz`, `etc/ld.so.cache` and
  `var/cache/ldconfig/aux-cache`.

The 78 modules in `usr/local/lib/python3.13/lib-dynload`. Each name goes on with `.cpython-313-x86_64-linux-gnu.so`:

`_asyncio`, `_bisect`, `_blake2`, `_bz2`, `_codecs_cn`, `_codecs_hk`, `_codecs_iso2022`, `_codecs_jp`, `_codecs_kr`, `_codecs_tw`, `_contextvars`, `_csv`, `_ctypes`, `_ctypes_test`, `_curses`, `_curses_panel`, `_datetime`, `_dbm`, `_decimal`, `_elementtree`, `_gdbm`, `_hashlib`, `_heapq`, `_interpchannels`, `_interpqueues`, `_interpreters`, `_json`, `_lsprof`, `_lzma`, `_md5`, `_multibytecodec`, `_multiprocessing`, `_opcode`, `_pickle`, `_posixshmem`, `_posixsubprocess`, `_queue`, `_random`, `_sha1`, `_sha2`, `_sha3`, `_socket`, `_sqlite3`, `_ssl`, `_statistics`, `_struct`, `_testbuffer`, `_testcapi`, `_testclinic`, `_testclinic_limited`, `_testexternalinspection`, `_testimportmultiple`, `_testinternalcapi`, `_testlimitedcapi`, `_testmultiphase`, `_testsinglephase`, `_tkinter`, `_uuid`, `_xxtestfuzz`, `_zoneinfo`, `array`, `binascii`, `cmath`, `fcntl`, `grp`, `math`, `mmap`, `pyexpat`, `readline`, `resource`, `select`, `syslog`, `termios`, `unicodedata`, `xxlimited`, `xxlimited_35`, `xxsubtype`, `zlib`.

```sh
LC_ALL=C comm -12 S/lists/compiled_files.txt S/lists/no_package_by_metadata.txt > S/lists/compiled_of_no_package.txt
grep '/lib-dynload/' S/lists/compiled_of_no_package.txt | sed -E 's#.*/##; s#[.]cpython-313-x86_64-linux-gnu[.]so$##'
```

**The runtime of the SDK.** Only the names and sizes were listed, in `S/lists/runtime_files.tsv`.
Next to `runtime.node` (192 MB) the folder holds the programs `copilot`, `copilot-launcher`,
`copilot-runtime`, `rg` (ripgrep), `tgrep`, `myna`, `computer-use-mcp` and `copilot-computer-use`; scripts of
two plugins, `autoimprove` and `browser-use`, one of them 1.1 MB; and texts for the agent. It also holds `Unicode.LICENSE.txt`. No
other name in the folder points to a license. The rule of this task is that only the license
file of the runtime is read, so none of this was opened. **For the owner:** `LICENSE.md` does
not name these parts.

## The old image for ARM against the old image for x86-64

| What | Result |
|---|---|
| Packages of Debian | 103 in both, the same names and versions |
| Packages of Python | 42 in both with `pip`, the same names and versions |
| Copyright and license files | 208 on ARM and 209 on x86-64. Each file at the same path is the same. The terms of the ODBC driver lie in other folders, with the same hash |
| Paths | 1,750 only on x86-64 and 1,734 only on ARM. With the name of the CPU taken out of the path, 29 and 13 are left |
| Files with the same path and other content | 1,570: 1,170 `.pyc`, 323 compiled files, and 77 others |

The 42 paths that are left:

- `mssql_python`: x86-64 has four modules `ddbc_bindings`, for Python 3.10 to 3.13. ARM has only
  the one for 3.13.
- `mssql_python_odbc`: x86-64 has a folder `suse` with a third copy of the driver and of `libodbcinst`.
  ARM has only `debian_ubuntu` and `rhel`.
- The runtime: the same programs in folders with other names. On ARM the list shows `rg` and `tgrep`
  two times.
- The C library: `ld-linux` has another name and place, and `libmvec` is only on x86-64.
- `usr/bin/i386` and `usr/bin/x86_64`, two names of a program of `util-linux`, and `root/.cache/rosetta`,
  only on x86-64.

The 77 others are records and logs, files `RECORD` and `WHEEL`, the four lists of parts, and
settings with the name of the CPU. The four lists of parts name the same parts, versions and
terms on both: `jq` and `diff` show no line.

**What was read for ARM.** No copyright file and no license file differs, and no library
is only in the image for ARM. So there is nothing more to read. For ARM three libraries have no license
file: two copies of `libodbcinst.so.2`, and `mssqlodbc.so`.

## The new image against the old image for x86-64

| What | Result | Reason |
|---|---|---|
| Packages of Debian | the same 103 in the same versions | The layer of `apt-get` is the same one, from the cache |
| Packages of Python | the same 42 in the same versions | The lock file gained only packages of the group `dev` |
| Copyright and license files | the same 209 | As above |
| Paths | 6 only in the new image, 2 only in the old one | Four new files of the backend's code. The script and the style sheet of the page have new names, because the page changed |
| Files with the same path and other content | 1,019: 1,010 `.pyc`, and 9 others | A `.pyc` file holds the time of its source file, by my own knowledge. The 9: five files of the backend's code, `uv.lock`, `pyproject.toml`, `index.html` and `etc/shadow`, which holds a date |

**So the result for ARM holds for the packages of Python of today's lock file.** For the packages of
Debian it holds for those of 2026-12-24, as the new image does. Whether Debian has newer ones
is not shown.

## The lists for `researcher`

Nothing here is judged. These are the lists as the tools gave them. What `researcher` read of them, and how the
places were chosen, is under "What `researcher` read itself". Each line of the first list has the file, the lines, the score and the
beginning of the text.

| List | Count | File |
|---|---|---|
| Files with a finding outside the group `allowed`, or with an unknown reference | 556: 349 of Debian, 78 of the packages of Python, 18 of `pip`, 111 of no package | `S/lists/findings_with_owner.jsonl` |
| The same by key, package and file | 130 keys | `S/lists/keys_package_file.tsv` |
| Of these, `unknown-license-reference` | 91 files: 38 `METADATA`, 5 `RECORD`, 30 copyright files, 18 others | the same |
| Packages of Debian with no text of a license | 0 | |
| Packages of Python with no text of a license in any file | 1: `microsoft-copilot-sdk` | |
| Packages of Python with no license file | 2: `microsoft-copilot-sdk` and `mssql-python-rs` | |
| Files that the tool failed on | 1 | see "The scan" |
| Files cut short | 0 | |
| Compiled files, which the tool cannot read | 826: 717 of Debian, 82 of Python, 21 of the packages of Python, 6 of `pip` | `S/lists/compiled_files.txt` |
| Lines with a strong word of origin | 1,555 in 87 groups | `S/lists/words_strong.txt` |
| The same with set phrases taken out | 1,262 in 76 groups | `S/lists/words_strong_without_set_phrases.txt` |
| Lines with words on limits of use, or on no license | 103 | `S/lists/words_of_limits.txt` |

- Most references in `METADATA` are lines such as "License-File: LICENSE".
- The keys of the second group of the table: `gpl-3.0-plus`, `llvm-exception` in three lists of
  parts, `unicode-dfs-2016` in one, and `gcc-exception-3.1` in the copyright file of `gcc-12-base`,
  which the packages `gcc-12-base`, `libgcc-s1` and `libstdc++6` share.
  Outside that file no `gpl-3.0-plus` comes with the GCC exception.
- The 82 compiled files of Python in the table are the group above. The runtime is not in the number.
- The words of origin were searched in 3,430 text files of the packages of Python, of `pip` and of
  Python itself. The largest groups without set phrases: Python itself 590, `pydantic` 69, `pip` 65,
  `copilot` 60, `urllib3` 36. The files of the packages of Debian were not searched for them. **A search
  by words is no proof that the list is full.**

The keys, each with its number of files and of packages. The files of no package count as one package:

`gpl-3.0-plus` 171/38, `gpl-2.0-plus` 96/71, `unknown-license-reference` 91/70, `python` 65/6, `gpl-1.0-plus` 62/38, `public-domain` 61/44, `selinux-nsa-declaration-1.0` 61/15, `gpl-2.0` 55/54, `lgpl-2.1-plus` 40/35, `lgpl-2.0-plus` 38/35, `warranty-disclaimer` 33/5, `gpl-3.0` 29/27, `lgpl-3.0-plus` 20/20, `cmu-uc` 18/5, `other-permissive` 18/16, `artistic-perl-1.0` 16/6, `lgpl-2.0` 16/16, `bsd-original-uc` 16/16, `bsd-original` 15/15, `x11-xconsortium` 13/13, `gfdl-1.3-plus` 13/13, `other-copyleft` 12/12, `lgpl-2.1` 12/10, `cc-by-sa-2.5` 12/1, `mit-with-modification-obligations` 9/9, `bsla` 9/9, `bison-exception-2.2` 9/9, `gfdl-1.3` 9/7, `tex-exception` 8/8, `gfdl-1.1-plus` 8/8, `fsf-unlimited-no-warranty` 8/8, `proprietary-license` 8/7, `lgpl-3.0` 8/6, `latex2e` 7/7, `historical` 7/4, `autoconf-simple-exception-2.0` 6/6, `gpl-1.0` 6/4, `fsfap-no-warranty-disclaimer` 6/3, `secret-labs-2011` 6/1, `kazlib` 5/5, `fsf-unlimited` 5/5, `fsf-ap` 5/5, `bsd-3-clause-tso` 5/5, `beerware` 5/5, `openssl-ssleay` 5/2, `rsa-md5` 4/4, `rsa-md4` 4/4, `rsa-1990` 4/4, `public-domain-disclaimer` 4/4, `openvision` 4/4, `openldap-2.8` 4/4, `nrl-permission` 4/4, `mit-old-style` 4/4, `mit-no-advert-export-control` 4/4, `michigan-disclaimer` 4/4, `hpnd-export-us-acknowledgement` 4/4, `generic-export-compliance` 4/4, `generic-cla` 4/4, `cc-by-sa-3.0` 4/4, `bsd-2-clause-first-lines` 4/4, `brian-gladman` 4/4, `autoconf-exception-3.0` 4/4, `mpl-1.1` 4/2, `gfdl-1.2` 4/2, `artistic-1.0` 4/2, `ms-edge-devtools-2022` 4/1, `ms-azure-spatialanchors-2.9.0` 4/1, `x11-fsf` 3/3, `unicode` 3/3, `sunpro` 3/3, `pcre` 3/3, `llvm-exception` 3/3, `ietf` 3/3, `hs-regexp` 3/3, `tcl` 3/2, `wtfpl-2.0` 2/2, `unknown` 2/2, `punycode` 2/2, `newlib-historical` 2/2, `markus-kuhn-license` 2/2, `linux-syscall-exception-gpl` 2/2, `inner-net-2.0` 2/2, `gfdl-1.2-plus` 2/2, `free-unknown` 2/2, `carnegie-mellon-contributors` 2/2, `bzip2-libbzip-2010` 2/2, `boost-1.0` 2/2, `autoconf-simple-exception` 2/2, `x11-lucent` 1/1, `x11-keith-packard` 1/1, `x11-hanson` 1/1, `vim` 1/1, `uoi-ncsa` 1/1, `unicode-dfs-2016` 1/1, `ttwl` 1/1, `smail-gpl` 1/1, `sleepycat` 1/1, `regexp` 1/1, `pcre2-exception` 1/1, `paul-hsieh-derivative` 1/1, `ocb-open-source-2013` 1/1, `nilsson-historical` 1/1, `ms-visual-studio-2017-tools` 1/1, `ms-pl` 1/1, `mit-old-style-no-advert` 1/1, `metamail` 1/1, `libtool-exception-2.0` 1/1, `intel-osl-1993` 1/1, `ibm-dhcp` 1/1, `hpnd-smc` 1/1, `hp-1986` 1/1, `gnu-emacs-gpl-1988` 1/1, `generic-exception` 1/1, `gcc-exception-3.1` 1/1, `g10-permissive` 1/1, `flex-2.5` 1/1, `d-zlib` 1/1, `cygwin-exception-lgpl-3.0-plus` 1/1, `cc-pd` 1/1, `cc-by-3.0` 1/1, `bsla-no-advert` 1/1, `bsd-x11` 1/1, `bsd-unmodified` 1/1, `bsd-source-code` 1/1, `barr-tex` 1/1, `autoconf-macro-exception` 1/1, `autoconf-exception-2.0` 1/1, `artistic-dist-1.0` 1/1, `artistic-2.0` 1/1, `amd-historical` 1/1

The option `--license-policy` of the tool was not used to find what is outside the list. The reason is in the note of step 1,
`what_the_built_page_holds.md`, under "Findings outside the list".

Lines that `implementer` saw and that needed a read first. `researcher` has read them since:

- `usr/share/doc/perl-base/copyright` 1576, 1608 and 1662: "There is no license information included",
  and "It is assumed" that the terms of Perl hold. For `ext/Amiga-ARexx`, `ext/DynaLoader` and
  `ext/Hash-Util`.
- `usr/share/doc/liblzma5/copyright` 179 and 184: "License: none. No copyright to license", for tables made by a program
  and for short lists.
- `usr/share/doc/libdb5.3/copyright` 96 to 161: the Microsoft Public License, for `docs/csharp/*`.
- `usr/share/doc/libgssapi-krb5-2/copyright` 41 to 52 on export from the United States, 55 on CC-BY-SA 3.0 for the documents,
  and 64 to 70 on trade marks. The tool calls the last one `proprietary-license`.
- `usr/share/doc/debianutils/copyright` 50 to 193: the "SMAIL GENERAL PUBLIC LICENSE".

## For the owner

The tools found these items, but for those marked "New", which an agent, `researcher`, found. It has read since
every item that has the words "The read". What it found is under "What `researcher` read itself", with the files and the lines. It
recorded and did not judge. "No earlier answer" means that the reads name no answer of the owner on that item.

**Terms that limit the use, or an agreement of a company or a person**

- The ODBC driver of Microsoft in `mssql-python-odbc`. The read: an agreement, for use "to develop and
  test your applications". The terms also forbid to "reverse engineer, decompile or disassemble the software". By their section 4 e they forbid to share, publish, distribute or lend it, but for the code that may be passed on, to offer it "as a stand-alone hosted solution for others to use", and to transfer it to a third party. **The owner agreed on 2026-12-06.**
- **What the tool work of part A did with the compiled files of that package.** `file` and `strings` ran on them, and ScanCode Toolkit read them in its scan of the image. The brief of
  part A named `file`, to see what a file is, and did not name `strings`. So that went beyond the brief. No file was started or taken apart. "The libraries with no license file" has what was seen.
- The terms of Microsoft Visual Studio 2017 Tools in the same package. No file for them was found in the
  wheel for Linux. The read: they are there for `msvcp140.dll`, by inference. No earlier answer.
- The license of the runtime of the SDK, `LICENSE.md`, of GitHub. The read: only unchanged copies, and not alone. The
  reads name no earlier answer. The tool work says that the owner has seen the terms, and `docs/sources.md` records them.
- **New: OCB license 1** in `libgcrypt20`, a patent license for open-source software only. Its author wrote in 2021 that he gave up
  the patents. No earlier answer.
- **New: the notice of OpenVision** in the four packages of Kerberos, a company's terms with acceptance. No earlier answer.
- **New: a notice of Unicode** in `perl-base`, lines 2369 to 2385 of the copyright file, for data files and software of Unicode. `researcher` saw no limit on the use in it, gave it **no case**, and says that
  it is worded as an agreement. `reviewer` read lines 2369 to 2374 and quotes the words "BY DOWNLOADING, INSTALLING, COPYING OR OTHERWISE USING" and "AGREE TO BE BOUND BY". `implementer` read the place after that:
  the words are there, and a permission to use, copy, change and sell free of charge follows, to line 2396. It has three conditions: the notice stays with all copies, it stands in the documentation, and a changed file says that it was changed. After the part on warranty, lines 2409 to 2412 say that the name of a copyright holder is not used in advertising without written leave. The second read of `reviewer` named these lines, and the main agent read lines 2369 to 2412 on 2026-12-30. No earlier answer.
- **New: the notice of the University of Southern California** in the same four packages of Kerberos, tied to the rules on export. No earlier answer.
- **New: four more notices in the same four packages with the words "WITHIN THAT CONSTRAINT"**, which tie the permission to the rules on export: Apple (line 475), FundsXpress (from line 124), M.I.T.
  with Basch and Lehman Brothers (from line 883), and CyberSAFE with M.I.T. (from line 1142). The read put the one of Apple under case 2, by inference. It gave the three others **no case**. No earlier answer.
- **New: the "derivative license" of Paul Hsieh** in `perl-base`. Which code it covers is not clear. No earlier answer.
- **New: the notice of the texts of the GPL and the LGPL** in `liblzma5` and `perl-base`: the license document may not be
  changed. By inference it is not on code. No earlier answer.
- **New: in the list for `newlib`** in `gcc-12-base`, notices of AMD, SuperH and Intel, and twelve entries with short
  notices of their own. By inference `newlib` is not in the image. No earlier answer.

**New: short texts that allow use in their own words, and for which no rating was found.** They are case 3 only for
that reason, but where a line says more. "That I found no rating is not proof that they are not free." No earlier answer for any of them.

- Latex2e, for texts of manuals: the five packages of e2fsprogs, and `bash`.
- `man2html`: `bash`.
- `FSFULLRWD`, or the same words of g10 Code: `gpgv`, `libp11-kit0`, and the four packages of Kerberos.
- The University of Michigan: the four packages of Kerberos.
- Digital Equipment Corporation: `libc6` and `libc-bin`.
- eGenix: `platform.py` of Python. The nearest name is HPND.
- A part of `tst-printf.c` in `libc6` and `libc-bin`: no word on change.
- `profile_tcl.c` in the four packages of Kerberos: no word on change or use.

**No license is named, or it is not clear which terms hold**

- `libodbcinst.so.2`, three copies. The read: still no terms in the image. If it is unixODBC, which is an inference, it is under the LGPL.
- `mssqlodbc.so`: its package names MIT and brings no license file. The read: MIT at the source.
- `microsoft-copilot-sdk`: MIT by its metadata, with no license file. The read: MIT at the source.
- OpenSSL 4.0.3 inside `cryptography`, and `libffi` inside `cffi`. The read: Apache-2.0 and MIT at the sources.
- `expat` and `libmpdec` inside Python. The read: MIT, and a text like BSD, at the source. Which other such software is in this build is not known.
- For the last four points the image still holds no text of the license for the part.
- The programs, scripts and texts in the folder of the runtime. **They are not read.** The read of public pages: GitHub publishes no list
  of these parts that `researcher` could find.
- The six programs for Windows of `distlib` in `pip` 26.2.2, such as `t32.exe`, `t64.exe` and `w64-arm.exe`. No file names terms for them apart from those of `distlib`. No read of part A covers them. By the
  read of part B, for the same kind of files in `pip` 25.0, no terms were found at their source either.
- "Used with permission": three places in `requests`, the same three in `pip`, and three in Python. The read: no terms are written in
  `_pydatetime.py` and `hp_roman8.py`. `unittest` names the terms of Python. For `requests` and `pip` two reads differ.
- Parts of the source of Perl, where Debian assumes the terms, and two groups of files in `liblzma5`. The read: case 4, with
  differences that "Where the reads differ" names.
- **New: 42 parts in packages of Python, in `pip` and in Python** whose file names a source and no terms. For most the source
  names MIT, BSD or Apache-2.0 today. One is from Stack Overflow, by a search result under CC-BY-SA 2.5. For twelve the terms were not looked up or not
  verified: numbers 4, 5, 8, 18, 20, 28, 29, 32, 37, 39, 40 and 41.
- **New:** the test files of `libcrypt1`, the folder `extra` of `liblzma5`, `tests/cavs_driver.pl` of `libgcrypt20`, and the part of
  `newlib` for Cygwin in `gcc-12-base`. By the file or by inference none of them is in the image.

**Free or open-source terms, by their names, that the list does not have.** `researcher` looked up ratings for the places that it
read. **For the other 113 keys nobody looked up how each is rated.** They are for the list of step 5.

- 101 packages of Debian, 94 with a key of the GPL, the LGPL or the GFDL. The table has them. The read adds the
  licenses of case 2, in the tables of each read.
- CC-BY-SA 2.5 in `secure`. The read: 12 files of code with texts from the MDN Web Docs, case 2.
- The older agreements in the license files of Python and `typing_extensions`, and the notices with texts of
  their own in Python. The read: the stack is rated as Python-2.0. Secret Labs and Vinay Sajip: case 2 by inference. The others were read only in part.
- The choice in `urllib/robotparser.py`, which also offers the license of the PSF. No read covers it.
- **New: CC-BY-SA 3.0** for the documents of Kerberos. They may not be in the image.
- **New, and not clear if it is free:** the "SMAIL GENERAL PUBLIC LICENSE" in `debianutils`.

**Points on the rule itself, which the reads raise**

- `AGENTS.md` says "BSD" with no number. **Assumption** of one read: the forms with two, three and no clause are of the
  list, and the form with four clauses is not.
- Does "A file with no notice of its own counts as under the license of its package" hold for the parts of Perl whose
  terms Debian only assumes?
- Does the rating "Lead" of the Blue Oak Council count as a rating?
- Is a statement of public domain by the authors of the list, or a free license next to it?

## For the list of step 5

Everything under "For the owner" goes into it, with the licenses of case 2 of each read. By the reads, `mssqlodbc.so`, `microsoft-copilot-sdk`,
OpenSSL, `libffi`, `expat` and `libmpdec` have a license of the list at their source. What stays open for them is that
the image holds no text of it.

Some notices got no case from a read, and they go into the list too: the notice of Unicode in `perl-base`, which is worded as an agreement; the three notices of
FundsXpress, of M.I.T. with Basch and Lehman Brothers, and of CyberSAFE in the four packages of Kerberos; and the "SMAIL GENERAL PUBLIC LICENSE" in `debianutils`. So do the six programs for
Windows in `pip`, for which nobody named terms.

The licenses of case 2, brought together from the four reads. The tables in the next section name the packages:

- The GPL, the LGPL and the GNU Library GPL in many versions, some with an exception (Autoconf, Automake), and Artistic.
- FSFAP, FSFULLR, NCSA, OLDAP-2.8, BSD-4-Clause-UC, the PCRE2 exception, and a text like that of Tcl.
- By inference or by eye: HPND, HPND-export-US, SunPro and Spencer-94.
- The Python-2.0 stack, CC-BY-SA 2.5 and 3.0, and one statement of public domain.

**This is not every license of the image.** The reads cover the places of 17 keys and the lines with words. The table of
Debian names the other keys.

All of it is in the image. None of it goes
to a browser: the page is the one of step 1, and its parts are in the note of step 1.

## What `researcher` read itself

Four agents of the kind `researcher` read the marked places on 2026-12-30. Each wrote a note of
its own. The four notes were outside the repository, in the folder `O`, which a restart of the
computer clears. **This section is what is kept of them.** It holds the counts, every place of
case 3 and case 4, the licenses of case 2, and the limits of each read. The findings are those
of `researcher`. `implementer` brought them here. It counted the rows of the tables again, and
the sums are right. It opened only the few texts that "Where the reads differ" names.

Each place got one of four cases:

1. A license of the list of `AGENTS.md`, or no statement of terms at all.
2. A free or open-source license that the list does not have.
3. Terms that limit who may use it or for what, an agreement of a company or a person, or terms
   that are no free or open-source license.
4. No license named, or not clear which terms hold.

Short paths in this section: `DOC/<package>` is `usr/share/doc/<package>/copyright`. `SP` is
`product/backend/.venv/lib/python3.13/site-packages`. `PY` is `usr/local/lib/python3.13`, `PIP` is
`PY/site-packages/pip`, and `INC` is `usr/local/include/python3.13`. "The four packages of
Kerberos" are `libgssapi-krb5-2`, `libk5crypto3`, `libkrb5-3` and `libkrb5support0`. "The five
packages of e2fsprogs" are `e2fsprogs`, `libcom-err2`, `libext2fs2`, `libss2` and `logsave`.

| Read | Places or lines | Case 1 | Case 2 | Case 3 | Case 4 |
|---|---|---|---|---|---|
| The unknown references | 192 | 112 | 38 | 28 | 14 |
| The other keys that are not plain | 75 | 36 | 15 | 22 | 2 |
| The collective keys | 46 | 7 | 12 | 24 | 3 |
| The words, counted in parts and not in lines | 1,262 and 103 lines | the other parts | 2 notices | 1 package | 42 parts |

One text can be in more than one read, such as the terms of the ODBC driver. So the columns
give no count of different texts.

### How the places were chosen

The scan gave 130 keys outside the group `allowed`. The scanner's own data gives each license a
category. The main agent used it to choose what an agent reads:

| Category of the scanner | Keys |
|---|---|
| Permissive | 70 |
| Copyleft Limited | 29 |
| Copyleft | 11 |
| Unstated License | 7 |
| Public Domain | 5 |
| Proprietary Free | 3 |
| Free Restricted | 2 |
| Commercial | 2 |
| CLA (an agreement for people who send changes) | 1 |
| Sum | 130 |

**The category is the judgment of the makers of the scanner.** It chose only what an agent reads
first. It does not say that terms are accepted: `AGENTS.md` has its own list, and names the ratings of the
Open Source Initiative, the Free Software Foundation and the Blue Oak Council.

The 15 keys that are not plain, in "Unstated License" and the last four categories, with their places:

| Key | Category | Places |
|---|---|---|
| `unknown-license-reference` | Unstated License | 192 |
| `warranty-disclaimer` | Unstated License | 33 |
| `generic-export-compliance` | Unstated License | 4 |
| `unknown` | Unstated License | 3 |
| `free-unknown` | Unstated License | 2 |
| `generic-exception` | Unstated License | 1 |
| `pcre2-exception` | Unstated License | 1 |
| `proprietary-license` | Commercial | 9 |
| `ms-visual-studio-2017-tools` | Commercial | 1 |
| `ms-azure-spatialanchors-2.9.0` | Proprietary Free | 4 |
| `ms-edge-devtools-2022` | Proprietary Free | 4 |
| `ocb-open-source-2013` | Proprietary Free | 4 |
| `hpnd-export-us-acknowledgement` | Free Restricted | 4 |
| `paul-hsieh-derivative` | Free Restricted | 1 |
| `generic-cla` | CLA | 4 |
| Sum | | 267 |

The first key had a read of its own, and the 75 places of the other 14 another. Two more keys
are collective: the scanner puts many different texts under one name. They are `other-permissive` with
28 places, `other-copyleft` with 15, and both together with 3, so 46. **The places of the other
113 keys were not read by an agent as a group.** For them there is only the name that the scanner gives.

ScanCode Toolkit has an option that adds this data to a saved result: `--license-references`. It
was tried after the check for hand-made parts, and it works with no new scan, in 6 seconds. It
gives 144 licenses: the 130, and 14 keys of the group `allowed`. For the 130, `diff` shows no line between the
key, the SPDX name and the category of the option and those of the script that the main agent had
used, `O/scripts/keys_with_category.py`. The call and the filter are in "The small files of this read".

### The 192 unknown references

**What was read.** 192 places in 91 files. `researcher` read 191 in their files with the lines
around them. The last one is in a compiled file and was not read:
`SP/requests/__pycache__/__init__.cpython-313.pyc`, line 25.

| Kind | Places |
|---|---|
| A reference to a license that is named or written out near it | 131 |
| Terms of their own | 33 |
| No statement of terms | 16 |
| Not clear: "used with permission" 8, terms that Debian assumes 4 | 12 |

The line between the first two kinds is `researcher`'s own. Two places point to a mix of terms:
`DOC/libcrypt1` 18 to 20 and `DOC/gcc-12-base` 672 to 687. Each has the case that needs the most attention.

**Case 3, 28 places.** `researcher` keeps two things apart:

- "8 places: an agreement, or a company's terms with acceptance": the ODBC driver and OpenVision.
- "20 places: short texts that permit use in their own words, for which I established no rating."
  And: "That I found no rating is not proof that they are not free." They are marked "no rating" here.

| Package | File and lines | What the text is | The fact that decides it |
|---|---|---|---|
| the four packages of Kerberos | `DOC/<package>` 74 (the notice: 74 to 111) | The notice of OpenVision Technologies. It permits to use and distribute source and object code, changed or not | A company's terms: retrieving the source "indicates your acceptance". No rating found |
| the same four | 428 | A notice of the University of Michigan. It permits to use, copy, change and pass on for any purpose, with limits on the use of the university's name | No rating |
| the same four | 458 | `pkcs11.h`, of g10 Code and A. Jellinghaus: "unlimited permission to copy and/or distribute it, with or without modifications", if the notice stays | No rating under these names. If it counts as `FSFULLR`, case 2 |
| the five packages of e2fsprogs | `DOC/<package>` 292 and 302 | The license Latex2e, for `doc/libext2fs.texinfo` | No rating |
| `libc6`, `libc-bin` | `DOC/<package>` 83 to 84 | A notice of Digital Equipment Corporation: use, copy, change and distribute for any purpose, with a clause on the name | No rating. It is not the text of the SPDX name `HPND-DEC` |
| `mssql-python-odbc` | the four copies of `MICROSOFT_ODBC_DRIVER_FOR_SQL_SERVER_LICENSE.txt`, line 50 | The terms of the ODBC Driver 18, an agreement "between you and Microsoft" | It limits use and distribution. The owner agreed on 2026-12-06 |

**Case 4, 14 places:**

| Package | File and lines | What the text is | The fact that decides it |
|---|---|---|---|
| `gcc-12-base`, `libgcc-s1`, `libstdc++6` | `DOC/gcc-12-base` 672 to 687 | The head of a list of 28 entries for `newlib` | Entry 2, lines 865 to 871, sends to a file `CYGWIN_LICENSE` that is not there. That `newlib` is not in the image is an inference |
| `libcrypt1` | `DOC/libcrypt1` 18 to 20 | The head of an inventory | Lines 141 to 150: "Copyright holders unknown, no statement of license", for test files that are not in the installed library |
| `perl-base` | `DOC/perl-base` 282 | A long list of modules, with `Socket`, `POSIX` and `Fcntl` | No license information. "It is assumed" that the terms of Perl hold |
| `perl-base` | 534 | `cpan/ExtUtils-Constant` | No notices. "It is assumed" |
| `perl-base` | 1604 | `ext/DynaLoader` | No license information for the whole. "It is assumed" |
| `perl-base` | 1658 | `ext/Hash-Util` | No license information. "It is assumed" |
| Python | `PY/_pydatetime.py` 1206 | A method for the ISO calendar, taken from a web page | "used with permission", with no terms |
| Python | `PY/encodings/hp_roman8.py` 8 | Data from a manual of Hewlett-Packard | "Used with permission", with no terms |
| `requests`, and its copy in `pip` | `SP/requests/utils.py` and `PIP/_vendor/requests/utils.py`, each 407, 439 and 474 | "From mitsuhiko/werkzeug (used with permission)" | No terms named. Werkzeug is [three-clause BSD today](https://raw.githubusercontent.com/pallets/werkzeug/main/LICENSE.txt). The version of the code is not checked |

`Socket.pm`, `DynaLoader.pm` and `Hash/Util.pm` are in the image, seen by the names of the files.

**The entries of the list for `newlib`** (`DOC/gcc-12-base` 697 to 1439) are not counted as
places. `researcher` read them all and says how each would fall. "No identifier" means that it did
not compare each text with those of SPDX or ScanCode; some may match a rated license.

| Case | Entries |
|---|---|
| 3, a company's terms | 4 of AMD, 12 of SuperH, 23 of Intel for the i960 |
| 3, no identifier matched | 1a, 1b and 1f, older notices of Berkeley; 3 of AT&T and D. Gay; 5, 6 and 20 of Sandmann, Backus and Delorie, which do not name changes; 8 and 24 of Hewlett-Packard; 9 of Nilsson; 10 of Carrez; 17 of Moshier |
| 4 | 2 of Cygwin |

**Case 2, the licenses:**

| License | Packages |
|---|---|
| LGPL with no version | `bsdutils`, `libblkid1`, `libmount1`, `libsmartcols1`, `libuuid1`, `mount`, `util-linux`, `util-linux-extra` |
| LGPL 2.1 or later | `findutils`; `libcrypt1`; `gcc-12-base` (newlib) |
| LGPL 3 or later, or GPL 2 or later | `diffutils` |
| GNU Library GPL 2 or later; GPL with no version | `gcc-12-base` (newlib) |
| GPL 2 or later | `dpkg`, `libdebconfclient0` |
| GPL 3 or later | `findutils` |
| GPL with an exception for Autoconf | `libcrypt1` |
| GPL 1 or later, or Artistic; Artistic alone | `perl-base` |
| FSFAP | `findutils`, `libcrypt1` |
| FSFULLR | `findutils` |
| NCSA; BSD-4-Clause-UC | `gcc-12-base` |
| SunPro and Spencer-94, both by inference | `gcc-12-base` (newlib) |
| HPND-export-US, by inference, for code of Apple. Three more notices have the same constraint: see below | the four packages of Kerberos |
| OLDAP-2.8 | the four packages of Kerberos |
| Python-2.0, the whole stack of the terms of Python | `typing_extensions`; `distlib` in `pip` |

The rows of `gcc-12-base` hold for `libgcc-s1` and `libstdc++6` too.

**Three more notices with "WITHIN THAT CONSTRAINT".** `researcher` names their lines under "Also to look at". They have no mark of this key, so it did not count them and
gave them no case. All four packages of Kerberos have them: `libgssapi-krb5-2`, `libk5crypto3`, `libkrb5-3` and `libkrb5support0` have the same copyright file, by its SHA-256.
`implementer` read the three places in the file of `libkrb5-3`:

| Lines | Whose notice, and for what | What it says |
|---|---|---|
| 124 to 146 | FundsXpress, 1998, for portions of `src/lib/crypto` | Export from the United States may need a license, and getting it is the task of who exports. "WITHIN THAT CONSTRAINT": use, copy, change and distribute for any purpose without fee, if the notice stays and the name is not used in advertising |
| 883 to 902 | M.I.T., 2008; Richard P. Basch and Lehman Brothers, 1995 | The same |
| 1142 to 1164 | CyberSAFE, 1994, and M.I.T., for portions of `src/lib/krb5` | The same, and one condition more: who changes the software must label it as changed |

The notice of Apple (line 475) has the same words. The one for `ksu` (line 816) has the constraint too, with another permission. That the three are `HPND-export-US` or a text near to it was not looked up.

**Limits of this read.**

- Each web page came through a tool that gives an extract or a summary. An extract is weak proof that
  a name is absent. The pages showed no date.
- The page of the Free Software Foundation could not be read ("429 Too Many Requests"). Its marks come from
  the list of SPDX only.
- A match of a text to a name was made by eye. Where the file does not name the license, it is an inference.
- The license files that the 41 lines `License-File:` name were read by search: titles and key
  phrases, not whole texts. That `mssql-python` is case 1 rests on a search that found no DLL and no folder `libs` in it.
- Not read: the other files of `usr/share/common-licenses/`, and the license files of the packages
  in `pip` to which no marked place points. `Artistic` there was read by search.
- Not found: ratings for the five texts of case 3 that are not of Microsoft, and for several entries of `newlib`; the terms of the
  permissions; the terms of Cygwin; and which parts of GCC, Kerberos and Perl are in the compiled files.
- `AGENTS.md` says "BSD" with no number. `researcher` counted the forms with two, three and no clause as of
  the list, and the form with four clauses as not of the list. "This reading is mine."

**Links that decide a point**, all read on 2026-12-30: the
[list of the Blue Oak Council](https://blueoakcouncil.org/list), the
[list of SPDX](https://spdx.org/licenses/), the
[list of the Open Source Initiative](https://opensource.org/licenses), and the pages of SPDX for
[OpenVision](https://spdx.org/licenses/OpenVision.html),
[HPND-export-US](https://spdx.org/licenses/HPND-export-US.html),
[HPND-DEC](https://spdx.org/licenses/HPND-DEC.html),
[Latex2e](https://spdx.org/licenses/Latex2e.html) and
[FSFULLR](https://spdx.org/licenses/FSFULLR.html).

### The 75 other places, and the parts with no license named

**What was read.** The 75 places of 14 keys. 15 of them are in compiled files and were not opened:
for these `researcher` used the text in the list of the scan. 34 places are false alarms, 24 a real part or
statement with terms of its own, and 17 a reference to terms elsewhere.

Most false alarms are the line "NO WARRANTY" of CNRI in `encodings/`, the agreement for people who
send changes in three packages, and the notes on export law and on trade marks in Kerberos. MIT forbids
commercial use of the names "Kerberos", "Athena" and others. That says nothing on the software.

**Case 3, 22 places.** 13 are terms of Microsoft, or point to them:

| Package | File and lines | What the text is | The fact that decides it |
|---|---|---|---|
| `mssql-python-odbc` | the four copies of `MICROSOFT_ODBC_DRIVER_FOR_SQL_SERVER_LICENSE.txt`, 1 to 38 and 38 to 100 | The terms of the ODBC Driver 18. The two keys of the scanner are the wrong names | An agreement of Microsoft. Use "to develop and test your applications". The owner agreed on 2026-12-06 |
| the same | `MICROSOFT_VISUAL_STUDIO_LICENSE.txt` in `.dist-info`, 1 to 54 | The terms of Visual Studio 2017 Tools, Add-ons and Extensions. The key is right | An agreement of Microsoft. By inference it is there for `msvcp140.dll`, a file for Windows, and no file of this image falls under it |
| the same | `METADATA` 8 and 9 | "Other/Proprietary License" | It points to the two files above |
| the same | `SP/mssql_python_odbc/libs/LICENSING` 5 | A heading in a list of files for Windows | It points to the terms of the driver. No DLL is in this wheel |
| `mssql-python` | its `LICENSE` 33 | The same heading, inside a file that says MIT for all files "except" those in `libs\win` | What it points to. No folder `libs` was found |
| the four packages of Kerberos | `DOC/<package>` 816 to 835 | University of Southern California, 1994, for the program `ksu`: copy, change and distribute, "WITHIN THAT CONSTRAINT" of the rules on export, and name the university | `HPND-export-US-acknowledgement`: [not approved by the Open Source Initiative](https://spdx.org/licenses/HPND-export-US-acknowledgement.json), and not in the list of the Blue Oak Council. The Free Software Foundation: not verified. "So I could not show that it is free by the rule of `AGENTS.md`." |
| `libgcrypt20` | `DOC/libgcrypt20` 535, 541 to 545, 547 to 554, and 558 to 628 | "OCB license 1", a patent license for `cipher/cipher-ocb.c` | For open-source software only, and it ends if the user sues over OCB patents. See below |
| `perl-base` | `DOC/perl-base` 2540 to 2555 | "HSIEH-DERIVATIVE", terms of Paul Hsieh | "Use and redistribution is limited to" three conditions. Which code it covers is not clear: no stanza `Files:` was found that uses it, and it names another license that the file does not print. [His page](http://www.azillionmonkeys.com/qed/weblicense.html) sums it up. Not in the list of the Blue Oak Council; the other two are not verified |

On OCB: Phillip Rogaway, who gave the license, wrote on 2021-02-26: "I have abandoned all OCB
patents and placed into the public domain all OCB-related IP of mine"
([his mail](https://mailarchive.ietf.org/arch/msg/cfrg/qLTveWOdTJcLn4HP3ev-vrj05Vg/)). This is the statement of one
person. The file in the image does not say so. Two reads found this mail. Nobody checked a register of patents.

One more thing of case 3 is outside the 75 places: `LICENSE.md` of the runtime, an agreement of GitHub. `researcher`
read it whole. It allows only unchanged copies, and none that stand alone.

**Case 4, two of the 75 places, and five parts outside them:**

| Package | File and lines, or part | The fact that decides it |
|---|---|---|
| `libcrypt1` | `DOC/libcrypt1` 141 to 143 | "no statement of license", for test files. By the file they are not in the installed library |
| `liblzma5` | `DOC/liblzma5` 184 | "License: none. No copyright to license", for `.gitignore`, `po/LINGUAS` and `po/POTFILES.in`. That they are no part of the library is an inference |
| `mssql-python-odbc` | `libodbcinst.so.2`, three copies | No terms in the image. At its source, unixODBC, [the libraries are under the LGPL 2.1](https://raw.githubusercontent.com/lurcher/unixODBC/master/README). **That the three files are unixODBC is an inference.** No statement of Microsoft was found, and the source of version 2.3.11 was not read. If it is unixODBC: case 2 |
| the runtime of the SDK | The parts inside `myna`, `computer-use-mcp`, `copilot-computer-use`, `copilot`, `copilot-launcher`, `copilot-runtime`, `runtime.node`, the scripts and the texts | No public statement of terms for them was found. The whole is given out under `LICENSE.md` |
| Python | `PY/_pydatetime.py` 1204 to 1206 | "used with permission", with no terms and no giver. The [page](https://webspace.science.uu.nl/~gent0113/calendar/isocalendar.htm) names R.H. van Gent. Its inner pages were not read |
| Python | `PY/encodings/hp_roman8.py` 3 to 8 | "(Used with permission)", with no terms and no giver |
| `perl-base` | `DOC/perl-base` 1569 to 1577 (`ext/Amiga-ARexx`, `ext/Amiga-Exec`), 1603 to 1619 (`ext/DynaLoader`), 1657 to 1682 (`ext/Hash-Util`) | Debian "assumed" the terms of Perl. The modules for Amiga were not found in the image |

**Parts for which the tool work found no terms, and whose source names a license of the list.** All
are case 1 by this read. The image itself still holds no text of the license for them:

| Part | What the source says |
|---|---|
| `mssqlodbc.so` in `mssql-python-rs` | MIT, by the metadata and the [license of `mssql-rs`](https://raw.githubusercontent.com/microsoft/mssql-rs/main/LICENSE). That the file is built from that repository is an inference |
| `microsoft-copilot-sdk` | MIT, by the metadata and the [license of the repository](https://raw.githubusercontent.com/github/copilot-sdk/main/LICENSE) |
| OpenSSL 4.0.3 in `cryptography` | [Apache-2.0](https://raw.githubusercontent.com/openssl/openssl/openssl-4.0.3/LICENSE.txt) |
| `libffi` in `cffi` | [MIT, for version 3.4.6](https://raw.githubusercontent.com/libffi/libffi/v3.4.6/LICENSE), which the [build of `cffi` 2.1.1](https://raw.githubusercontent.com/python-cffi/cffi/v2.1.1/.github/workflows/ci.yaml) takes. That this wheel comes from that build is an inference. A user asked for the notices in [issue 305](https://github.com/python-cffi/cffi/issues/305), with no answer to the question |
| `expat` and `libmpdec` in Python | [MIT](https://raw.githubusercontent.com/python/cpython/v3.13.18/Modules/expat/COPYING), and [a text like BSD](https://raw.githubusercontent.com/python/cpython/v3.13.18/Modules/_decimal/libmpdec/mpdecimal.c). The [license page of Python](https://docs.python.org/3.13/license.html) lists more such software. Nobody checked which of it is in this build |
| `PY/unittest/__init__.py`, "used with permission" | Lines 29 to 33 state "the same terms as Python itself" |
| `rg` and `tgrep` in the folder of the runtime | [The Unlicense or MIT](https://raw.githubusercontent.com/BurntSushi/ripgrep/master/COPYING), and [MIT](https://github.com/microsoft/tgrep). That the two programs are these is not shown. No notice was seen next to them |

**What GitHub publishes on the parts of the runtime.** `researcher` found no list of them and no file of
notices: not in the [repository](https://api.github.com/repos/github/copilot-cli/contents), not in the
[release 1.0.129](https://github.com/github/copilot-cli/releases/tag/v1.0.129), and not in the two packages of npm. A user
asked for one on 2026-12-10, in [issue 5733](https://github.com/github/copilot-cli/issues/5733), with no visible answer.
The release package itself was not opened. `Unicode.LICENSE.txt` is Unicode-3.0
in [the copy of npm](https://unpkg.com/@github/copilot-linux-x64@1.0.129/Unicode.LICENSE.txt); the file in the image was not read.

**CC-BY-SA 2.5 in `secure`.** Line 5 of 12 files in `SP/secure/headers/` says that a text "by Mozilla
Contributors" is under it. They are files of code. That the borrowed part is the short texts of
explanation in them is an inference: only a few lines were compared. [The license](https://creativecommons.org/licenses/by-sa/2.5/deed.en) allows commercial use
and changed copies, under the same license and with the name. Case 2.

**Case 2, the licenses:**

| License | Packages |
|---|---|
| GPL with an exception for Automake | `findutils` |
| The PCRE2 exception to BSD-3-Clause | `libpcre2-8-0` |
| The terms of the GNU C library: LGPL 2.1 and GPL 2 | `libc-bin`, `libc6` |
| LGPL 2.1 or later | `libgpg-error0` |
| A license like that of Tcl, for `lang/sql/odbc` | `libdb5.3` |
| CC-BY-SA 2.5 | `secure` (outside the 75 places) |
| CC-BY-SA 3.0, for the documents, lines 54 to 56 | the four packages of Kerberos (outside the 75 places) |

**The web pages.** All links of this section were opened on 2026-12-30, by the note of `researcher`. They came through a tool that gives an extract or a summary, and not the whole page.

**Limits of this read.** The page of the Free Software Foundation could not be read, so every
statement on how it rates a license is unverified. Lines 46 to 75 and 79 to 100 of the terms of the driver were not read.
The copyright files of Kerberos, `libgcrypt20`, `perl-base` and `libdb5.3` were read in parts,
and those of `libc6`, `libc-bin` and `libgpg-error0` by search. The sources of `myna`, `computer-use-mcp` and `copilot-computer-use`
were not looked for one by one. The pages of unixODBC are those of the main branch.

### The 46 places with a collective key

**What was read.** All 46 places but one: the compiled `platform.cpython-313.pyc` was not read. 6 of the 7
places of case 1 are footnotes in the license file of Python that say which releases go together with the GPL.

**Case 3, 24 places.** `researcher` calls this case here "Limiting terms, or terms that no rating
was found for". Most are case 3 only for the second reason: "Allows copy, change and
distribution", and no rating. They are marked "no rating". One place "holds a real limit of use": OCB.

| Package | File and lines | What the text is | The fact that decides it |
|---|---|---|---|
| `libgcrypt20` | `DOC/libgcrypt20` 346 to 347 | The head of a list of notices. In the list: OCB license 1 for `cipher/cipher-ocb.c` | The permission is for open-source implementations only. No rating was found |
| the five packages of e2fsprogs | `DOC/<package>` 297 to 300 | The wording of Latex2e, for `doc/libext2fs.texinfo` | It allows changed versions under the same notice. No rating |
| `bash` | `DOC/bash` 157 to 159 | Latex2e, for the texts of `readline` | No rating |
| `bash` | `DOC/bash` 228, and 232 to 235 | The license `man2html`, for `support/man2html.c`: use, change and pass on, if the comment stays | It has an SPDX name. No rating |
| `liblzma5`, `perl-base` | `DOC/liblzma5` 289 to 290; `DOC/perl-base` 1882 to 1883 and 2487 to 2488 | The notice of the texts of the GPL and the LGPL: copy the license document word for word | "changing it is not allowed". That it is on the text of the license, and not on code, is an inference |
| Python | `PY/platform.py` 97 to 110, and its compiled copy, 20 to 32, by inference | The terms of eGenix: use, copy, change and distribute for any purpose | No exact name. The nearest is HPND, which is rated. No rating for this text |
| `gpgv` | `DOC/gpgv` 22, 29 and 113 | The wording of `FSFULLRWD`: copy and distribute, with or without changes, if the notice stays | It has an SPDX name. No rating. The close `FSFULLR` is rated "Lead" |
| `libp11-kit0` | `DOC/libp11-kit0` 16, for `common/pkcs11.h` | The same wording | The same: no rating |
| `libc6`, `libc-bin` | `DOC/<package>` 488 to 491, for a part of `tst-printf.c` | "copy, use and distribute", if you do not claim that you wrote it | No word on change. No name and no rating found |
| the four packages of Kerberos | `DOC/<package>` 1028 to 1029, for `profile_tcl.c`, which SWIG made | "freely redistributed without license or fee" | No word on change or use. No name and no rating found |

**Case 4, three places:**

| Package | File and lines | What the text is | The fact that decides it |
|---|---|---|---|
| `gcc-12-base` | `DOC/gcc-12-base` 869 to 871 | The part of `newlib` for Cygwin | It names the "Cygwin license" and a file that is not in the image. [Cygwin today](https://cygwin.com/licensing.html) names LGPL 3 or later for its library, which does not say what the older notice means. That it is built into nothing for Linux is an inference |
| `liblzma5` | `DOC/liblzma5` 47 to 48 | The folder `extra` of the source | "various free software licenses", not named. That its files are not in the package is an inference |
| `libgcrypt20` | `DOC/libgcrypt20` 265 | `tests/cavs_driver.pl` "has a permissive license" | The terms are not named, and the file is not in the image. A copy of an older source shows a notice like MIT: unverified for version 1.10.1 |

**Case 2, the licenses:**

| License | Packages |
|---|---|
| GPL 2 | `libsepol2`, for `debian/*` |
| GPL 2 or later, or LGPL 3 or later | `libhogweed6`, `libnettle8` |
| HPND, by eye | Python, `_pyrepl/__init__.py`; `libc6` and `libc-bin`, `posix/runtests.c` |
| FSFULLR; FSFAP | `liblzma5` |
| A statement of public domain by the authors | `dpkg`, `utils/start-stop-daemon.c`. The file names more holders with no such statement; that the GPL 2 or later of the package holds for them is an inference |

**The ratings** of this read, read on 2026-12-30: HPND is approved by the
[Open Source Initiative](https://opensource.org/licenses), free by the
[Free Software Foundation](https://www.gnu.org/licenses/license-list.en.html), and "Lead" by the
[Blue Oak Council](https://blueoakcouncil.org/list). FSFAP is free by the second, and "Lead". FSFULLR is "Lead". For
FSFULLRWD, Latex2e and man2html no rating was found. The Council says that a "Lead" license lacks "one or more essential
elements". `researcher` writes: "It is still a rating."

**Limits of this read.** Ratings came as summaries or extracts of a tool. Texts were matched by eye. Two calls are named as
judgments that another reader could make in another way: `platform.py`, and the notice of the texts of the GPL. Of the long copyright
files only the parts around the places were read, and those of `e2fsprogs`, `liblzma5`, `libsepol2` and `libp11-kit0` whole. The files of
source that they name were not read, but for two files of Python. Whether `cipher-ocb.c`, `pkcs11.h` and
the headers of `gpgv` are in the compiled programs was not looked at. No rating by another body was looked for.

### The words

**What was read.** All 1,262 lines with words of origin and all 103 lines with words on limits. For the lines that name
a source, `researcher` read the file around the line. It judged the 1,128 plain lines from the list alone, and did not open their files.

| Group | Lines | Name a source | A method, a standard or a value | Plain |
|---|---|---|---|---|
| Packages of the backend | 457 | 68 | 8 | 381 |
| `pip` and the packages in it | 215 | 24 | 2 | 189 |
| Python itself | 590 | 28 | 4 | 558 |
| Sum | 1,262 | 120 | 14 | 1,128 |

The sorting is an inference of `researcher`. Of the 103 lines on limits, 4 are terms that limit the use, all of one package. 9 say
"used with permission" and were left to the other reads. In the other 90 it found no other limit on who may use. 6 of
these say that there is no license.

**Case 3, one package:**

| Package | File and lines | What the text is | The fact that decides it |
|---|---|---|---|
| `mssql-python-odbc` | `METADATA` 8, 9 and 59, and `SP/mssql_python_odbc/__init__.py` 34 | "Other/Proprietary License"; the package "redistributes proprietary Microsoft binaries" | Terms of Microsoft. The five license files were not read whole here |

**Case 4, 42 parts.** The deciding fact is the same for every row: "a line of the file names a source, and neither the file nor a
license file of the package names terms for that part." The last column says what the source says on the web or in the
image. It does not change the case, and it is on the version of today or of the image, not on the version that was copied.

| No | Package | File and line | What was taken, from where | What the source says |
|---|---|---|---|---|
| 1 | `azure-core` | `SP/azure/core/rest/_helpers.py` 166 | A check of the encoding, from `httpx`; a few lines | BSD-3-Clause, in the image |
| 2 | `azure-core` | `SP/azure/core/serialization.py` 204 | A function for times, from Tin Can Python | [Apache-2.0](https://raw.githubusercontent.com/RusticiSoftware/TinCanPython/master/LICENSE) |
| 3 | `azure-identity` | `SP/azure/identity/_internal/interactive.py` 36 | A function from `msal` | MIT, in the image. The same maker |
| 4 | `azure-identity` | `SP/azure/identity/_internal/shared_token_cache.py` 36 | Names of hosts, from MSAL.NET | Not looked up. The same maker |
| 5 | `click` | `SP/click/_winconsole.py` 1 to 3 | A module based on work of Adam Bartos | Not looked up |
| 6 | `click` | `SP/click/utils.py` 569 | From Werkzeug | [BSD-3-Clause](https://raw.githubusercontent.com/pallets/werkzeug/main/LICENSE.txt). The same maker |
| 7 | `cryptography` | `SP/cryptography/hazmat/primitives/asymmetric/rsa.py` 253 | A function from PyCrypto | [Public domain](https://raw.githubusercontent.com/pycrypto/pycrypto/master/COPYRIGHT) |
| 8 | `python-dateutil` | `SP/dateutil/easter.py` 17 | A method for Easter, from GM Arts | Unverified: the page was not reachable |
| 9 | `python-dateutil` | `SP/dateutil/tz/_common.py` 12 | A small class, from `abalkin/tz` | [MIT](https://github.com/abalkin/tz) |
| 10 | `fastapi` | `SP/fastapi/_compat/shared.py` 46 | A function from Pydantic | MIT, in the image |
| 11 | `fastapi` | `SP/fastapi/encoders.py` 52 and 57 | Code from Pydantic version 1 | MIT, in the image |
| 12 | `fastapi` | `SP/fastapi/openapi/docs.py` 307 | A page of swagger-ui 4.14.0 | [Apache-2.0](https://raw.githubusercontent.com/swagger-api/swagger-ui/v4.14.0/LICENSE) |
| 13 | `fastapi` | `SP/fastapi/routing.py` 136, 180 and 271 | Two functions and a class from Starlette | BSD-3-Clause, in the image |
| 14 | `httpcore` | `SP/httpcore/_async/http2.py` 203 and `_sync/http2.py` 203 | Two values from `h2` | [MIT](https://raw.githubusercontent.com/python-hyper/h2/master/LICENSE) |
| 15 | `PyJWT` | `SP/jwt/help.py` 18 | Based on `requests` | Apache-2.0, in the image |
| 16 | `PyJWT` | `SP/jwt/utils.py` 96 | Based on `hynek/pem` | [MIT](https://raw.githubusercontent.com/hynek/pem/main/LICENSE) |
| 17 | `PyJWT` | `SP/jwt/utils.py` 134 | Based on `cryptography` | Apache-2.0 or BSD-3-Clause, in the image |
| 18 | `msal` | `SP/msal/authority.py` 9 | Names of hosts, from a page of Microsoft | Not looked up |
| 19 | `msal` | `SP/msal/managed_identity.py` 460 and 569 | Code from Azure Identity 1.15.0 | MIT, in the image. The same maker |
| 20 | `msal-extensions` | `SP/msal_extensions/libsecret.py` 10 | Commands in a comment, from an issue of GNOME | Not looked up |
| 21 | `msal-extensions` | `SP/msal_extensions/persistence.py` 43 | Code based on question 600268 of Stack Overflow | [CC-BY-SA 2.5](https://stackoverflowteams.com/help/licensing), seen in a search result only. Not in the list |
| 22 | `pydantic` | `SP/pydantic/mypy.py` 319 to 484 | Classes based on `mypy` | [MIT, some parts PSF](https://raw.githubusercontent.com/python/mypy/master/LICENSE) |
| 23 | `starlette` | `SP/starlette/requests.py` 55 | A reader for cookies, from Django 3.1.0 | [BSD-3-Clause](https://raw.githubusercontent.com/django/django/3.1/LICENSE) |
| 24 | `urllib3` | `SP/urllib3/util/url.py` 15 | Patterns from `rfc3986` | [Apache-2.0](https://raw.githubusercontent.com/python-hyper/rfc3986/main/LICENSE) |
| 25 | `urllib3` in `pip` | `PIP/_vendor/urllib3/util/url.py` 13 | The same | The same |
| 26 | `pip` | `PIP/_internal/exceptions.py` 79 | The look of errors, from `sphinx-theme-builder` | [MIT](https://raw.githubusercontent.com/pradyunsg/sphinx-theme-builder/main/LICENSE) |
| 27 | `pip` | `PIP/_internal/network/session.py` 72 | A list from Chrome | [BSD-3-Clause](https://raw.githubusercontent.com/chromium/chromium/main/LICENSE) |
| 28 | `distlib` in `pip` | `PIP/_vendor/distlib/compat.py` 628 to 629 | A class from recipe 576693 of ActiveState | Unverified: MIT in search results only |
| 29 | `rich` in `pip` | `PIP/_vendor/rich/_palettes.py` 4 | A table of colors from Wikipedia | Not looked up |
| 30 | `rich` in `pip` | `PIP/_vendor/rich/filesize.py` 1 | From `pyfilesystem2` | [MIT](https://raw.githubusercontent.com/PyFilesystem/pyfilesystem2/master/LICENSE) |
| 31 | `rich` in `pip` | `PIP/_vendor/rich/progress.py` 808 | About 8 lines, from `tqdm` | [MPL-2.0 and MIT](https://raw.githubusercontent.com/tqdm/tqdm/master/LICENCE) |
| 32 | `pygments` in `pip` | `PIP/_vendor/pygments/modeline.py` 5 | Based on `pymodeline` | Not looked up |
| 33 | `truststore` in `pip` | `PIP/_vendor/truststore/_openssl.py` 7 | A list of paths, from `certifi-system-store` | [MPL-2.0](https://github.com/tiran/certifi-system-store) |
| 34 | Python | `INC/internal/pycore_lock.h` 3 | Based on a lock of WebKit | [A notice like BSD](https://raw.githubusercontent.com/WebKit/WebKit/main/Source/WTF/wtf/Lock.h); the [site](https://webkit.org/licensing-webkit/) names LGPL and BSD |
| 35 | Python | `PY/importlib/metadata/_itertools.py` 22 | A function from `more_itertools` 8.8 | [MIT](https://raw.githubusercontent.com/more-itertools/more-itertools/v8.8.0/LICENSE) |
| 36 | Python | `PY/json/__init__.py` 6 to 7 | The package `json`, from `simplejson` | [MIT or AFL 2.1](https://raw.githubusercontent.com/simplejson/simplejson/master/LICENSE.txt) |
| 37 | Python | `PY/logging/handlers.py` 761 | Based on the module `syslog` of Sam Rushing | A notice of 1997, seen in a search result only |
| 38 | Python | `PY/turtledemo/bytedesign.py` 6 to 8 and `fractalcurves.py` 10 to 16 | Examples of PythonCard | [A text like BSD-3-Clause](https://sources.debian.org/data/main/p/pythoncard/0.8.2-1/LICENSE.txt) |
| 39 | Python | `PY/turtledemo/bytedesign.py` 9 to 12 | Based on an article in BYTE, 1982 | Not looked up |
| 40 | Python | `PY/turtledemo/fractalcurves.py` 18 to 21 | From the book "Turtle Geometry" | Not looked up |
| 41 | Python | `PY/turtledemo/lindenmayer.py` 19 | From a book of Marcia Ascher | Not looked up |
| 42 | Python | `PY/unittest/mock.py` 2516 | Based on `asynctest` | [Apache-2.0](https://raw.githubusercontent.com/Martiusweb/asynctest/master/LICENSE) |

`researcher` names ten of these as those with the most code. That is its judgment from the lines around each place, and no
count: 36, 22, 13, 11, 12, 23, 7, 2, 37 and 28.

**Case 4 from the lines on limits**, not counted in the 42:

| Package | File and lines | The fact that decides it |
|---|---|---|
| `liblzma5` | `DOC/liblzma5` 179 and 184 | "License: none", for tables that a program made and for short lists |
| `perl-base` | `DOC/perl-base` 1576, 1608 and 1662 | "There is no license information". Lines 282 to 287 and 534 to 540 say similar things |
| `libcrypt1` | `DOC/libcrypt1` 141 | "no statement of license", for test files |

**Case 2, two notices** in Python itself. That both are of the family of HPND is an inference: the texts were not compared word for word.

| License | Where |
|---|---|
| The notice of Secret Labs, with a copyright of CNRI | `INC/unicodeobject.h` 4 to 54, and the same kind in `PY/xmlrpc/client.py` 54 to 86. The tool work counts six files with such a notice. `researcher` did not read the other four |
| The notice of Vinay Sajip | the head of `PY/logging/handlers.py` |

The other parts that name a source are case 1. Most are code of Python in packages of Python. The license files of `anyio`, `cffi`,
`charset-normalizer`, `python-dateutil`, `pydantic` and `urllib3` hold no text of the PSF for it. The image holds one, in `PY/LICENSE.txt`.
**That file names none of the parts of Python in the table above.**

**No case given: the "SMAIL GENERAL PUBLIC LICENSE"** in `DOC/debianutils`, for `savelog`. SPDX says that it is
[not approved by the Open Source Initiative](https://raw.githubusercontent.com/spdx/license-list-data/main/json/details/SMAIL-GPL.json), and the
page of the Free Software Foundation does not name it. Whether it is free is unverified.

**No case given: the notices of Unicode** in `gcc-12-base` (line 1464), `libidn2-0` (80 to 97) and `perl-base` (154, 1236, and 2369 to 2385). No limit
on the use was seen. The copy in `perl-base` is worded as an agreement: "AGREE TO BE BOUND". It was not compared with the text of Unicode-DFS-2016.

**The web pages.** All links of this section were opened on 2026-12-30, by the note of `researcher`. They came through a tool that gives a summary or an extract, and not the whole page. Where a row says
"search result", only that was seen.

**Limits of this read.** A search by words does not find a copied part with none of these
words. Most license files were read by search or at the needed places. The compiled files were not read: whether a part is compiled in
is an inference. The lists of parts were read only at the matched places.

### Where the reads differ

Both readings stand here. Nobody has decided between them. Some rows are on the same place, and others on the same kind of
text in two places. `implementer` made this comparison from the four notes. It may have missed some.

| What | One read | Another read |
|---|---|---|
| Parts of Perl whose terms Debian assumes | Case 4 in the reads of the references and of the words | Case 4 too in the read of the other keys. It adds that by the sentence of `AGENTS.md`, "A file with no notice of its own counts as under the license of its package", they would be case 2 |
| Notices of Kerberos with the constraint on export | Code of Apple, line 475: `HPND-export-US`, by inference, case 2 | The notice for `ksu`, line 816: `HPND-export-US-acknowledgement`, case 3, because no rating was found. No read gave a case to the three others with the same constraint, from lines 124, 883 and 1142 |
| "used with permission" in `requests` and `pip` | The references: case 4, no terms named | The other keys: case 1, because the file is of `requests`, under Apache-2.0, and Werkzeug is BSD-3-Clause today |
| `DOC/liblzma5` 179, tables that a program made, "License: none" | The other keys: case 1, because line 23 says "liblzma is in the public domain" | The words: case 4 |
| The license file of `mssql-python`, which excepts files for Windows | The references: case 1, because those files were not found in the image | The other keys: case 3, for what the line points to |
| A pointer to the whole stack of the terms of Python | The references, for `typing_extensions` and `distlib`: case 2, as Python-2.0 | The other keys, for the manual page of Python: case 1, with the older agreements left to step 5. The words: case 1 for code of Python in `typing_extensions` |
| `pkcs11.h` of g10 Code | The references, for Kerberos: the words follow `FSFULLR`, and case 2 if it counts as that. Case 3 as it stands | The collective keys, for `libp11-kit0`: the words are `FSFULLRWD`, which has no rating. Case 3. `implementer` read both notices: the two paragraphs are the same, also the one on no warranty |
| A rating of "Lead" by the Blue Oak Council | The references, the collective keys and the words take it for a rating | The other keys names it as a reason for doubt: the Council says that such a license lacks "one or more essential elements" |
| A statement of public domain by the authors | The collective keys, for `dpkg`: case 2 | The other keys, for `doctest.py` and `liblzma5`, and the words, for `tzdata`: case 1 |
| Short permission notices that are near to HPND and have other words | The words, for Secret Labs and Vinay Sajip: case 2, by inference | The collective keys, for `platform.py` of eGenix: case 3, because the text is not the same and no rating was found |
| Terms that say that who takes the software accepts them | The references, for OpenVision: case 3, "a company's terms with acceptance; no rating found" | The words, for Secret Labs: case 2, by inference. That notice says "By obtaining, using, and/or copying this software", which `implementer` read |

The page of the Free Software Foundation opened for the reads of the collective keys and of the words, and not for the other two. So
these two rest on the marks of SPDX, or call such a rating unverified. The read of the collective keys found no entry for
Latex2e on that page: "It is not a proof."

## What part C adds

Syft 1.58.0 ran over the unpacked image on 2026-12-30, in the same sandbox, without the runtime of the SDK and the compiled files of the driver of Microsoft. It names the same 103 packages of Debian as `dpkg-query -W`,
and the same 41 packages of Python and `pip`, with no difference. Its licenses for Debian do not replace those of this note, because it keeps only the first word of a line `License:`, and no compiled file that it read holds a list of its parts.
The note: `docs/research/research_notes/成熟方案调研/what_syft_holds_and_what_it_finds.md`.

## Who read what

- **Read by a tool.** ScanCode Toolkit read 8,315 files of the new image and `LICENSE.md` of
  the runtime. `jq` read the four lists of parts. `grep` searched 3,430 text files for words of origin,
  and these with the copyright files for words on limits. `file` named the kind of each file but those of the runtime.
  `strings` looked at the compiled files of the wheels and at three modules of Python. In the second pass `packaging`, `importlib.metadata` and
  `debian-inspector` read the names of the wheels, the files `RECORD` and the files `status`.
- **Read by `implementer` itself.** `LICENSE.md` of the runtime. The copyright file of `libxcrypt`. The terms of
  the ODBC driver in part. `libs/LICENSING`. The license file of `mssql-python`. A few lines of other files, where this note
  names them, also in the second pass, for "Where the reads differ". In the third pass: section 4 of the terms of the driver, the notice of Unicode in `perl-base`, and the notices of Kerberos with "WITHIN THAT CONSTRAINT". `implementer` is an agent.
- **Read by `researcher`.** Four agents, which wrote four notes. The first read 191 of the 192 places with an unknown reference. The second read 60 of
  the 75 places of 14 other keys, `LICENSE.md` of the runtime, and public pages on the parts with no license named. The third read 45 of the
  46 places with a collective key. The fourth read the 1,262 lines with words of origin and the 103 lines on limits, and the
  files around the lines that name a source. Each read many of the license files only in part.
- **Read by `reviewer`.** The change of parts A and B, on the commit `c5dd4d9`. This note takes from it: section 4 b of the terms of the driver, and the notice of Unicode in `perl-base`.
- **Not read by anyone.** The folder of the runtime but for `LICENSE.md`. The inside of the 826 compiled files. The 17 marked places in compiled files, of which only
  the text in the list was seen. The places of the other 113 keys, as a group. The files of the 1,128
  lines that were judged plain from the list. The search for words of origin did not look at the files of the packages of Debian. The files of the old images, of which only
  lists and hashes were compared.

## The small files of this read

The whole paths are shortened to `W`, `S`, `T`, `I` and `O`.

### The scan of the image

`T/scripts/scan_image.sh`. The files `scan_with_times.sh` and `no_network.sb` were not changed.

```zsh
#!/bin/zsh
# scan_image.sh <name> <limit in seconds> <folder>: scan_with_times.sh that also reads the records of packages, and leaves out the runtime of the SDK.
set -eu
T=/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial
start=$(date +%s)
env -i HOME=$T/home PATH=/usr/bin:/bin TMPDIR=$T/tmp SCANCODE_CACHE=$T/cache \
  SCANCODE_TEMP=$T/tmp SCANCODE_TMP=$T/tmp LANG=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
  sandbox-exec -f $T/scripts/no_network.sb perl -e 'alarm shift; exec @ARGV' $2 \
  $T/env/bin/scancode --no-check-version --license --license-text --info --processes 6 --timing --timeout 1200 \
  --system-package --package --ignore '*/product/copilot-runtime' \
  --json-pp $T/results/$1.json $3 > $T/results/$1.log 2>&1
echo "$1: ended without error, $(( $(date +%s) - start )) seconds" | tee -a $T/results/times.log
```

### The lists of Debian, and the copyright files

```sh
cut -f1 S/lists/debian_true.tsv | while read p; do f=I/usr/share/doc/$p/copyright; if [ -L I/usr/share/doc/$p ]; then echo "$p: folder is a link to $(readlink I/usr/share/doc/$p)"; elif [ -L $f ]; then echo "$p: link to $(readlink $f)"; elif [ ! -f $f ]; then echo "$p: missing"; fi; done
jq -r '.packages[]|select(.type=="deb")|[.name,.version]|@tsv' T/results/image_amd64.json | sort > S/lists/debian_scancode.txt
diff S/lists/debian_scancode.txt <(cut -f1,2 S/lists/debian_true.tsv | sort)
jq -c -L S/config --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json --rawfile true S/lists/debian_true.tsv -f S/config/debian_packages.jq T/results/image_amd64.json > S/lists/debian_packages.jsonl
jq -s -r 'group_by(.expression)|sort_by(.[0].name)[]|select(.[0].outside!=[])|"| \(map("`"+.name+"`")|join(", ")) | \(map(.version)|unique|join(", ")) | \(.[0].outside|map("`"+.+"`")|join(", ")) |"' S/lists/debian_packages.jsonl
```

`S/config/image.jq`, which the other filters use:

```jq
# Helpers for the result of the scan of the image.
# The path inside the image, without the name of the scanned folder.
def path_in_image: sub("^[^/]+/"; "");
# The package that the tool names for a file: type, name and version, without the number that the tool makes up for each scan.
def owners: [(.for_packages // [])[] | sub("^pkg:"; "") | sub("[?].*$"; "") | gsub("%2[bB]"; "+")] | unique;
# Every key of an expression.
def keys_of: [scan("[A-Za-z0-9.+_-]+")] | map(select(ascii_downcase | IN("and", "or", "with") | not));
def all_keys: [.detected_license_expression // empty] + [.license_detections[].matches[].license_expression] + [.license_clues[]?.license_expression // empty]
  | map(keys_of) | add // [] | unique;
```

`S/config/debian_packages.jq`:

```jq
# One line for each package of Debian: the keys and the whole expression of its copyright file. A folder that is a link is read at the place that it points to.
include "image";
$list[0] as $list
| ([.files[] | select(.type == "file") | {key: (.path | path_in_image), value: .}] | from_entries) as $by_path
| {"libgcc-s1": "gcc-12-base", "libstdc++6": "gcc-12-base", "libncursesw6": "libtinfo6"} as $links
| ($true | split("\n") | map(select(. != "") | split("\t")))[]
| .[0] as $name | .[1] as $version
| ($by_path["usr/share/doc/\($links[$name] // $name)/copyright"]) as $file
| {name: $name, version: $version, read_at: ($links[$name] // $name), found: ($file != null),
   keys: (if $file then ($file | all_keys) else [] end), expression: $file.detected_license_expression}
| .outside = (.keys - $list.allowed)
```

### The findings outside the list

```sh
jq -c -L S/config --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json -f S/config/findings_outside_the_list.jq T/results/image_amd64.json > S/lists/findings_outside.jsonl
jq -c --rawfile owner S/lists/owner_by_dpkg.tsv -f S/config/owner_from_dpkg.jq S/lists/findings_outside.jsonl > S/lists/findings_with_owner.jsonl
jq -r '(.outside+.only_for_a_part)[] as $k|[$k,(if .package!="" then (.package|sub("deb/debian/";"deb/")|sub("@.*$";"")|sub(" \\(by.*$";"")) else "no package" end),.path]|@tsv' S/lists/findings_with_owner.jsonl | sort > S/lists/keys_package_file.tsv
```

`S/config/findings_outside_the_list.jq`:

```jq
# For each file: the keys that the scan found, less the keys of the list of AGENTS.md. The two groups of that list stay apart.
include "image";
$list[0] as $list
| .files[] | select(.type == "file")
| all_keys as $found
| ($found - $list.allowed) as $outside
| select($outside != [])
| {package: (owners | join(" ")), path: (.path | path_in_image),
   outside: ($outside - $list["allowed only for a part inside a package"]),
   only_for_a_part: ($outside - ($outside - $list["allowed only for a part inside a package"])),
   expression: .detected_license_expression,
   matches: [((.license_detections[].matches[] | . + {place: "detection"}), (.license_clues[]? | . + {place: "clue"}))
             | (.license_expression | keys_of) as $here | select($here - $list.allowed != [])
             | {place, terms: .license_expression, from_file, start_line, end_line, score, rule: .rule_identifier, text: (.matched_text // "" | .[0:300])}]}
```

`S/config/owner_from_dpkg.jq` names the package of Debian where the tool names none:

```jq
($owner | split("
") | map(select(. != "") | split("	") | {key: .[0], value: .[1]}) | from_entries) as $by_dpkg
| if .package == "" and $by_dpkg[.path] then .package = "deb/\($by_dpkg[.path]) (by the list of dpkg)" else . end
```

### The summary of the scan

```sh
jq '[.files[]|select(.type=="file")] as $f|{files:($f|length),errors:([$f[]|select((.scan_errors|length)>0)]|length),found:([$f[]|select(.detected_license_expression)]|length)}' T/results/image_amd64.json
jq -r '.files[]|select((.scan_errors|length)>0)|[.path,(.scan_errors|join(" "))]|@tsv' T/results/image_amd64.json
jq -r '.files[]|select(.type=="file")|[([.scan_timings[]?]|add//0),.path]|@tsv' T/results/image_amd64.json | sort -rn | head -12
(cd I; find . -type f | sed 's#^\./##' | LC_ALL=C sort) > S/lists/all_files.txt
```

### The packages of Python

`importlib.metadata` reads the fields of `METADATA` and the lines `Tag:` of `WHEEL`:

```sh
# for each of the three images <tag>
uv run --no-sync --project W/backend python S/scripts/python_metadata.py S/volume/<tag> product/backend/.venv/lib/python3.13/site-packages usr/local/lib/python3.13/site-packages | LC_ALL=C sort > S/lists/python_metadata_<tag>.tsv
cut -f1-3 S/lists/python_metadata_<tag>.tsv > S/lists/python_<tag>.tsv
# the packages of the product in the new image, without the column of the folder
grep '^\./product/' S/lists/python_metadata_amd64-task9-f4e2631.tsv | cut -f2- > S/lists/python_metadata.tsv
```

The first pass took these lists with `grep`. The third pass made them again: `python_metadata.tsv` and the three lists `python_<tag>.tsv` have the same lines as before, and only the order of the lines differs.

`S/scripts/python_metadata.py`:

```python
"""python_metadata.py <image> <folder of packages> ...: one line for each package of Python: folder, name, version, the lines Tag: of WHEEL, and what METADATA says of the license."""
import sys
from email.parser import HeaderParser
from importlib.metadata import distributions
from pathlib import Path

image = Path(sys.argv[1])
for folder in sys.argv[2:]:
    for package in distributions(path=[str(image / folder)]):
        fields = package.metadata
        # WHEEL has the same form as METADATA: a name, a colon and a value on each line.
        tags = HeaderParser().parsestr(package.read_text("WHEEL")).get_all("Tag", [])
        # Of a classifier such as "License :: OSI Approved :: MIT License" the list needs the last part, the name.
        classifiers = [line.split(" :: ")[-1] for line in fields.get_all("Classifier", []) if line.startswith("License ::")]
        print("./" + folder, fields["Name"], fields["Version"], ",".join(sorted(tags)), fields.get("License-Expression", ""),
              fields.get("License", "").partition("\n")[0], ",".join(classifiers), ",".join(fields.get_all("License-File", [])), sep="\t")
```

Then:

```sh
jq -c -L S/config --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json -f S/config/python_packages.jq T/results/image_amd64.json > S/lists/python_packages.jsonl
jq -r '.components[]?|[.name,.version,([.licenses[]?|(.expression//.license.id//.license.name)]|join(" ; "))]|@tsv' <list of parts>
```

`packaging` brings the names of the wheels to tags: one line for each name, version and tag. `S/lists/wheel_tags_installed.txt` has the lines `Tag:` in the same form, with the
names in small letters and with `-`, as `packaging` writes them. The first pass split the names with a loop of the shell. The lists are the same.

```sh
jq -Rr 'split("\t") | (.[0] | ascii_downcase | gsub("[-_.]+"; "-")) as $name | .[1] as $version | .[2] | split(",")[] | [$name, $version, .] | @tsv' S/lists/python_metadata.tsv | LC_ALL=C sort > S/lists/wheel_tags_installed.txt
uv run --no-sync --project W/backend python S/scripts/wheel_tags.py S/lists/wheels_selected.txt | LC_ALL=C sort > S/lists/wheel_tags_by_packaging.txt
diff S/lists/wheel_tags_by_packaging.txt S/lists/wheel_tags_installed.txt
```

`S/scripts/wheel_tags.py`:

```python
"""wheel_tags.py <list of wheels>: one line for each tag of each wheel, as `packaging` reads the name of the file."""
import sys
from pathlib import Path

from packaging.utils import parse_wheel_filename

for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if line.endswith(".whl"):
        name, version, _build, tags = parse_wheel_filename(line.split()[-1])
        for tag in tags:
            print(name, version, tag, sep="\t")
```

`S/config/python_packages.jq`:

```jq
# One line for each package of Python: what its metadata names, and what the scan found in its license files and in its other files.
include "image";
def terms: [.[] | .detected_license_expression // "no text found"] | unique;
$list[0] as $list
| [.files[] | select(.type == "file") | . + {place: (.path | path_in_image)}] as $files
| .packages[] | select(.type == "pypi") | . as $p
| ($p.datafile_paths[0] | path_in_image) as $record
| select($record | endswith(".dist-info/METADATA"))
| [$files[] | select((.for_packages // []) | index($p.package_uid))] as $mine
| ([$mine[] | select(.place | test("(^|/)(licen[sc]|copying|unlicense|notice|authors)[^/]*$|MICROSOFT_[^/]*LICENSE[.]txt$"; "i")) | select(.place | test("[.](py|pyc)$") | not)]) as $license_files
| {name: $p.name, version: $p.version, metadata: $p.extracted_license_statement, metadata_keys: $p.declared_license_expression,
   license_files: [$license_files[] | {path: (.place | sub("^.*site-packages/"; "")), terms: .detected_license_expression}],
   other_terms: [$mine[] | select(.place as $x | [$license_files[].place] | index($x) | not) | .detected_license_expression // empty] | unique,
   lists_of_parts: [$mine[].place | select(test("/sboms/")) | sub("^.*site-packages/"; "")],
   compiled: [$mine[].place | select(test("[.]so([.0-9]*)$|[.]exe$|[.]rll$")) | sub("^.*site-packages/"; "")],
   files: ($mine | length),
   outside: ([$mine[] | all_keys] | add // [] | unique - $list.allowed)}
```

`S/config/python_table.jq` makes the rows of the table. The row of `mssql-python-odbc` was then changed by hand: the filter leaves out the files of Microsoft and writes "none" for the license files.

```sh
grep -o '[^ ]*\.whl$' S/lists/wheels_selected.txt > S/lists/wheels.txt
jq -r --rawfile wheels S/lists/wheels.txt --rawfile metadata S/lists/python_metadata.tsv -f S/config/python_table.jq S/lists/python_packages.jsonl | sort -f
```

```jq
# The rows of the table of the packages of Python in the note.
($wheels | split("\n") | map(select(. != "")) | map({key: (split("-")[0] | ascii_downcase), value: .}) | from_entries) as $wheel
| ($metadata | split("\n") | map(select(. != "") | split("\t")) | map({key: (.[0] | ascii_downcase | gsub("[-.]"; "_")), value: ([.[3], .[4], (if .[3] == "" and .[4] == "" then .[5] else "" end)] | map(select(. != null and . != "")) | first // "none named")}) | from_entries) as $terms
| select(.name != "pip")
| (.name | ascii_downcase | gsub("[-.]"; "_")) as $key
| "| `\(.name)` | \(.version) | `\($wheel[$key] | sub("^[^-]*-[^-]*-"; "") | sub("[.]whl$"; ""))` | \($terms[$key]) | \([.license_files[] | select(.path | test("MICROSOFT|LICENSING") | not) | "`\(.path | split("/")[-1])`: \(.terms // "no text found")"] | if length == 0 then "**none**" else join("; ") end) | \(.compiled | length) | \(.lists_of_parts | length) |"
```

### The files that no package owns

```zsh
jq -r -L S/config 'include "image"; .files[]|select(.type=="file" and ((.for_packages//[])|length==0))|.path|path_in_image' T/results/image_amd64.json | LC_ALL=C sort > S/lists/no_package_by_scancode.txt
cat I/var/lib/dpkg/info/*.list | sed -E 's#^/##; s#^(lib|lib64|bin|sbin)/#usr/\1/#' | LC_ALL=C sort -u > S/lists/named_by_dpkg.txt
uv run --no-sync --project W/backend python S/scripts/files_of_records.py I product/backend/.venv/lib/python3.13/site-packages usr/local/lib/python3.13/site-packages | LC_ALL=C sort -u > S/lists/named_by_record_metadata.txt
LC_ALL=C sort -u S/lists/named_by_dpkg.txt S/lists/named_by_record_metadata.txt | LC_ALL=C comm -23 S/lists/all_files.txt - > S/lists/no_package_by_metadata.txt
LC_ALL=C comm -23 S/lists/no_package_by_scancode.txt S/lists/no_package_by_metadata.txt > S/lists/only_records_name.txt
for f in I/var/lib/dpkg/info/*.list; do n=$(basename $f .list); n=${n%%:*}; sed -E 's#^/##; s#^(lib|lib64|bin|sbin)/#usr/\1/#' $f | grep -v '^\.*$' | awk -v n=$n '{print $0"\t"n}'; done > S/lists/owner_by_dpkg.tsv
(cd I; find . -path ./product/copilot-runtime -prune -o -type f -print0 | xargs -0 file --separator '|' -N) > S/lists/file_types.txt
grep -E '\| *(ELF|PE32|Mach)' S/lists/file_types.txt | cut -d'|' -f1 | sed 's#^\./##' | LC_ALL=C sort > S/lists/compiled_files.txt
```

`S/scripts/files_of_records.py`:

```python
"""files_of_records.py <image> <folder of packages> ...: every file that a RECORD names and that is there, as its path inside the image."""
import os
import sys
from importlib.metadata import distributions

image = os.path.realpath(sys.argv[1])
for folder in sys.argv[2:]:
    for package in distributions(path=[os.path.join(image, folder)]):
        for file in package.files or []:
            print(os.path.relpath(os.path.normpath(package.locate_file(file)), image))
```

### The comparisons of the images

`debian-inspector` reads the file `status`, in the sandbox of the scanner. It gave 103 packages for each of the three
images. The first pass read the file with `awk`. `diff` showed no line between the two, for any
of the three images. The line with `cut` first ran on the list of `awk`. The third pass ran it on this one, and the result is the same, byte for byte.

```zsh
# for each image <tag>
env -i HOME=T/home PATH=/usr/bin:/bin TMPDIR=T/tmp LANG=en_US.UTF-8 sandbox-exec -f T/scripts/no_network.sb T/env/bin/python -I -B T/scripts/debian_status.py S/volume/<tag>/var/lib/dpkg/status | sort > S/lists/debian_status_by_inspector_<tag>.tsv
cut -f1-2 S/lists/debian_status_by_inspector_<tag>.tsv > S/lists/debian_<tag>.txt
(cd S/volume/<tag>; find . -path ./product/copilot-runtime/prebuilds -prune -o -type f -print0 | sort -z | xargs -0 shasum -a 256 | awk '{h=$1;sub(/^[0-9a-f]+  \.\//,"");print $0"\t"h}' | LC_ALL=C sort) > S/lists/hashes_<tag>.tsv
grep -i -E '(^|/)(usr/share/doc|usr/share/common-licenses)/|(licen[sc]|copying|notice|authors|copyright|third.?party)[^/	]*	' S/lists/hashes_<tag>.tsv > S/lists/license_files_<tag>.tsv
# for each pair <one> and <two>; the list python_<tag>.tsv is made under "The packages of Python"
diff S/lists/debian_<one>.txt S/lists/debian_<two>.txt
diff S/lists/python_<one>.tsv S/lists/python_<two>.tsv
diff S/lists/license_files_<one>.tsv S/lists/license_files_<two>.tsv
LC_ALL=C comm -3 S/lists/tar_<one>.txt S/lists/tar_<two>.txt > S/lists/paths_<one>_against_<two>.txt
LC_ALL=C join -t'	' S/lists/hashes_<one>.tsv S/lists/hashes_<two>.tsv | awk -F'\t' '$2!=$3{print $1}' > S/lists/other_content_<one>_against_<two>.txt
# the name of the CPU taken out of the paths, before the last comm
sed 's/x86_64-linux-gnu/CPU-linux-gnu/g; s/aarch64-linux-gnu/CPU-linux-gnu/g; s/x86-64/CPU/g;s/x86_64/CPU/g; s/aarch64/CPU/g; s#/arm64/#/CPU/#g; s/:amd64\./:CPU./; s/:arm64\./:CPU./;s/linux-x64/linux-CPU/;s/linux-arm64/linux-CPU/'
```

`T/scripts/debian_status.py`:

```python
"""debian_status.py <status file>: name, version, architecture and status of each package that dpkg records."""
import sys

from debian_inspector.debcon import get_paragraphs_data_from_file

for package in get_paragraphs_data_from_file(sys.argv[1]):
    print(package["package"], package["version"], package["architecture"], package["status"], sep="\t")
```

### The category of each license key

```sh
zsh T/scripts/license_references.sh image_amd64 image_amd64_with_references
jq -r --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json '.license_references[]|select(.key as $key|$list[0].allowed|index($key)|not)|[.key,.spdx_license_key,.category]|@tsv' T/results/image_amd64_with_references.json | LC_ALL=C sort > S/lists/keys_with_category_by_option.tsv
cut -f1-3 O/keys_with_category.tsv | LC_ALL=C sort > S/lists/keys_with_category_by_script.tsv
diff S/lists/keys_with_category_by_option.tsv S/lists/keys_with_category_by_script.tsv
```

`T/scripts/license_references.sh`:

```zsh
#!/bin/zsh
# license_references.sh <saved result> <new result>: adds what the scanner's own data says of each license to a saved result. It reads no file of the image again.
set -eu
T=/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial
env -i HOME=$T/home PATH=/usr/bin:/bin TMPDIR=$T/tmp SCANCODE_CACHE=$T/cache \
  SCANCODE_TEMP=$T/tmp SCANCODE_TMP=$T/tmp LANG=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
  sandbox-exec -f $T/scripts/no_network.sb \
  $T/env/bin/scancode --no-check-version --from-json $T/results/$1.json --license-references \
  --json-pp $T/results/$2.json > $T/results/$2.log 2>&1
```

`O/keys_with_category.tsv` is the list of the older script of the main agent. The two last lines of the first block only hold the new list against it. Nothing else needs it.

### The places that `researcher` read

The keys come from the categories, and the places from `S/lists/findings_with_owner.jsonl`:

```sh
awk -F'\t' '$3 !~ /^(Permissive|Copyleft|Copyleft Limited|Public Domain)$/ {print $1}' S/lists/keys_with_category_by_option.tsv > S/lists/keys_to_read.txt
printf 'other-permissive\nother-copyleft\n' > S/lists/keys_collective.txt
jq -r -L S/config --rawfile wanted S/lists/keys_to_read.txt -f S/config/places_of_keys.jq S/lists/findings_with_owner.jsonl | LC_ALL=C sort > S/lists/places_to_read.tsv
awk -F'\t' '$1 == "unknown-license-reference"' S/lists/places_to_read.tsv > S/lists/places_unknown_references.tsv
awk -F'\t' '$1 != "unknown-license-reference"' S/lists/places_to_read.tsv > S/lists/places_other_keys.tsv
jq -r -L S/config --rawfile wanted S/lists/keys_collective.txt -f S/config/places_of_keys.jq S/lists/findings_with_owner.jsonl | LC_ALL=C sort > S/lists/places_collective_keys.tsv
```

They give 15 and 2 keys, and 267, 192, 75 and 46 places. The main agent had picked the places with commands that nobody kept. These commands were written in the third pass. `cmp` shows no difference
between their four lists of places and those in `O`, which the agents read.

`S/config/places_of_keys.jq`:

```jq
# One line for each place of the keys that are wanted: the wanted keys, the package, the file, the lines, the score, detection or clue, and the start of the text.
include "image";
($wanted | split("\n")) as $wanted
| . as $file | .matches[]
| (.terms | keys_of | unique | map(select(IN($wanted[])))) as $keys
| select($keys != [])
| [($keys | join(",")), $file.package, $file.path, .start_line, .end_line, .score, .place, (.text | gsub("[\n\t]+"; " ") | .[0:220])]
| @tsv
```

### The words of origin and the words of limits

`S/scripts/words_of_origin.sh`, started with `I` and `S/lists`:

```zsh
#!/bin/zsh
# words_of_origin.sh <folder of the image> <folder for the lists>: the search for strong words of origin in the text files of the packages of Python, pip and Python itself. It judges nothing.
set -u
cd $1
strong='copied from|copy of|modified copy of|derivative|derived from|adapted from|ported from|port of|taken from|borrowed from|forked from|fork of|lifted from|based on|same as|retrieved from'
find product/backend/.venv/lib/python3.13/site-packages usr/local -type f | sort > $2/files_python_and_pip.txt
grep -v -E '\.(pyc|so|exe|whl|rll|a)$|\.so\.[0-9.]+$|^usr/local/bin/python3\.13$' $2/files_python_and_pip.txt > $2/files_for_the_word_search.txt
tr '\n' '\0' < $2/files_for_the_word_search.txt | xargs -0 env LC_ALL=C grep -a -H -n -i -E $strong | LC_ALL=C cut -c1-600 > $2/words_strong.txt
LC_ALL=C grep -v -i -E '(im|ex)ported from|obtain a copy of|obtaining a copy of|a copy of this software|gets a copy of|readable copy of the attribution|based on \(or derived from\)' $2/words_strong.txt | LC_ALL=C grep -v -i -E '/(licen[sc]e|copying|notice|thirdpartynotice)[^/:]*:[0-9]+:.*derivative work' > $2/words_strong_without_set_phrases.txt
for list in words_strong words_strong_without_set_phrases; do
  LC_ALL=C cut -d: -f1 $2/$list.txt | sed -E 's#^product/backend/\.venv/lib/python3\.13/site-packages/([^/]+).*#\1#; s#^usr/local/lib/python3\.13/site-packages/pip/_vendor/([^/]+).*#pip: \1#; s#^usr/local/lib/python3\.13/site-packages/pip.*#pip#; s#^usr/local.*#Python itself#' | sort | uniq -c | sort -rn > $2/${list}_by_package.txt
  echo "$list: $(wc -l < $2/$list.txt) lines in $(wc -l < $2/${list}_by_package.txt) packages"
done
```

The second search ran in `I`, over the same files, the copyright files and `usr/share/common-licenses`. The third pass made it again: the same 103 lines, in another order.

```sh
cd I
{ cat S/lists/files_for_the_word_search.txt; find usr/share/doc -name copyright -type f | LC_ALL=C sort; find usr/share/common-licenses -type f | LC_ALL=C sort; } | tr '\n' '\0' | LC_ALL=C xargs -0 grep -a -H -n -i -E 'non-?commercial|personal use only|proprietary|used with permission|terms of use|no license|License: none|license.{0,20}unknown|unknown.{0,20}licen|internal use|academic|research purposes|evaluation purposes' | LC_ALL=C cut -c1-600 > S/lists/words_of_limits.txt
```

## New files in the folder of the trial

- `T/scripts/scan_image.sh`, and of the second pass `debian_status.py` and `license_references.sh`
- `T/inputs/runtime_license/LICENSE.md`, a copy
- `T/results/`: `image_small_trial`, `image_amd64` and `image_runtime_license`, each with `.json` and `.log`,
  and three lines in `times.log`. Of the second pass: `image_amd64_with_references`, with `.json` and `.log`
- Changed by the tool itself: `packagedcode/data/cache/package_patterns_index/index_cache` in `T/env`, and
  a lock file in `T/cache`. A `.pyc` file of `packaging` in `T/env` is new.

Of the third pass, in `S`: `scripts/python_metadata.py`, `config/places_of_keys.jq` and `fix_round/`, with the lists that were made again.

In `S`: `build/`, `tar/`, `lists/`, `config/`, `scripts/`, `page/`, `note/`, `fix_round/`, and the disk image
`image_files.sparsebundle`, attached at `S/volume`, with the files of the three images, of the small trial and of the
wheel of `pip`. After a restart it is no longer attached.
