# What the image holds on Linux

Step 4 of task 9, part A. Date: 2026-12-30. The plan is in `docs/tasks.md`.

`implementer` did this work with tools: a build, an unpacking, lists, a scan and searches.
A tool can only mark a place. What it marked is not judged here. `researcher` reads the
marked places next.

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
  `LICENSE.md`. This is a gap.

## The programs

| Program | Version |
|---|---|
| Docker Desktop, with Docker Engine | 4.101.0, with 29.10.1 |
| Docker Buildx | 0.39.0 |
| ScanCode Toolkit (`scancode-toolkit-mini`) | 33.0.0 |
| uv | 0.13.10 |
| `packaging`, from the environment of the backend | 26.4 |
| Vite, and Node.js on macOS | 8.3.8, and 23.9.0 |
| `jq` | 1.7.1, as macOS has it |
| `hdiutil`, `tar`, `file`, `strings`, `shasum`, `comm`, `diff`, `join` | as macOS 15.7.8 has them |

The computer has an ARM processor. Docker runs programs for x86-64 through an emulation.
Docker keeps its images in the image store of containerd: `docker info` shows the storage
driver `overlayfs` with the driver type `io.containerd.snapshotter.v1`.

In this note `W` is the folder of the repository, `S` the scratch folder of this step, `T` the
folder of the trial of ScanCode Toolkit, and `I` the unpacked new image. The commands were
run with the whole paths.

- `S`: `/private/tmp/claude-501/s/676557744641/scratchpad/task9_step4`
- `T`: `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`
- `I`: `S/volume/amd64-task9-f4e2631`

A restart of the computer clears `S` and `T`.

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

**Syft** has not run. See "What part C adds".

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
and that is the case in the file of `gcc-12-base` only, for some of its parts. The whole expressions are in
`S/lists/debian_packages.jsonl`.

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

## The packages of Python

Folders with `.dist-info`: 41 in `product/backend/.venv/lib/python3.13/site-packages`, and one,
`pip`, in `usr/local/lib/python3.13/site-packages`. There is no other place.

**The wheel of each package.** `S/scripts/every_wheel_with_pylock.py` is a copy of the script of the
session of the night. One line differs, so that it prints every wheel:

```diff
83c83
<     for file, size in sorted(different.items(), key=lambda item: -item[1]):
---
>     for file, size in sorted(wheels.items()):
```

```sh
uv run --no-sync --project W/backend python S/scripts/every_wheel_with_pylock.py W/backend linux-x86-64-glibc-2.36 no-dev list
```

It gave 41 wheels. The tags in their names were held against the lines `Tag:` in the file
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
files `RECORD` of the 42 packages of Python. `comm` held them against the list of all 8,398 files. **2,934
files are in no record.** The groups:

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
  text inside such a file and sees little.
- 1,171 files `.pyc`. The tool finds a text of a license in 31 of them.
- 14 pictures of `idlelib`, the wheel of `pip`, `var/log/apt/eipp.log.xz`, `etc/ld.so.cache` and
  `var/cache/ldconfig/aux-cache`.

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

Nothing here is judged. Each line of the first list has the file, the lines, the score and the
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

Lines that `implementer` saw and that need a read first:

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

These are findings of tools. `researcher` has not read them yet.

**Terms that limit the use, or an agreement of a company**

- The ODBC driver of Microsoft in `mssql-python-odbc`. The owner agreed on 2026-12-06.
- The terms of Microsoft Visual Studio 2017 Tools in the same package. No file for them was found in the
  wheel for Linux.
- The license of the runtime of the SDK, `LICENSE.md`, of GitHub.

**No license is named, or it is not clear which terms hold**

- `libodbcinst.so.2`, three copies.
- `mssqlodbc.so`: its package names MIT and brings no license file.
- `microsoft-copilot-sdk`: MIT by its metadata, with no license file.
- OpenSSL 4.0.3 inside `cryptography`, and `libffi` inside `cffi`.
- `expat` and `libmpdec` inside Python.
- The programs, scripts and texts in the folder of the runtime, which nobody read.
- "Used with permission": three places in `requests`, the same three in `pip`, and three in Python.
- Parts of the source of Perl, where Debian assumes the terms, and two groups of files in `liblzma5`.

