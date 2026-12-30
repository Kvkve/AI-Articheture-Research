# Tools that read what a container image holds, and the wheels for Linux

For task 9. Research and access date of every link: 2026-12-30. Nothing was installed, downloaded or run.

## How to read this note

- **No source was read in full as raw text.** The web tool gives a small model's summary of each page, and long pages were cut. Quotes are "in close words".
- **[page]** a link with no other mark was read through that tool. **[search]** seen in a search summary only, unverified. **[local]** read in a file of this repository. **[inference]** my own conclusion.
- Kind of evidence: **data** (registry records, source code, counts), **claim** (the maker's documents), **report** (one person or project).
- Dates after a link are publication dates. A link with no date showed none or was not dated by the tool.

## Result in short

1. No one tool answers task 9. Every tool misses something that no package manager records: Python itself (built from source into `/usr/local`), files copied in, and parts inside compiled files. [inference]
2. Try first: **`scancode-toolkit-mini` 33.0.0** (on the owner's computer already, reads the license texts) on the unpacked image, and **Syft 1.58.0** as a second, independent list of packages.
3. Do not take Syft's or Trivy's license names for Debian packages as the answer. They read mainly the `License:` lines, and Syft has a reported fault there.
4. For the image, read the built image itself, not wheels fetched apart from it. For the wheels of the checks on GitHub, the platform must be set to the right Linux level, or other wheels come.
5. A correction to the brief: the SDK's runtime binary is not inside a wheel. The `Dockerfile` downloads a release package of its own, and the SDK's wheel has 1,460,921 bytes. [local: `Dockerfile`, `backend/uv.lock`]

## Question 1. Tools for the image as a whole

| Tool | License, maintainer | Latest release | Use | Fit | What leaves the machine | Cost |
|---|---|---|---|---|---|---|
| Syft | [Apache-2.0](https://raw.githubusercontent.com/anchore/syft/main/LICENSE), Anchore | [1.58.0, 2026-12-16](https://api.github.com/repos/anchore/syft/releases/latest) | [10.1k stars](https://github.com/anchore/syft) | Good list of packages; weak on license text | Update check, [on by default](https://oss.anchore.com/docs/reference/syft/configuration/); other enrichment off by default | [28.5 MB macOS ARM, 31.8 MB Linux x86-64](https://api.github.com/repos/anchore/syft/releases/latest) |
| Trivy | [Apache-2.0](https://raw.githubusercontent.com/aquasecurity/trivy/main/LICENSE), Aqua Security | [0.77.0, 2026-12-01](https://api.github.com/repos/aquasecurity/trivy/releases/latest) | [41.5k stars](https://api.github.com/repos/aquasecurity/trivy) | Like Syft; can also classify loose text files | [Usage data unless switched off](https://trivy.dev/latest/docs/advanced/telemetry/) [local, read 2026-12-26] | [50.1 MB macOS ARM, 53.1 MB Linux](https://api.github.com/repos/aquasecurity/trivy/releases/latest) |
| ScanCode Toolkit mini | Apache-2.0 by its README; the PyPI field is empty. AboutCode | 33.0.0, 2026-12-01 [local] | 30,554 PyPI downloads a month [local] | Reads license text; reads dpkg | Asks PyPI for a new version unless `--no-check-version` [local] | Already on the computer; scan time unknown |
| ScanCode.io | [Apache-2.0](https://raw.githubusercontent.com/aboutcode-org/scancode.io/main/LICENSE), AboutCode | [38.7.0, 2026-12-29](https://api.github.com/repos/aboutcode-org/scancode.io/releases/latest) | [238 stars](https://github.com/aboutcode-org/scancode.io) | Has a built-in step that flags files of no package | Unverified | A server run by Docker or on Linux; size unverified |
| Tern | [BSD-2-Clause](https://github.com/tern-tools/tern) (project page; license file not read) | [2.12.1, 2023-07-14](https://api.github.com/repos/tern-tools/tern/releases/latest) | [1.0k stars](https://github.com/tern-tools/tern) | **No**: no release for over three years; [does not run natively on macOS](https://github.com/tern-tools/tern) | Unverified | Docker image to build oneself |
| Docker Scout (`docker scout sbom`) | [Docker Subscription Service Agreement](https://raw.githubusercontent.com/docker/scout-cli/main/LICENSE): **not an open-source license** | [1.30.0, 2026-11-20](https://api.github.com/repos/docker/scout-cli/releases/latest) | Unverified (ships with Docker Desktop) | Needs the owner's answer before any use | [Package ids and layer digests; sign-in for analysis in Desktop](https://docs.docker.com/scout/deep-dive/data-handling/) [search] | Nothing new to download if Desktop has it (unverified) |
| `docker sbom` | | [Removed in Docker Desktop 4.76.0, 2026-06-01](https://docs.docker.com/retired.md) [search] | | **Does not exist any more** | | |
| BuildKit SBOM (`docker buildx build --sbom=true`) | Runs [a scanner built on Syft](https://docs.docker.com/build/metadata/attestations/sbom/); that scanner image's license not checked | Not checked | Unverified | Syft's result, made at build time; only the last stage by default | Pulls a scanner image [inference] | Size unverified |
| OSS Review Toolkit | Apache-2.0 [local] | [102.0.0, 2026-12-17](https://api.github.com/repos/oss-review-toolkit/ort/releases/latest) | 2.1k stars [local] | **No**: its [analyzer's list](https://oss-review-toolkit.org/ort/docs/tools/analyzer) names no Debian packages and no images | Fetches sources [local] | Java; large [local] |
| debsbom | Expat (MIT) by [Debian's record](https://dfsg-new-queue.debian.org/reviews/debsbom) [search] | 0.9.0 seen, date unknown [search] | Unverified | Debian packages only; license output unverified | Has a download command [search] | Unverified |

### Does it read package data only, or the files too? What input does it take?

| Tool | Debian packages | Python packages | Files of no package | Input |
|---|---|---|---|---|
| Syft | [`/usr/share/doc/<package>/copyright`](https://raw.githubusercontent.com/anchore/syft/main/syft/pkg/cataloger/debian/package.go); a classifier only if that gave nothing (data) | `METADATA`, then license files in `.dist-info` [local] | Records [only files owned by a package by default](https://oss.anchore.com/docs/reference/syft/configuration/); a setting can change that | [Docker daemon, `docker save` archive, OCI archive or folder, registry, folder](https://oss.anchore.com/docs/guides/sbom/scan-targets/) |
| Trivy | [The same copyright file](https://raw.githubusercontent.com/aquasecurity/trivy/main/pkg/fanal/analyzer/pkg/dpkg/copyright.go); classifier only if nothing found and `--license-full` (data) | `METADATA` only [local] | [`--license-full` adds source, Markdown, text and license files](https://trivy.dev/latest/docs/scanner/license/); no list of unowned files seen (unverified) | [Docker engine, registry, or `--input` with a `docker save` file or OCI folder](https://trivy.dev/latest/docs/target/container_image/) |
| ScanCode Toolkit | [`--system-package`](https://scancode-toolkit.readthedocs.io/en/latest/reference/scancode-cli/cli-basic-options.html) reads [the status database, the file lists and the copyright file](https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/develop/src/packagedcode/debian.py); detects license text in [files that are not machine-readable](https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/develop/src/packagedcode/debian_copyright.py) (data, main branch) | Reads every file [local] | It reads them; grouping them as "no package" from the output is unverified | A folder. The image must be unpacked first |
| ScanCode.io | As ScanCode | As ScanCode | [Its image pipeline flags them](https://scancodeio.readthedocs.io/en/latest/built-in-pipelines.html) (claim) | `docker save` archive |
| Scout | Unverified | Unverified | Unverified | [Image, OCI folder, `docker save` archive, folder](https://docs.docker.com/reference/cli/docker/scout/sbom/) |

ScanCode mini already requires [`debian-inspector` and `container-inspector`](https://pypi.org/pypi/scancode-toolkit-mini/33.0.0/json) (data). So the parts that read Debian files and image layers come with it. Whether `--system-package` works in the mini install was not tried.

Each of Syft, Trivy and ScanCode can read the image without running it. `docker create` plus `docker export` gives one flat file tree without starting the image (my own knowledge, not checked). Two risks when unpacking on macOS [inference]: the default disk format does not tell upper from lower case, so Linux files can overwrite each other; and links in the archive may point outside the folder. Unpack into a new empty folder, as untrusted data.

### The SDK's runtime in the image

Syft, Trivy and ScanCode would all walk `/product/copilot-runtime` and may read the binary [inference]. The brief forbids this. Leave that folder out of each scan and read its `LICENSE.md` by hand. The options are Syft `--exclude`, Trivy `--skip-dirs` and ScanCode `--ignore` (from memory, unverified).

### Which of the eighteen tools of 2026-12-26 also read an image

- **Yes:** Trivy; Syft with [Grant](https://oss.anchore.com/docs/guides/license/getting-started/) (Grant takes Syft's list).
- **Only as an unpacked folder:** ScanCode; Provenant (whether it reads dpkg is unverified); FOSSology (upload; not checked).
- **No:** pip-licenses, pip-licenses-cli, licensecheck, liccheck, cyclonedx-py (they read a Python environment or a project), licensee, go-license-detector, REUSE, and OSS Review Toolkit for Debian. askalono and `licenseclassifier` work on files only. App-Licensecheck reads source files. [local and inference]

## Question 2. The terms of Debian packages

- **Where they are.** Debian Policy 12.5 asks [every package to hold a verbatim copy of its license in `/usr/share/doc/PACKAGE/copyright`](https://www.debian.org/doc/debian-policy/ch-docs.html), with common licenses referred to in `/usr/share/common-licenses` (claim). The slim images [keep the copyright files](https://raw.githubusercontent.com/debuerreotype/debuerreotype/master/scripts/.slimify-includes) when they drop the other documentation (data).
- **The machine-readable format** ([specification](https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/)) is [optional](https://www.debian.org/doc/debian-policy/ch-docs.html).
- **How common.** The [data file of trends.debian.net](https://trends.debian.net/copyright_testing.csv) has on 2026-08-01: 37,016 in the format, 1,856 in the old form (data). That is about 95 percent (my division). The file name says "testing", so it is not the release `bookworm` of the image. That release's share is unverified.
- **Ready readers:** ScanCode; [`debian-inspector`](https://pypi.org/pypi/debian-inspector/json) 31.1.1 of 2025-10-02, Apache-2.0 AND BSD-3-Clause AND MIT, which also repairs near-miss files (claim); [`python-debian`](https://pypi.org/pypi/python-debian/json) 1.2.0 of 2026-12-29, **GPL-2.0-or-later, outside the list**. Debian's own [review tools](https://wiki.debian.org/CopyrightReviewTools) (licenserecon, decopy, cme) check a source package, not an image [inference]; their licenses were not checked.
- **Completeness: what speaks against.** Comments of July 2026 on [an LWN article](https://lwn.net/Articles/1085900/) (reports): the file is "only a summary"; the format describes the source package, while the installed package can differ, for example with statically linked parts or left-out files. It is "unclear" how many files do not fully comply ([LWN, 2026-07-28](https://lwn.net/Articles/1084499/)). So a source package's terms can name more than the image holds, and a part built into a binary can be missing [inference].

## Question 3. The wheels for Linux, with no install

`backend/uv.lock` records address, SHA-256 and size of each wheel [local]. It has 68 `name =` entries, and `evaluation/uv.lock` has 131 [local; the counts include the project itself].

**Step 1, the list with hashes** ([reference](https://docs.astral.sh/uv/reference/cli/); [export](https://docs.astral.sh/uv/concepts/projects/export/)):

```
uv export --format requirements.txt --frozen --no-emit-project --output-file <file>
```

Hashes are written by default. Add `--no-dev` for only what the image holds. Without it the tools of the checks are in. Run it in `evaluation/` for that lock file.

**Way A, `pip download`** ([documentation, pip 26.3.1](https://pip.pypa.io/en/stable/cli/pip_download/); [26.3.1 released 2026-12-10, 2.0 MB, MIT](https://pypi.org/project/pip/26.3.1/)):

```
pip download -r <file> --require-hashes --no-deps --only-binary=:all: \
  --python-version 3.13 --implementation cp --abi cp313 \
  --platform manylinux_2_36_x86_64 --platform manylinux_2_34_x86_64 \
  --platform manylinux_2_28_x86_64 ... --platform manylinux2014_x86_64 -d <folder>
```

- `--platform` needs `--only-binary=:all:` or `--no-deps` (claim). In hash mode [every requirement must be pinned and hashed](https://pip.pypa.io/en/stable/topics/secure-installs/).
- **Trap 1.** One `--platform manylinux_2_36_x86_64` does **not** take older levels such as `manylinux_2_28`. [pip's code](https://raw.githubusercontent.com/pypa/pip/main/src/pip/_internal/utils/compatibility_tags.py) widens only the old names (data), and [a thread of 2026](https://discuss.python.org/t/pip-download-platform-is-not-matching-compatible-wheels/105915) says to repeat the option (report). So name every level that the lock file has.
- **Trap 2.** [Environment markers are judged for the computer that runs pip](https://github.com/pypa/pip/issues/11664), not for the target (report; issue of 2022, still open). The backend lock's platform markers that I saw name only `win32` and `emscripten` [local], so the harm on a Mac looks small [inference]. The evaluation lock was not checked.
- That `--abi cp313` still takes `abi3` wheels is my own knowledge, unverified.
- For ARM, use the `aarch64` names.

**Way B, `uv pip install` into an empty folder** (`uv pip` has [no `download` command](https://docs.astral.sh/uv/reference/cli/)):

```
uv pip install -r <file> --require-hashes --no-deps --only-binary :all: \
  --python-version 3.13 --python-platform x86_64-manylinux_2_36 --target <folder>
```

- uv judges wheels for the named target. **Trap:** `x86_64-unknown-linux-gnu` means [`manylinux_2_28`](https://docs.astral.sh/uv/reference/cli/). The image's Debian 12 has glibc 2.36 (my own knowledge), and the lock file has `manylinux_2_34` wheels for `cryptography` and `mssql_python_rs` [local]. With the default, other files would be read than the image holds [inference]. That `x86_64-manylinux_2_36` is an accepted value is unverified.
- It gives an unpacked tree, which is what a scanner wants. It is still called an install; the owner should know this. A wheel has no install script [inference from the format].
- uv is [MIT](https://raw.githubusercontent.com/astral-sh/uv/main/LICENSE-MIT) or Apache-2.0 and already used here.

**Other ways.**
- `uv export --format pylock.toml`, then `pip download -r pylock.toml`. [pip 26.1 of 2026-04-26 added it, marked experimental](https://pip.pypa.io/en/stable/news/). How it acts with `--platform` is unverified.
- A script that reads addresses and hashes from `uv.lock`. This is the hand-made way that the check marked. Not needed.
- Take the packages out of the built image (`/product/backend/.venv`). This is the truest answer for the image, with no choice of wheel to get wrong [inference]. The `Dockerfile` installs with `uv sync --locked`, which checks the hashes of the lock file (my own knowledge). It does not cover the tools of the checks.

**Network and what is sent.** Ways A and B contact `pypi.org` and `files.pythonhosted.org` (`uv export --frozen` should need no network, unverified). The requests name the files wanted. pip and uv also send their version, the Python version and the system in the request header (my own knowledge, unverified).

**Size.** For the backend, one CPU: about 35 MB for the product and about 110 MB with the tools of the checks (my rough sum of sizes in `backend/uv.lock`; the largest are `playwright` 48 MB, `mypy` 15 MB, `mssql_python_rs` 12 MB, `ruff` 11 MB). The evaluation's size was not summed. ARM is probably about as much again [inference].

## Question 4. What a compiled file holds

- **The `.libs` folder.** The tool that repairs Linux wheels, `auditwheel`, copies outside libraries into the wheel ([README](https://raw.githubusercontent.com/pypa/auditwheel/main/README.rst), claim), often into `<name>.libs/` (the folder name is from [the note on numpy](what_the_wheels_bundle.md) and my knowledge). Listing the wheel shows them: `unzip -l`.
- **`wheel unpack`** unpacks and [checks each file's hash and size against `RECORD`](https://raw.githubusercontent.com/pypa/wheel/main/docs/reference/wheel_unpack.rst) (claim).
- **`auditwheel show`** ([MIT](https://raw.githubusercontent.com/pypa/auditwheel/main/LICENSE), with BSD and MIT parts; Python Packaging Authority; [6.8.2 of 2026-08-30, 65 KB](https://pypi.org/pypi/auditwheel/json); needs `packaging`, `pyelftools` and `patchelf`; download numbers not checked). It [runs on Linux only](https://raw.githubusercontent.com/pypa/auditwheel/main/README.rst) (Android wheels aside), so on the Mac it needs a container. It reports libraries a wheel needs **from outside**, by the links that the file declares; it misses libraries opened while running. For a published wheel that is already repaired, I expect it to add little to the folder list [inference]. It names no licenses [inference from the README].
- **The standard for lists of parts** is [PEP 770](https://peps.python.org/pep-0770/) (Final, accepted 2025-04-11): the folder [`.dist-info/sboms/`](https://packaging.python.org/en/latest/specifications/binary-distribution-format/) holds only lists of parts. No wheel must carry one.
- **How many carry one.** [sbomify, 2026-03-12](https://sbomify.com/2026/03/12/pypi-sbom-analysis/) (a company that sells list tools; data): 238 of 15,021 much used packages (1.58 percent), 5,679 of 67,151 wheels (8.46 percent). It did not check whether the lists are complete.
- **Who reads these lists.** Trivy's list reader [skips `.dist-info/sboms/`](https://raw.githubusercontent.com/aquasecurity/trivy/main/pkg/fanal/analyzer/sbom/sbom.go) and leaves them to its [Python reader, from 0.69.0](https://github.com/aquasecurity/trivy/discussions/10934) (maintainer, 2026-07-08); what license data comes through is unverified. Syft's list reader is [not on for images](https://raw.githubusercontent.com/anchore/syft/main/internal/task/package_tasks.go) (data: it has only the tag `sbom`, "not evidence of installed packages"). So **keep the `jq` step** that the project tried, in `scancode_trial.md` [local].
- **Parts built in** (static linking) leave no file to list. No tool found them. The way stays: list the compiled files and say what nobody could read [local].

## Question 5. What the publisher of the base image gives

- The [page of the image on Docker Hub](https://hub.docker.com/_/python) says the image likely holds other software under other licenses, that what could be auto-detected is in the `repo-info` repository, and that the user is responsible (claim).
- [The report for `3.13-slim-bookworm`](https://raw.githubusercontent.com/docker-library/repo-info/master/repos/python/local/3.13-slim-bookworm.md) (data, made 2026-12-19, Python 3.13.18): 69 Debian source packages, each with binary packages, license names "parsed from" the copyright file, and source addresses. `libxcrypt` has a warning: no license detected.
- Limits: **amd64 only** in that file; **Debian packages only**, nothing on Python itself or `pip`; names, not texts; nothing on the packages that our `apt-get` adds. The repository calls itself [work in progress](https://raw.githubusercontent.com/docker-library/repo-info/master/README.md). It is Apache-2.0 [search].
- What is outside Debian's records: [the image's own `Dockerfile`](https://raw.githubusercontent.com/docker-library/python/master/3.13/slim-bookworm/Dockerfile) builds Python from source into `/usr/local`, with `pip` (data). `pip` carries copies of other packages inside it (my own knowledge). So the product's image holds `pip` and those copies too [inference].
- The tag moves. Our `Dockerfile` names a tag, not a digest, so record the digest of the image that was read [inference]. The image is [about 44 MB for each CPU](https://hub.docker.com/v2/repositories/library/python/tags/3.13-slim-bookworm), probably compressed (tag updated 2026-12-19).
- Whether the official image carries a list of parts in the registry: not found, unverified.

## Question 6. Known misses for licenses

- **Syft.** [Issue 5717, 2026-12-11](https://github.com/anchore/syft/issues/5717) (report; a fix is linked, its state not seen): only the first word of each `License:` line is kept, so `REGCOMP, and GPL-1+ or Artistic` of `perl-base` (Ubuntu 22.04 in the report) comes out as `REGCOMP,`. [The code](https://raw.githubusercontent.com/anchore/syft/main/syft/pkg/cataloger/debian/parse_copyright.go) reads fields only from files in the machine-readable format. [An older request](https://github.com/anchore/syft/issues/3090) on names outside SPDX [search]. Its [Python binary classifier sets no license](https://raw.githubusercontent.com/anchore/syft/main/syft/pkg/cataloger/binary/classifiers.go) (data), so Python itself likely has none [inference].
- **Trivy.** Its [documentation](https://trivy.dev/latest/docs/coverage/os/debian/) says the copyright file "isn't machine-readable", so some licenses are not found (claim). [Issue 11253, 2026-09-15](https://github.com/aquasecurity/trivy/issues/11253): names that SPDX could not parse were dropped with no message; closed 2026-09-21. [Empty license names, issue 8621](https://github.com/aquasecurity/trivy/issues/8621) [search]. A Python wheel's license file alone [is not read](https://github.com/aquasecurity/trivy/discussions/9089) [local]. Apart from licenses: [a release and images were replaced by credential-stealing code in March 2026](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) [search, and local]. Pin a version and check its hash.
- **ScanCode.** False alarms, mostly on short rules [local]. Sees next to nothing in compiled files, fonts and archives, and too little in lists of parts [local]. On Debian files that are not machine-readable it guesses from text, and may report "undetected" (the code above).
- **ScanCode.io.** Same engine; no criticism of its license results was searched for.
- **Tern.** Old; [its own page](https://github.com/tern-tools/tern) says some tests are out of date.
- **Docker Scout.** No report on license misses found (two searches). Unverified, not proof of none.
- **One comparison by a third project** ([pull request](https://github.com/haksungjang/bomlens/pull/206), report) [search]: on `debian:bookworm-slim`, taking Trivy's result and else Syft's gave licenses for 85 of 88 packages.
- **All of them.** None finds copied code with no notice, or says what was statically linked [inference].

## Recommendation: what to try first

1. **Build the image for `linux/amd64`** with Docker Desktop. Downloads: the two base images and the uv image, Debian packages, the wheels, and the runtime package. Sizes of all but the Python base and the wheels are unverified.
2. **ScanCode mini** on the unpacked tree, without the runtime folder, with `--system-package --license --license-text --info --no-check-version`, network refused as in the first trial. No new download. It reads the text of the copyright files and of any license file in the tree, so it does not depend on the `License:` lines.
3. **Syft** on the `docker save` archive as the second list. Download about 28.5 MB, Apache-2.0; it needs the owner's yes, and by the rule for a part inside a tool its parts are read and recorded before the install. Switch off the update check (`SYFT_CHECK_FOR_APP_UPDATE=false`, name from memory).
4. **Beside them, ready commands:** `dpkg-query -W` inside the image for the true list of Debian packages; `unzip -l` for `.libs` and `sboms`; `jq` on the lists of parts.
5. **For the wheels of the checks on GitHub:** `uv export`, then Way B (or Way A if wheel files are wanted), with the Linux level of the runner.

Why Syft over Trivy [inference]: one network call to switch off, and a list of files by package. I found no compromised release of Syft, but did not search for one. Why not Syft alone: the fault in issue 5717. Trivy stays the reserve. Docker Scout only if the owner accepts its company terms. ScanCode.io only if "files of no package" cannot be got another way.

### What a trial must show

- The Debian packages of each tool equal `dpkg-query -W`, and each has a copyright file, or is named as a gap. `libxcrypt` and `perl-base` are test cases: the full terms, not cut.
- What `apt-get` added, set against the 69 source packages of `repo-info`.
- One entry for each Python package folder. The wheel tags in the image (`.dist-info/WHEEL`) equal the tags of the wheels read for the checks, where the same package is in both.
- Python itself, `pip` and the copies inside `pip` each have terms, or are named as gaps.
- The files that no package owns are listed (`/usr/local`, `/product`), and someone can say for each group what it is.
- The runtime binary was not read, and no scan reached the network.
- For the other CPU: whether the package lists differ, before a second full read is planned.

## What I could not find or verify

- No tool was run. Every statement on what a tool finds rests on documents, code on a main branch, or reports.
- Whether `scancode --system-package` works with the mini install, assigns files to packages, or how long it takes on an image. Whether the copy of the tool on the owner's computer is still there.
- Whether Syft or Trivy read the license fields of wheel lists of parts, and Trivy's way to list unowned files.
- Whether Trivy needs any database download for a license-only scan. Its database documents tie the databases to weakness scans [search].
- The release that holds the fix of Trivy issue 11253, and the state of Syft's fix for 5717.
- Licenses of the parts built into Syft, Trivy and the BuildKit scanner; of `wheel` and `patchelf`; of the parts inside `pip`.
- The share of machine-readable copyright files in `bookworm`. No study of how complete the copyright files are was found (one search).
- Exact option names for leaving out folders; accepted values of uv's `--python-platform`; `pip` with `abi3` and with `pylock.toml` across platforms.
- The download sizes of the Node base image, the uv image and the runtime package; sizes of the evaluation's wheels.
- Microsoft's `sbom-tool` ([4.1.5, 2025-12-15](https://api.github.com/repos/microsoft/sbom-tool/releases/latest)) was not looked into. The task's reads of the page's npm packages and of Playwright's browser are outside this note.

## After the research, on 2026-12-30

Added after the research. "The check" is the read of the plan of task 9 by `reuse-checker`. It ran nothing. "The main agent" is its look at the owner's computer. "The plan" is the plan of task 9 in `docs/tasks.md`, a proposal on this date.

**Two things that the check marked as hand-made, because no tool was named for them.** The plan names these ways now:

- Two lists held against each other: `jq` brings each list to lines of name and version. Then `sort` with `comm` or `diff` shows what only one list has.
- Terms outside the list of `AGENTS.md`: the option `--license-policy` of ScanCode Toolkit takes a file with keys of licenses and marks each file of a scan. Its documents do not say how it treats "and" and "or". For those, `license-expression`, which ScanCode Toolkit brings, is used. `sbom-utility` (Apache-2.0, 0.19.2 of 2026-06-25) is the reserve.

**Other findings of the check.**

- Files of no package: ScanCode Toolkit writes `for_packages` for each file, so `jq` can list the files where it is empty. Whether `--system-package` fills it in the smaller install is not verified. ScanCode.io is the reserve.
- Unpacking: the disk of macOS does not tell capital letters from small ones by default, so files can be lost. This note warned of it, and no criterion caught it. The plan now compares the count of files with `tar -t`, or unpacks on a disk that tells them apart.
- Linux levels: both lock files have wheels up to `manylinux_2_34`, and `pip download` takes only the levels that are named. A search of the two files for this section shows that this holds for x86-64 and ARM. Wheels for RISC-V go up to `manylinux_2_39`, and the task does not need them.
- Docker Desktop is under the [Docker Subscription Service Agreement](https://docs.docker.com/subscription/desktop-license/) of its company, free for personal use. The check found no record of it in `docs/sources.md`.

**What the main agent saw on the computer.**

- ScanCode Toolkit is still there, in `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`: the environment `env/` (498 MB) and the 78 wheels (125 MB). A second copy of the wheels is in `/private/tmp/claude-501/s/080460850820/scratchpad/scanner_trial`. A restart of the computer clears them.
- It ran on 2026-12-30 over the files of `tenacity`, with the script `scan.sh` of the trial as it is.
- Docker Desktop was not running. Syft and Trivy are not installed.