**Free or open-source terms, by their names, that the list does not have.** How each is rated was
not looked up. They are for the list of step 5.

- 101 packages of Debian, 94 with a key of the GPL, the LGPL or the GFDL. The table has them.
- CC-BY-SA 2.5 in `secure`.
- The older agreements in the license files of Python and `typing_extensions`, and the notices with texts of
  their own in Python.
- The choice in `urllib/robotparser.py`, which also offers the license of the PSF.

## For the list of step 5

Everything under "For the owner" goes into it. All of it is in the image. None of it goes
to a browser: the page is the one of step 1, and its parts are in the note of step 1.

## What `researcher` read itself

This read comes next. Nothing of it is here yet.

## What part C adds

Syft is not downloaded and has not run, so the second list of the packages of Debian is still missing.

## Who read what

- **Read by a tool.** ScanCode Toolkit read 8,315 files of the new image and `LICENSE.md` of
  the runtime. `jq` read the four lists of parts. `grep` searched 3,430 text files for words of origin,
  and these with the copyright files for words on limits. `file` named the kind of each file but those of the runtime.
  `strings` looked at the compiled files of the wheels and at three modules of Python.
- **Read by `implementer` itself.** `LICENSE.md` of the runtime. The copyright file of `libxcrypt`. The terms of
  the ODBC driver in part. `libs/LICENSING`. The license file of `mssql-python`. A few lines of other files, where this note
  names them. `implementer` is an agent.
- **Read by `researcher`.** Nothing yet.
- **Not read by anyone.** The folder of the runtime but for `LICENSE.md`. The inside of the 826 compiled files. Most of the
  texts that the scan marked. The files of the old images, of which only lists and hashes were compared.

## The small files of this read

The whole paths are shortened to `W`, `S`, `T` and `I`.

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

`S/lists/python_metadata.tsv` has the fields of `METADATA` and the lines `Tag:` of `WHEEL`, taken with
`grep`. Then:

```sh
jq -c -L S/config --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json -f S/config/python_packages.jq T/results/image_amd64.json > S/lists/python_packages.jsonl
jq -r '.components[]?|[.name,.version,([.licenses[]?|(.expression//.license.id//.license.name)]|join(" ; "))]|@tsv' <list of parts>
```

The wheel names were brought to tags with the shell, in `S/lists/wheel_tags_selected.txt`: one line for
each name, version and tag. The lines `Tag:` went into `S/lists/wheel_tags_installed.txt` in the same form.

```zsh
awk '/\.whl/{print $2}' S/lists/wheels_selected.txt | sed 's/\.whl$//' | while read w; do base=${w%-*-*-*}; rest=${w#$base-}; py=${rest%%-*}; r2=${rest#*-}; abi=${r2%%-*}; pl=${r2#*-}; for p in ${(s:.:)py}; do for q in ${(s:.:)pl}; do echo "$(echo ${base%-*}|tr 'A-Z_' 'a-z-')	${base##*-}	$p-$abi-$q"; done; done; done | LC_ALL=C sort > S/lists/wheel_tags_selected.txt
diff S/lists/wheel_tags_selected.txt S/lists/wheel_tags_installed.txt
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

`S/config/python_table.jq` makes the rows of the table:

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
for sp in product/backend/.venv/lib/python3.13/site-packages usr/local/lib/python3.13/site-packages; do for r in I/$sp/*.dist-info/RECORD; do sed -E 's/,[^,]*,[^,]*$//; s/^"(.*)"$/\1/' $r | tr -d '\r' | sed "s#^#$sp/#"; done; done | sed -E -e ':a' -e 's#/[^/.][^/]*/\.\./#/#; ta' | LC_ALL=C sort -u > S/lists/named_by_record.txt
LC_ALL=C sort -u S/lists/named_by_dpkg.txt S/lists/named_by_record.txt > S/lists/named_by_records.txt
LC_ALL=C comm -23 S/lists/all_files.txt S/lists/named_by_records.txt > S/lists/no_package_by_records.txt
LC_ALL=C comm -23 S/lists/no_package_by_scancode.txt S/lists/no_package_by_records.txt > S/lists/only_records_name.txt
for f in I/var/lib/dpkg/info/*.list; do n=$(basename $f .list); n=${n%%:*}; sed -E 's#^/##; s#^(lib|lib64|bin|sbin)/#usr/\1/#' $f | grep -v '^\.*$' | awk -v n=$n '{print $0"\t"n}'; done > S/lists/owner_by_dpkg.tsv
(cd I; find . -path ./product/copilot-runtime -prune -o -type f -print0 | xargs -0 file --separator '|' -N) > S/lists/file_types.txt
grep -E '\| *(ELF|PE32|Mach)' S/lists/file_types.txt | cut -d'|' -f1 | sed 's#^\./##' | LC_ALL=C sort > S/lists/compiled_files.txt
```

### The comparisons of the images

```zsh
# for each image <tag>
awk -F': ' '/^Package:/{p=$2}/^Status:/{s=$2}/^Architecture:/{a=$2}/^Version:/{v=$2}/^$/{if(p)print p"\t"v"\t"a"\t"s;p=""}END{if(p)print p"\t"v"\t"a"\t"s}' S/volume/<tag>/var/lib/dpkg/status | sort > S/lists/debian_status_<tag>.tsv
cut -f1-2 S/lists/debian_status_<tag>.tsv > S/lists/debian_<tag>.txt
(cd S/volume/<tag>; find . -path ./product/copilot-runtime/prebuilds -prune -o -type f -print0 | sort -z | xargs -0 shasum -a 256 | awk '{h=$1;sub(/^[0-9a-f]+  \.\//,"");print $0"\t"h}' | LC_ALL=C sort) > S/lists/hashes_<tag>.tsv
grep -i -E '(^|/)(usr/share/doc|usr/share/common-licenses)/|(licen[sc]|copying|notice|authors|copyright|third.?party)[^/	]*	' S/lists/hashes_<tag>.tsv > S/lists/license_files_<tag>.tsv
# for each pair <one> and <two>; the list python_<tag>.tsv has the name and version of each METADATA
diff S/lists/debian_<one>.txt S/lists/debian_<two>.txt
diff S/lists/python_<one>.tsv S/lists/python_<two>.tsv
diff S/lists/license_files_<one>.tsv S/lists/license_files_<two>.tsv
LC_ALL=C comm -3 S/lists/tar_<one>.txt S/lists/tar_<two>.txt > S/lists/paths_<one>_against_<two>.txt
LC_ALL=C join -t'	' S/lists/hashes_<one>.tsv S/lists/hashes_<two>.tsv | awk -F'\t' '$2!=$3{print $1}' > S/lists/other_content_<one>_against_<two>.txt
# the name of the CPU taken out of the paths, before the last comm
sed 's/x86_64-linux-gnu/CPU-linux-gnu/g; s/aarch64-linux-gnu/CPU-linux-gnu/g; s/x86-64/CPU/g;s/x86_64/CPU/g; s/aarch64/CPU/g; s#/arm64/#/CPU/#g; s/:amd64\./:CPU./; s/:arm64\./:CPU./;s/linux-x64/linux-CPU/;s/linux-arm64/linux-CPU/'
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

The second search ran in `I`, over the same files, the copyright files and `usr/share/common-licenses`:

```sh
LC_ALL=C grep -a -H -n -i -E 'non-?commercial|personal use only|proprietary|used with permission|terms of use|no license|License: none|license.{0,20}unknown|unknown.{0,20}licen|internal use|academic|research purposes|evaluation purposes'
```

## New files in the folder of the trial

- `T/scripts/scan_image.sh`
- `T/inputs/runtime_license/LICENSE.md`, a copy
- `T/results/`: `image_small_trial`, `image_amd64` and `image_runtime_license`, each with `.json` and `.log`,
  and three lines in `times.log`
- Changed by the tool itself: `packagedcode/data/cache/package_patterns_index/index_cache` in `T/env`, and
  a lock file in `T/cache`. A `.pyc` file of `packaging` in `T/env` is new.

In `S`: `build/`, `tar/`, `lists/`, `config/`, `scripts/`, `page/`, `note/`, and the disk image
`image_files.sparsebundle`, attached at `S/volume`, with the files of the three images, of the small trial and of the
wheel of `pip`. After a restart it is no longer attached.
